from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.db.database import get_db
from app.models.models import HCP, Interaction
from app.models.schemas import InteractionFormCreate, InteractionOut, InteractionEdit
from app.agent.tools import log_interaction as log_interaction_tool
from app.agent.tools import edit_interaction as edit_interaction_tool
import json

router = APIRouter(prefix="/api/interactions", tags=["interactions"])


@router.post("", response_model=dict)
def create_interaction(payload: InteractionFormCreate, db: Session = Depends(get_db)):
    """Structured-form path. Reuses the same log_interaction tool the chat agent uses,
    so both entry points (form & chat) go through identical LLM summarization logic."""
    result = log_interaction_tool.invoke({
        "hcp_name": payload.hcp_name,
        "rep_name": payload.rep_name,
        "interaction_type": payload.interaction_type,
        "raw_notes": payload.notes,
    })
    parsed = json.loads(result)
    if "error" in parsed:
        raise HTTPException(400, parsed["error"])

    # mark channel as form for the record we just created
    interaction = db.query(Interaction).filter(Interaction.id == parsed["interaction_id"]).first()
    if interaction:
        interaction.channel = "form"
        db.commit()

    return parsed


@router.get("", response_model=list[InteractionOut])
def list_interactions(hcp_name: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Interaction)
    if hcp_name:
        hcp = db.query(HCP).filter(HCP.name.ilike(hcp_name)).first()
        if not hcp:
            return []
        query = query.filter(Interaction.hcp_id == hcp.id)
    return query.order_by(desc(Interaction.created_at)).all()


@router.get("/{interaction_id}", response_model=InteractionOut)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(404, "Interaction not found")
    return interaction


@router.put("/{interaction_id}", response_model=dict)
def update_interaction(interaction_id: int, payload: InteractionEdit, db: Session = Depends(get_db)):
    result = edit_interaction_tool.invoke({
        "interaction_id": interaction_id,
        "updated_notes": payload.updated_notes or "",
        "field_updates": json.dumps(payload.field_updates or {}),
    })
    parsed = json.loads(result)
    if "error" in parsed:
        raise HTTPException(404, parsed["error"])
    return parsed


@router.get("/hcps/all")
def list_hcps(db: Session = Depends(get_db)):
    return db.query(HCP).all()


@router.get("/stats/summary")
def stats_summary(db: Session = Depends(get_db)):
    total_interactions = db.query(Interaction).count()
    total_hcps = db.query(HCP).count()
    positive = db.query(Interaction).filter(Interaction.sentiment == "positive").count()
    follow_ups = db.query(Interaction).filter(Interaction.follow_up_date.isnot(None)).count()
    return {
        "total_interactions": total_interactions,
        "total_hcps": total_hcps,
        "positive_sentiment": positive,
        "follow_ups_scheduled": follow_ups,
    }
