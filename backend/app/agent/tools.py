"""
LangGraph Tools for the HCP Interaction Agent.

5 tools implemented (2 mandatory + 3 additional sales-activity tools):
1. log_interaction        (mandatory) - captures + summarizes + extracts entities from an interaction
2. edit_interaction        (mandatory) - modifies a previously logged interaction
3. get_hcp_history         - fetches past interactions for an HCP (context for the rep / agent)
4. schedule_followup       - schedules a follow-up visit/call with notes
5. suggest_talking_points  - LLM generates next-visit talking points based on HCP profile + history
"""
import json
from datetime import datetime
from langchain_core.tools import tool
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.models.models import HCP, Interaction
from app.agent.llm import get_llm

llm = get_llm()


def _db() -> Session:
    return SessionLocal()


# ---------------------------------------------------------------------
# TOOL 1 (mandatory): LOG INTERACTION
# ---------------------------------------------------------------------
@tool
def log_interaction(hcp_name: str, rep_name: str, interaction_type: str, raw_notes: str) -> str:
    """Log a new HCP interaction. Takes the HCP's name, the rep's name, the interaction
    type (visit/call/email/virtual) and raw free-text notes (from a chat message or a form).
    Uses the LLM to summarize the notes and extract structured entities such as products
    discussed, samples distributed, and sentiment. Creates the HCP record if it does not exist.
    Returns a JSON string with the created interaction record."""
    db = _db()
    try:
        hcp = db.query(HCP).filter(HCP.name.ilike(hcp_name)).first()
        if not hcp:
            hcp = HCP(name=hcp_name)
            db.add(hcp)
            db.commit()
            db.refresh(hcp)

        extraction_prompt = f"""You are a life-sciences CRM assistant. Read the field rep's
raw notes about an interaction with a Healthcare Professional (HCP) and return ONLY valid
JSON (no markdown fences) with keys:
- summary: a concise 2-3 sentence professional summary
- products_discussed: list of drug/product names mentioned
- samples_distributed: list of {{"product": str, "quantity": int}}
- sentiment: one of "positive", "neutral", "negative"
- key_entities: list of other important entities/topics mentioned (side effects, competitor mentions, requests etc.)

Raw notes:
\"\"\"{raw_notes}\"\"\"
"""
        response = llm.invoke(extraction_prompt)
        content = response.content.strip()
        content = content.replace("```json", "").replace("```", "").strip()
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError:
            parsed = {
                "summary": raw_notes[:200],
                "products_discussed": [],
                "samples_distributed": [],
                "sentiment": "neutral",
                "key_entities": [],
            }

        interaction = Interaction(
            hcp_id=hcp.id,
            rep_name=rep_name,
            interaction_type=interaction_type,
            channel="chat",
            raw_notes=raw_notes,
            summary=parsed.get("summary"),
            entities=parsed.get("key_entities", []),
            sentiment=parsed.get("sentiment", "neutral"),
            products_discussed=parsed.get("products_discussed", []),
            samples_distributed=parsed.get("samples_distributed", []),
            status="logged",
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)

        return json.dumps({
            "interaction_id": interaction.id,
            "hcp_id": hcp.id,
            "hcp_name": hcp.name,
            "summary": interaction.summary,
            "sentiment": interaction.sentiment,
            "products_discussed": interaction.products_discussed,
            "samples_distributed": interaction.samples_distributed,
        })
    finally:
        db.close()


# ---------------------------------------------------------------------
# TOOL 2 (mandatory): EDIT INTERACTION
# ---------------------------------------------------------------------
@tool
def edit_interaction(interaction_id: int, updated_notes: str = "", field_updates: str = "{}") -> str:
    """Edit a previously logged interaction. Provide the interaction_id, optionally new
    updated_notes (raw text, will be re-summarized by the LLM), and/or field_updates as a
    JSON string for direct field overrides e.g. '{"interaction_type": "call", "sentiment": "positive"}'.
    Returns a JSON string with the updated interaction record."""
    db = _db()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"error": f"Interaction {interaction_id} not found"})

        if updated_notes:
            extraction_prompt = f"""Re-summarize this updated HCP interaction note and return ONLY
valid JSON with keys summary, products_discussed, samples_distributed, sentiment, key_entities.
Notes:
\"\"\"{updated_notes}\"\"\"
"""
            response = llm.invoke(extraction_prompt)
            content = response.content.strip().replace("```json", "").replace("```", "").strip()
            try:
                parsed = json.loads(content)
                interaction.raw_notes = updated_notes
                interaction.summary = parsed.get("summary", interaction.summary)
                interaction.sentiment = parsed.get("sentiment", interaction.sentiment)
                interaction.products_discussed = parsed.get("products_discussed", interaction.products_discussed)
                interaction.samples_distributed = parsed.get("samples_distributed", interaction.samples_distributed)
                interaction.entities = parsed.get("key_entities", interaction.entities)
            except json.JSONDecodeError:
                interaction.raw_notes = updated_notes

        try:
            updates = json.loads(field_updates) if field_updates else {}
        except json.JSONDecodeError:
            updates = {}
        for key, value in updates.items():
            if hasattr(interaction, key):
                setattr(interaction, key, value)

        interaction.status = "edited"
        interaction.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(interaction)

        return json.dumps({
            "interaction_id": interaction.id,
            "summary": interaction.summary,
            "sentiment": interaction.sentiment,
            "status": interaction.status,
            "products_discussed": interaction.products_discussed,
        })
    finally:
        db.close()


