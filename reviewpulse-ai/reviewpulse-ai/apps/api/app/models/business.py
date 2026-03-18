from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, Float, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import relationship
from app.core.database import Base
import uuid
from datetime import datetime


class Business(Base):
    __tablename__ = "businesses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    name = Column(String(255), nullable=False)
    description = Column(Text)
    category = Column(String(100))
    phone = Column(String(50))
    email = Column(String(255))
    website = Column(String(255))
    
    address = Column(String(500))
    city = Column(String(100))
    country = Column(String(100))
    latitude = Column(Float)
    longitude = Column(Float)
    timezone = Column(String(50), default="UTC")
    
    google_place_id = Column(String(255))
    google_access_token = Column(Text)
    google_refresh_token = Column(Text)
    google_token_expires_at = Column(DateTime)
    
    yelp_business_id = Column(String(255))
    yelp_api_key = Column(String(255))
    
    facebook_page_id = Column(String(255))
    facebook_access_token = Column(Text)
    
    tripadvisor_location_id = Column(String(255))
    
    ai_personality = Column(String(50), default="professional")
    auto_reply_enabled = Column(Boolean, default=False)
    auto_reply_threshold = Column(Float, default=0.7)
    custom_prompt = Column(Text)
    
    qr_code_url = Column(String(500))
    review_redirect_url = Column(String(500))
    
    total_reviews = Column(Integer, default=0)
    average_rating = Column(Float, default=0.0)
    response_rate = Column(Float, default=0.0)
    average_response_time_hours = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    owner = relationship("User", back_populates="businesses")
    reviews = relationship("Review", back_populates="business", cascade="all, delete-orphan")
    insights = relationship("Insight", back_populates="business", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="business", cascade="all, delete-orphan")
