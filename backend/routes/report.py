"""
Report generation route.
Generates PDF reports with sentiment analysis and trending hashtag data.
"""
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from io import BytesIO
from ..database import get_db
from ..models import SocialMediaPost

router = APIRouter()


@router.get("/generate-report")
def generate_report(db: Session = Depends(get_db)):
    """Generate a PDF report of social media analytics."""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
    except ImportError:
        return {"error": "reportlab not installed. Run: pip install reportlab"}

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Social Media Analysis Report")

    # Report Header
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(150, 760, "Social Media Monitoring Report")

    pdf.setFont("Helvetica", 10)
    from datetime import datetime
    pdf.drawString(150, 740, f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")

    # Sentiment Analysis Summary
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 700, "Sentiment Analysis Summary")

    pdf.setFont("Helvetica", 12)
    total_posts = db.query(SocialMediaPost).count()
    avg_score = db.query(func.avg(SocialMediaPost.sentiment_score)).scalar() or 0.0

    pdf.drawString(50, 680, f"Total Posts Analyzed: {total_posts}")
    pdf.drawString(50, 660, f"Average Sentiment Score: {avg_score:.4f}")

    # Sentiment distribution
    y_pos = 630
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y_pos, "Sentiment Distribution:")
    y_pos -= 20
    pdf.setFont("Helvetica", 11)
    for sentiment, count in db.query(SocialMediaPost.sentiment, func.count(SocialMediaPost.id)).group_by(SocialMediaPost.sentiment).all():
        pdf.drawString(70, y_pos, f"• {sentiment}: {count} posts")
        y_pos -= 18

    # Top Trending Hashtags
    y_pos -= 10
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y_pos, "Top 10 Trending Hashtags")
    y_pos -= 20

    hashtags = {}
    for post in db.query(SocialMediaPost.content).all():
        if post.content:
            words = post.content.split()
            for word in words:
                if word.startswith("#"):
                    hashtags[word] = hashtags.get(word, 0) + 1

    sorted_hashtags = sorted(hashtags.items(), key=lambda x: x[1], reverse=True)[:10]

    pdf.setFont("Helvetica", 11)
    if sorted_hashtags:
        for tag, count in sorted_hashtags:
            pdf.drawString(70, y_pos, f"• {tag}: {count} mentions")
            y_pos -= 18
    else:
        pdf.drawString(70, y_pos, "No hashtags found in posts.")

    # Save and return PDF
    pdf.save()
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=SMM_Report.pdf"},
    )
