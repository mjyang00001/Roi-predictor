import pandas as pd
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from feature_extraction.keyword_lists import ALL_PATTERN_CATEGORIES


def test_patterns_on_data(data_path='data/raw/reviews_all_banks.csv'):
    """Test all pattern categories on review data"""

    print("Loading review data...")
    df = pd.read_csv(data_path)
    total_reviews = len(df)

    print(f"Loaded {total_reviews:,} reviews\n")
    print("=" * 70)
    print("PATTERN MATCHING RESULTS")
    print("=" * 70)

    results = {}

    for category, patterns in ALL_PATTERN_CATEGORIES.items():
        combined_pattern = '|'.join(patterns)
        matches = df['review_text'].str.contains(combined_pattern, case=False, regex=True, na=False)
        match_count = matches.sum()
        match_pct = (match_count / total_reviews) * 100

        results[category] = {
            'count': match_count,
            'percentage': match_pct,
            'matches': matches
        }

        print(f"\n{category.upper()}")
        print(f"  Matches: {match_count:,} / {total_reviews:,} ({match_pct:.1f}%)")

        if match_pct < 1:
            print(f"  ⚠️  Very rare - might be too specific")
        elif match_pct > 40:
            print(f"  ⚠️  Very common - might be too broad")
        else:
            print(f"  ✓ Good frequency")

    print("\n" + "=" * 70)
    print("SAMPLE MATCHES (Random examples)")
    print("=" * 70)

    for category, result in results.items():
        if result['count'] > 0:
            print(f"\n{category.upper()} - Sample matches:")
            matched_reviews = df[result['matches']]['review_text'].sample(min(3, result['count']))
            for i, review in enumerate(matched_reviews, 1):
                print(f"  {i}. {review[:150]}...")

    print("\n" + "=" * 70)
    print("CORRELATION WITH STAR RATING")
    print("=" * 70)

    for category, result in results.items():
        if result['count'] > 0:
            avg_rating_with = df[result['matches']]['star_rating'].mean()
            avg_rating_without = df[~result['matches']]['star_rating'].mean()
            diff = avg_rating_with - avg_rating_without

            print(f"\n{category}:")
            print(f"  Avg rating WITH pattern:    {avg_rating_with:.2f} stars")
            print(f"  Avg rating WITHOUT pattern: {avg_rating_without:.2f} stars")
            print(f"  Difference: {diff:+.2f} stars", end="")

            if abs(diff) > 0.5:
                print(f" ✓ Strong signal!")
            elif abs(diff) > 0.2:
                print(f" ✓ Moderate signal")
            else:
                print(f" ⚠️  Weak signal")

    print("\n" + "=" * 70)
    print("RATING DISTRIBUTION BY CATEGORY")
    print("=" * 70)

    for category, result in results.items():
        if result['count'] > 50:
            print(f"\n{category}:")
            rating_dist = df[result['matches']]['star_rating'].value_counts().sort_index()
            for rating, count in rating_dist.items():
                pct = (count / result['count']) * 100
                bar = "█" * int(pct / 5)
                print(f"  {rating}★: {count:4d} ({pct:5.1f}%) {bar}")

    print("\n" + "=" * 70)
    print("RECOMMENDATIONS")
    print("=" * 70)

    print("\n✓ Patterns to keep (good signal):")
    for category, result in results.items():
        avg_rating_with = df[result['matches']]['star_rating'].mean() if result['count'] > 0 else 0
        avg_rating_without = df[~result['matches']]['star_rating'].mean() if result['count'] > 0 else 0
        diff = abs(avg_rating_with - avg_rating_without)

        if result['count'] > 100 and diff > 0.3:
            print(f"  - {category}: {result['count']:,} matches, {diff:.2f} star impact")

    print("\n⚠️  Patterns to review (low signal or rare):")
    for category, result in results.items():
        avg_rating_with = df[result['matches']]['star_rating'].mean() if result['count'] > 0 else 0
        avg_rating_without = df[~result['matches']]['star_rating'].mean() if result['count'] > 0 else 0
        diff = abs(avg_rating_with - avg_rating_without)

        if result['count'] < 100 or diff < 0.2:
            print(f"  - {category}: {result['count']:,} matches, {diff:.2f} star impact")


if __name__ == "__main__":
    test_patterns_on_data()
