from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional


class ReviewSchema(BaseModel):
    """Schema for validating Google Play Store review data"""

    review_id: str = Field(..., description="Unique review identifier")
    app_name: str = Field(..., description="Name of the banking app")
    app_id: str = Field(..., description="Google Play Store app package ID")
    review_text: str = Field(..., min_length=10, description="Review content (min 10 chars)")
    star_rating: int = Field(..., ge=1, le=5, description="Star rating (1-5)")
    timestamp: datetime = Field(..., description="Review timestamp")
    app_version: Optional[str] = Field(None, description="App version when review was written")
    thumbs_up_count: int = Field(default=0, ge=0, description="Helpful votes count")
    reviewer_name: Optional[str] = Field(None, description="Reviewer username")
    is_truncated: bool = Field(default=False, description="Whether review text is truncated")

    @field_validator('review_text')
    @classmethod
    def check_truncation(cls, v: str) -> str:
        """Check if review appears truncated"""
        if v.strip().endswith('...'):
            # Note: We'll set is_truncated flag in the scraper
            pass
        return v.strip()

    @field_validator('star_rating')
    @classmethod
    def validate_rating(cls, v: int) -> int:
        """Ensure star rating is valid"""
        if v not in [1, 2, 3, 4, 5]:
            raise ValueError(f"Star rating must be 1-5, got {v}")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "review_id": "abc123",
                "app_name": "Chase Mobile",
                "app_id": "com.chase.sig.android",
                "review_text": "App crashes when trying to deposit checks. Very frustrating!",
                "star_rating": 1,
                "timestamp": "2024-01-15T10:30:00",
                "app_version": "5.2.1",
                "thumbs_up_count": 42,
                "reviewer_name": "John D",
                "is_truncated": False
            }
        }


class ScraperMetadata(BaseModel):
    """Metadata about the scraping session"""

    scrape_date: datetime = Field(default_factory=datetime.now)
    total_reviews_scraped: int = Field(default=0, ge=0)
    apps_scraped: list[str] = Field(default_factory=list)
    total_duration_seconds: float = Field(default=0.0, ge=0.0)
    error_count: int = Field(default=0, ge=0)
    truncated_count: int = Field(default=0, ge=0)
    validation_failures: int = Field(default=0, ge=0)

    def add_app(self, app_name: str):
        """Add an app to the scraped apps list"""
        if app_name not in self.apps_scraped:
            self.apps_scraped.append(app_name)

    def increment_errors(self):
        """Increment error counter"""
        self.error_count += 1

    def increment_truncated(self):
        """Increment truncated review counter"""
        self.truncated_count += 1

    def increment_validation_failures(self):
        """Increment validation failure counter"""
        self.validation_failures += 1
