from pydantic import BaseModel, UUID4
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class ReviewPlatform(str, Enum):
    GOOGLE = "google"
    YELP = "yelp"
    FACEBOOK = "facebook"
    TRIPADVISOR = "tripadvisor"
    DIRECT = "direct"


class ReviewStatus(str, Enum):
    PENDING = "pending"
    REPLIED = "replied"
    FLAGGED = "flagged"
    IGNORED = "ignored"


class Sentiment(str, Enum):
    VERY_POSITIVE = "very_positive"
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    VERY_NEGATIVE = "very_negative"


class ReviewBase(BaseModel):
    platform: ReviewPlatform
    external_id: str
    author_name: Optional[str]
    author_avatar_url: Optional[str]
    rating: int
    title: Optional[str]
    content: Optional[str]
    review_date: datetime


class ReviewCreate(ReviewBase):
    business_id: UUID4


class ReviewResponse(ReviewBase):
    id: UUID4
    business_id: UUID4
    sentiment: Optional[Sentiment]
    sentiment_score: Optional[float]
    topics: Optional[List[str]]
    entities: Optional[List[Dict]]
    keywords: Optional[List[str]]
    urgency_level: int
    status: ReviewStatus
    reply_content: Optional[str]
    reply_generated_by_ai: bool
    reply_sent_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ReviewList(BaseModel):
    items: List[ReviewResponse]
    total: int
    page: int
    pages: int


class ReplyRequest(BaseModel):
    content: str
    use_ai: bool = False
    suggestion_id: Optional[UUID4] = None


class AiSuggestionResponse(BaseModel):
    id: UUID4
    suggested_reply: str
    confidence_score: float
    tone_analysis: Optional[Dict]
    alternative_replies: Optional[List[str]]
    used: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class InsightResponse(BaseModel):
    summary: str
    trends: List[Dict[str, Any]]
    top_positive_topics: List[str]
    top_negative_topics: List[str]
    actionable_recommendations: List[Dict[str, Any]]
    sentiment_evolution: Dict[str, Any]
    crisis_alert: Optional[Dict[str, Any]]
    period_days: int
    total_reviews_analyzed: int
