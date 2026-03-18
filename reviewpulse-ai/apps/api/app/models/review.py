from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, Float, Text, Boolean, Enum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.core.database import Base
import uuid
from datetime import datetime
import enum


class ReviewPlatform(str, enum.Enum):
    GOOGLE = "google"
    YELP = "yelp"
    FACEBOOK = "facebook"
    TRIPADVISOR = "tripadvisor"
    DIRECT = "direct"


class ReviewStatus(str, enum.Enum):
    PENDING = "pending"
    REPLIED = "replied"
    FLAGGED = "flagged"
    IGNORED = "ignored"


class Sentiment(str, enum.Enum):
    VERY_POSITIVE = "very_positive"
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    VERY_NEGATIVE = "very_negative"


class Review(Base):
    __tablename__ = "reviews"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id = Column(UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False)
    
    platform = Column(Enum(ReviewPlatform), nullable=False)
    external_id = Column(String(255), unique=True, index=True)
    platform_url = Column(String(500))
    
    author_name = Column(String(255))
    author_avatar_url = Column(String(500))
    rating = Column(Integer, nullable=False)
    title = Column(String(500))
    content = Column(Text)
    language = Column(String(10), default="es")
    
    sentiment = Column(Enum(Sentiment))
    sentiment_score = Column(Float)
    topics = Column(JSONB, default=list)
    entities = Column(JSONB, default=list)
    keywords = Column(JSONB, default=list)
    urgency_level = Column(Integer, default=0)
    
    status = Column(Enum(ReviewStatus), default=ReviewStatus.PENDING)
    reply_content = Column(Text)
    reply_generated_by_ai = Column(Boolean, default=False)
    reply_sent_at = Column(DateTime)
    reply_platform_id = Column(String(255))
    
    is_verified = Column(Boolean, default=False)
    helpful_count = Column(Integer, default=0)
    photos = Column(JSONB, default=list)
    
    review_date = Column(DateTime, nullable=False)
    scraped_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    business = relationship("Business", back_populates="reviews")
    ai_suggestions = relationship("AiSuggestion", back_populates="review", cascade="all, delete-orphan")


class AiSuggestion(Base):
    __tablename__ = "ai_suggestions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    review_id = Column(UUID(as_uuid=True), ForeignKey("reviews.id"), nullable=False)
    
    suggested_reply = Column(Text, nullable=False)
    confidence_score = Column(Float)
    tone_analysis = Column(JSONB)
    alternative_replies = Column(JSONB)
    used = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    review = relationship("Review", back_populates="ai_suggestions")
