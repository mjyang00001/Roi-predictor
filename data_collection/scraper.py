"""Google Play Store review scraper with error handling and rate limiting"""

import time
import logging
import random
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import pandas as pd
from google_play_scraper import app, reviews
from tenacity import retry, stop_after_attempt, wait_exponential
from tqdm import tqdm
from pydantic import ValidationError

from data_collection.schemas import ReviewSchema, ScraperMetadata
from data_collection.config import (
    BANKING_APPS,
    MIN_DELAY_SECONDS,
    MAX_DELAY_SECONDS,
    RETRY_ATTEMPTS,
    RETRY_DELAY_SECONDS,
    MIN_REVIEW_LENGTH,
    LANGUAGE,
    SORT_ORDER,
    OUTPUT_DIR,
    CHECKPOINT_INTERVAL,
)


class PlayStoreScraper:
    """Scraper for Google Play Store reviews with validation and error handling"""

    def __init__(self, log_level=logging.INFO):
        self.setup_logging(log_level)
        self.metadata = ScraperMetadata()
        self.collected_reviews: List[ReviewSchema] = []

    def setup_logging(self, log_level):
        """Configure logging"""
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)

        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / "scraper.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    @retry(
        stop=stop_after_attempt(RETRY_ATTEMPTS),
        wait=wait_exponential(multiplier=RETRY_DELAY_SECONDS, min=2, max=30)
    )
    def fetch_reviews_batch(
        self,
        app_id: str,
        count: int,
        continuation_token: Optional[str] = None
    ):
        """
        Fetch a batch of reviews with retry logic

        Args:
            app_id: Google Play Store package ID
            count: Number of reviews to fetch
            continuation_token: Token for pagination

        Returns:
            Tuple of (reviews_list, continuation_token)
        """
        try:
            result, token = reviews(
                app_id,
                lang=LANGUAGE,
                country='us',
                sort=SORT_ORDER,
                count=count,
                continuation_token=continuation_token
            )
            return result, token

        except Exception as e:
            self.logger.error(f"Error fetching reviews for {app_id}: {e}")
            self.metadata.increment_errors()
            raise

    def validate_review(self, review_data: dict, app_name: str, app_id: str) -> Optional[ReviewSchema]:
        """
        Validate and convert raw review data to ReviewSchema

        Args:
            review_data: Raw review dict from google_play_scraper
            app_name: Name of the app
            app_id: App package ID

        Returns:
            ReviewSchema object if valid, None otherwise
        """
        try:
            # Check if review text is long enough
            review_text = review_data.get('content', '').strip()
            if len(review_text) < MIN_REVIEW_LENGTH:
                return None

            # Check for truncation
            is_truncated = review_text.endswith('...')
            if is_truncated:
                self.metadata.increment_truncated()

            # Create validated review object
            validated_review = ReviewSchema(
                review_id=review_data['reviewId'],
                app_name=app_name,
                app_id=app_id,
                review_text=review_text,
                star_rating=review_data['score'],
                timestamp=review_data['at'],
                app_version=review_data.get('appVersion'),
                thumbs_up_count=review_data.get('thumbsUpCount', 0),
                reviewer_name=review_data.get('userName'),
                is_truncated=is_truncated
            )

            return validated_review

        except ValidationError as e:
            self.logger.warning(f"Validation failed for review: {e}")
            self.metadata.increment_validation_failures()
            return None

        except Exception as e:
            self.logger.error(f"Unexpected error validating review: {e}")
            self.metadata.increment_errors()
            return None

    def scrape_app_reviews(
        self,
        app_name: str,
        app_id: str,
        target_count: int,
        checkpoint_path: Optional[Path] = None
    ) -> List[ReviewSchema]:
        """
        Scrape reviews for a single app

        Args:
            app_name: Human-readable app name
            app_id: Google Play Store package ID
            target_count: Number of reviews to collect
            checkpoint_path: Path to save checkpoints

        Returns:
            List of validated ReviewSchema objects
        """
        self.logger.info(f"Starting scrape for {app_name} ({app_id})")
        self.logger.info(f"Target: {target_count} reviews")

        reviews_collected = []
        continuation_token = None
        batch_size = 200  # google-play-scraper max per request

        with tqdm(total=target_count, desc=f"Scraping {app_name}") as pbar:
            while len(reviews_collected) < target_count:
                try:
                    # Fetch batch
                    raw_reviews, continuation_token = self.fetch_reviews_batch(
                        app_id,
                        count=min(batch_size, target_count - len(reviews_collected)),
                        continuation_token=continuation_token
                    )

                    # Validate and collect reviews
                    for review_data in raw_reviews:
                        validated_review = self.validate_review(review_data, app_name, app_id)
                        if validated_review:
                            reviews_collected.append(validated_review)
                            pbar.update(1)

                            # Checkpoint periodically
                            if checkpoint_path and len(reviews_collected) % CHECKPOINT_INTERVAL == 0:
                                self.save_checkpoint(reviews_collected, checkpoint_path)

                    # Rate limiting - random delay
                    delay = random.uniform(MIN_DELAY_SECONDS, MAX_DELAY_SECONDS)
                    time.sleep(delay)

                    # Stop if no more reviews available
                    if not continuation_token or len(raw_reviews) == 0:
                        self.logger.warning(f"No more reviews available. Collected {len(reviews_collected)}/{target_count}")
                        break

                except Exception as e:
                    self.logger.error(f"Error during scraping: {e}")
                    self.metadata.increment_errors()
                    break

        self.logger.info(f"Completed {app_name}: {len(reviews_collected)} reviews collected")
        self.metadata.add_app(app_name)

        return reviews_collected

    def save_checkpoint(self, reviews: List[ReviewSchema], checkpoint_path: Path):
        """Save checkpoint to CSV"""
        try:
            df = pd.DataFrame([r.model_dump() for r in reviews])
            df.to_csv(checkpoint_path, index=False, encoding='utf-8')
            self.logger.info(f"Checkpoint saved: {len(reviews)} reviews")
        except Exception as e:
            self.logger.error(f"Failed to save checkpoint: {e}")

    def save_reviews(self, reviews: List[ReviewSchema], output_path: Path):
        """Save final reviews to CSV with metadata"""
        try:
            # Create output directory
            output_path.parent.mkdir(parents=True, exist_ok=True)

            # Convert to DataFrame
            df = pd.DataFrame([r.model_dump() for r in reviews])

            # Save to CSV
            df.to_csv(output_path, index=False, encoding='utf-8')
            self.logger.info(f"Saved {len(reviews)} reviews to {output_path}")

            # Log data quality metrics
            truncation_rate = df['is_truncated'].sum() / len(df) if len(df) > 0 else 0
            avg_length = df['review_text'].str.len().mean() if len(df) > 0 else 0

            self.logger.info(f"Data Quality Metrics:")
            self.logger.info(f"  - Total reviews: {len(df)}")
            self.logger.info(f"  - Truncation rate: {truncation_rate:.2%}")
            self.logger.info(f"  - Avg review length: {avg_length:.0f} characters")
            self.logger.info(f"  - Rating distribution:\n{df['star_rating'].value_counts().sort_index()}")

        except Exception as e:
            self.logger.error(f"Failed to save reviews: {e}")
            raise

    def scrape_all_apps(
        self,
        apps_dict: dict,
        reviews_per_app: int,
        output_filename: str = "reviews_all_apps.csv"
    ):
        """
        Scrape reviews from multiple apps

        Args:
            apps_dict: Dictionary of {app_name: app_id}
            reviews_per_app: Number of reviews to collect per app
            output_filename: Name of output CSV file
        """
        start_time = time.time()
        all_reviews = []

        for app_name, app_id in apps_dict.items():
            checkpoint_path = Path(OUTPUT_DIR) / f"checkpoint_{app_id}.csv"

            reviews = self.scrape_app_reviews(
                app_name=app_name,
                app_id=app_id,
                target_count=reviews_per_app,
                checkpoint_path=checkpoint_path
            )

            all_reviews.extend(reviews)

            # Log progress
            self.logger.info(f"Total reviews collected so far: {len(all_reviews)}")

        # Update metadata
        self.metadata.total_reviews_scraped = len(all_reviews)
        self.metadata.total_duration_seconds = time.time() - start_time

        # Save final dataset
        output_path = Path(OUTPUT_DIR) / output_filename
        self.save_reviews(all_reviews, output_path)

        # Log final metadata
        self.logger.info("=" * 50)
        self.logger.info("SCRAPING COMPLETE")
        self.logger.info(f"Total reviews: {self.metadata.total_reviews_scraped}")
        self.logger.info(f"Apps scraped: {', '.join(self.metadata.apps_scraped)}")
        self.logger.info(f"Duration: {self.metadata.total_duration_seconds / 60:.1f} minutes")
        self.logger.info(f"Errors: {self.metadata.error_count}")
        self.logger.info(f"Truncated reviews: {self.metadata.truncated_count}")
        self.logger.info(f"Validation failures: {self.metadata.validation_failures}")
        self.logger.info("=" * 50)

        return all_reviews
