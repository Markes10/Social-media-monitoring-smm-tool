from fastapi import APIRouter
from ..services.sentiment_analysis import analyze_sentiment

router = APIRouter()

@router.get("/analyze")
def analyze(text: str = "Default text for analysis"):
    result = analyze_sentiment(text)
    return {"message": "Sentiment analysis completed", "result": result}
