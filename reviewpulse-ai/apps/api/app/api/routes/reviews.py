from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.user import User
from app.models.review import Review, ReviewStatus, AiSuggestion
from app.schemas.review import ReviewResponse, ReviewList, ReplyRequest, InsightResponse
from app.services.ai_service import ai_service

router = APIRouter()


@router.get("/business/{business_id}/reviews", response_model=ReviewList)
async def get_reviews(
    business_id: UUID,
    status: Optional[ReviewStatus] = None,
    platform: Optional[str] = None,
    sentiment: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Review).filter(Review.business_id == business_id)
    
    if status:
        query = query.filter(Review.status == status)
    if platform:
        query = query.filter(Review.platform == platform)
    if sentiment:
        query = query.filter(Review.sentiment == sentiment)
    if search:
        query = query.filter(Review.content.ilike(f"%{search}%"))
    
    total = query.count()
    reviews = query.order_by(Review.review_date.desc()).offset((page-1)*limit).limit(limit).all()
    
    return {"items": reviews, "total": total, "page": page, "pages": (total + limit - 1) // limit}


@router.post("/reviews/{review_id}/reply")
async def send_reply(
    review_id: UUID,
    request: ReplyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    review.reply_content = request.content
    review.status = ReviewStatus.REPLIED
    review.reply_sent_at = datetime.utcnow()
    review.reply_generated_by_ai = request.use_ai
    
    if request.suggestion_id:
        suggestion = db.query(AiSuggestion).filter(AiSuggestion.id == request.suggestion_id).first()
        if suggestion:
            suggestion.used = True
    
    db.commit()
    return {"status": "success", "message": "Reply sent"}


@router.post("/reviews/{review_id}/generate-reply")
async def generate_reply(review_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    from app.models.business import Business
    business = db.query(Business).filter(Business.id == review.business_id).first()
    
    reply_data = await ai_service.generate_reply(
        review_content=review.content,
        rating=review.rating,
        business_name=business.name,
        business_type=business.category or "negocio local",
        ai_personality=business.ai_personality,
        custom_prompt=business.custom_prompt
    )
    
    suggestion = AiSuggestion(
        review_id=review.id,
        suggested_reply=reply_data['reply'],
        confidence_score=reply_data['confidence_score'],
        tone_analysis=reply_data['tone_analysis'],
        alternative_replies=reply_data.get('alternative_replies', [])
    )
    db.add(suggestion)
    db.commit()
    
    return {
        "suggestion": suggestion,
        "alternatives": reply_data.get('alternative_replies', [])
    }


@router.get("/business/{business_id}/insights", response_model=InsightResponse)
async def get_insights(
    business_id: UUID,
    days: int = Query(30, ge=7, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    since = datetime.utcnow() - timedelta(days=days)
    
    reviews = db.query(Review).filter(
        Review.business_id == business_id,
        Review.review_date >= since
    ).all()
    
    if not reviews:
        return {"message": "No reviews found for this period"}
    
    reviews_data = [{
        "rating": r.rating,
        "content": r.content,
        "sentiment": r.sentiment,
        "topics": r.topics,
        "date": r.review_date.isoformat()
    } for r in reviews]
    
    insights = await ai_service.generate_insights(reviews_data, f"{days} days")
    crisis = await ai_service.detect_crisis(reviews_data)
    
    return {
        **insights,
        "crisis_alert": crisis,
        "period_days": days,
        "total_reviews_analyzed": len(reviews)
    }
