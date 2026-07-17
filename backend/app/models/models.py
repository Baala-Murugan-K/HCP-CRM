from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base


class HCP(Base):
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    specialty = Column(String(255))
    hospital = Column(String(255))
    email = Column(String(255))
    phone = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp")


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)
    rep_name = Column(String(255))
    interaction_type = Column(String(50))          # visit, call, email, virtual
    channel = Column(String(50))                    # form / chat
    raw_notes = Column(Text)                        # original user input (form or chat transcript)
    summary = Column(Text)                          # LLM generated summary
    entities = Column(JSON)                         # LLM extracted entities: products, sentiment, samples etc.
    sentiment = Column(String(50))
    products_discussed = Column(JSON)
    samples_distributed = Column(JSON)
    follow_up_date = Column(DateTime, nullable=True)
    follow_up_notes = Column(Text, nullable=True)
    status = Column(String(50), default="logged")   # logged / edited / follow_up_scheduled
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
