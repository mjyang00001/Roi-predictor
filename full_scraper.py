"""Full scraper for all banking apps - 25K reviews total"""

import time
from pathlib import Path

from data_collection.scraper import PlayStoreScraper
from data_collection.config import BANKING_APPS, REVIEWS_PER_APP


def main():
    """Run full scrape of all banking apps"""

    print("=" * 60)
    print("GOOGLE PLAY STORE SCRAPER - FULL DATASET")
    print("=" * 60)
    print(f"\nTarget: {len(BANKING_APPS)} apps × {REVIEWS_PER_APP:,} reviews = {len(BANKING_APPS) * REVIEWS_PER_APP:,} total")
    print("\nApps to scrape:")
    for i, app_name in enumerate(BANKING_APPS.keys(), 1):
        print(f"  {i}. {app_name}")

    print(f"\nEstimated time: 20-30 minutes")
    print(f"Output: data/raw/reviews_all_banks.csv")
    print(f"Checkpoints: data/raw/checkpoint_*.csv (every 500 reviews)")
    print(f"Logs: logs/scraper.log\n")

    input("Press Enter to start full scrape...")

    # Initialize scraper
    scraper = PlayStoreScraper()

    # Start timing
    start_time = time.time()

    # Scrape all apps
    all_reviews = scraper.scrape_all_apps(
        apps_dict=BANKING_APPS,
        reviews_per_app=REVIEWS_PER_APP,
        output_filename="reviews_all_banks.csv"
    )

    # End timing
    duration = time.time() - start_time

    # Final summary
    print("\n" + "=" * 60)
    print("SCRAPING COMPLETE!")
    print("=" * 60)
    print(f"\n✓ Total reviews collected: {len(all_reviews):,}")
    print(f"✓ Time taken: {duration / 60:.1f} minutes")
    print(f"✓ Average speed: {duration / len(all_reviews):.2f}s per review")

    # Rating distribution across all apps
    rating_counts = {}
    for r in all_reviews:
        rating_counts[r.star_rating] = rating_counts.get(r.star_rating, 0) + 1

    print(f"\nOverall Rating Distribution:")
    for rating in sorted(rating_counts.keys()):
        count = rating_counts[rating]
        pct = count / len(all_reviews) * 100
        bar = "█" * int(pct / 2)
        print(f"  {rating} stars: {count:5d} ({pct:5.1f}%) {bar}")

    # Data quality metrics
    truncated = sum(1 for r in all_reviews if r.is_truncated)
    truncation_rate = truncated / len(all_reviews)
    avg_length = sum(len(r.review_text) for r in all_reviews) / len(all_reviews)

    print(f"\nData Quality:")
    print(f"  - Truncation rate: {truncation_rate:.1%}")
    print(f"  - Avg review length: {avg_length:.0f} characters")
    print(f"  - Validation failures: {scraper.metadata.validation_failures}")
    print(f"  - Errors: {scraper.metadata.error_count}")

    print("\n" + "=" * 60)
    print("✓ Dataset saved to: data/raw/reviews_all_banks.csv")
    print("\nNext steps:")
    print("  1. Inspect data/raw/reviews_all_banks.csv")
    print("  2. Check logs/scraper.log for any issues")
    print("  3. Proceed to feature extraction with Phi-3/BERT")
    print("  4. Train XGBoost/LightGBM/Random Forest models")
    print("  5. Run SHAP analysis for ROI recommendations")
    print("=" * 60)


if __name__ == "__main__":
    main()