# ---------------------------------------------------------------------
# TOOL 3: GET HCP HISTORY
# ---------------------------------------------------------------------
@tool
def get_hcp_history(hcp_name: str, limit: int = 5) -> str:
    """Fetch the most recent logged interactions for a given HCP by name, most recent first.
    Useful for giving the rep/agent context before a new visit. Returns JSON list."""
    db = _db()
    try:
        hcp = db.query(HCP).filter(HCP.name.ilike(hcp_name)).first()
        if not hcp:
            return json.dumps({"error": f"No HCP found with name {hcp_name}"})
        rows = (
            db.query(Interaction)
            .filter(Interaction.hcp_id == hcp.id)
            .order_by(Interaction.created_at.desc())
            .limit(limit)
            .all()
        )
        history = [{
            "interaction_id": r.id,
            "date": r.created_at.isoformat(),
            "type": r.interaction_type,
            "summary": r.summary,
            "sentiment": r.sentiment,
            "products_discussed": r.products_discussed,
        } for r in rows]
        return json.dumps({"hcp": hcp.name, "history": history})
    finally:
        db.close()


# ---------------------------------------------------------------------
# TOOL 4: SCHEDULE FOLLOW-UP
# ---------------------------------------------------------------------
@tool
def schedule_followup(interaction_id: int, follow_up_date: str, follow_up_notes: str = "") -> str:
    """Schedule a follow-up visit/call linked to a logged interaction. follow_up_date should
    be an ISO date string e.g. '2026-08-01'. Returns JSON confirmation."""
    db = _db()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"error": f"Interaction {interaction_id} not found"})
        try:
            parsed_date = datetime.fromisoformat(follow_up_date)
        except ValueError:
            return json.dumps({"error": "follow_up_date must be ISO format e.g. 2026-08-01"})

        interaction.follow_up_date = parsed_date
        interaction.follow_up_notes = follow_up_notes
        interaction.status = "follow_up_scheduled"
        db.commit()
        db.refresh(interaction)

        return json.dumps({
            "interaction_id": interaction.id,
            "follow_up_date": interaction.follow_up_date.isoformat(),
            "follow_up_notes": interaction.follow_up_notes,
            "status": interaction.status,
        })
    finally:
        db.close()


# ---------------------------------------------------------------------
# TOOL 5: SUGGEST TALKING POINTS
# ---------------------------------------------------------------------
@tool
def suggest_talking_points(hcp_name: str) -> str:
    """Generate AI-suggested talking points for the rep's next interaction with this HCP,
    based on the HCP's profile and their past interaction history/sentiment. Returns JSON
    with a list of talking_points strings."""
    db = _db()
    try:
        hcp = db.query(HCP).filter(HCP.name.ilike(hcp_name)).first()
        if not hcp:
            return json.dumps({"error": f"No HCP found with name {hcp_name}"})
        rows = (
            db.query(Interaction)
            .filter(Interaction.hcp_id == hcp.id)
            .order_by(Interaction.created_at.desc())
            .limit(5)
            .all()
        )
        history_text = "\n".join(
            f"- [{r.created_at.date()}] {r.interaction_type}: {r.summary} (sentiment: {r.sentiment}, products: {r.products_discussed})"
            for r in rows
        ) or "No prior interactions."

        prompt = f"""You are a pharma field-sales strategist. HCP: {hcp.name}, Specialty: {hcp.specialty}.
Past interaction history:
{history_text}

Suggest 4-6 concise, specific talking points for the rep's NEXT visit with this HCP, to build
rapport and drive product adoption. Return ONLY valid JSON: {{"talking_points": ["...", "..."]}}"""

        response = llm.invoke(prompt)
        content = response.content.strip().replace("```json", "").replace("```", "").strip()
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError:
            parsed = {"talking_points": [content]}

        return json.dumps({"hcp": hcp.name, **parsed})
    finally:
        db.close()


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    get_hcp_history,
    schedule_followup,
    suggest_talking_points,
]
