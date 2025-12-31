import pandas as pd
import re
from typing import Dict
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from .keyword_lists import get_compiled_patterns


class SimpleFeatureExtractor:

    def __init__(self):
        self.patterns = get_compiled_patterns() 
        self.sentiment_analyzer = SentimentIntensityAnalyzer()  


    def extract_pattern_features(self, text: str) -> Dict[str, bool]:
        """
        Extract pattern match features (10 boolean features)

        Args:
            text: Review text to analyze

        Returns:
            Dictionary with keys like 'has_crash', 'has_login', etc.
        """
        features = {}
        for key, value in self.patterns.items():    
            features[f'has_{key}'] = bool(value.search(text))       
        return features


    def extract_sentiment_features(self, text: str) -> Dict[str, float]:
        """
        Extract VADER sentiment scores (4 numeric features)

        Args:
            text: Review text to analyze

        Returns:
            Dictionary with 'sentiment_compound', 'sentiment_pos',
            'sentiment_neg', 'sentiment_neu'
        """
        features = {}
        scores = self.sentiment_analyzer.polarity_scores(text)
        for keys, values in scores.items():
            features[f'sentiment_{keys}'] = values
        return features


    def extract_text_statistics(self, text: str) -> Dict[str, float]:
        """
        Args:
            text: Review text to analyze

        Returns:
            Dictionary with text statistics

        """
        text_length = len(text)
        word_count = len(text.split())
        if word_count == 0:
            avg_word_length = 0
        else: 
            avg_word_length = text_length / word_count
        if text_length == 0:
            caps_ratio = 0
        else:
            caps_ratio = len([char for char in text if char.isupper()]) / text_length
        exclamation_count = len([char for char in text if char == '!'])
        question_count = len([char for char in text if char == '?'])
        ellipsis_count = len(re.findall(r'\.{2,}', text))

        features = {}
        features['text_length'] = text_length
        features['word_count'] = word_count
        features['avg_word_length'] = avg_word_length
        features['caps_ratio'] = caps_ratio
        features['exclamation_count'] = exclamation_count
        features['question_count'] = question_count
        features['ellipsis_count'] = ellipsis_count
        return features


    def extract_features(self, text: str) -> Dict[str, any]:
        """
        Extract all features from a single review
        Combines pattern matches, sentiment scores, and text statistics
        into one feature dictionary

        Args:
            text: Review text to analyze

        Returns:
            Dictionary with all features (10 pattern + 4 sentiment + 7 text = 21+ features)

        """
        if pd.isna(text) or not isinstance(text, str):
            text = ""
        
        dict1 = self.extract_pattern_features(text)
        dict2 = self.extract_sentiment_features(text)
        dict3 = self.extract_text_statistics(text)
        all_features = {**dict1, **dict2, **dict3}

        return all_features


    def transform(self, df: pd.DataFrame, text_column: str = 'review_text') -> pd.DataFrame:
        """
        Args:
            df: DataFrame containing reviews
            text_column: Name of column with review text

        Returns:
            Original DataFrame with new feature columns added
        """
        print(f"Extracting features from {len(df)} reviews...")

        features = df[text_column].apply(self.extract_features)
        
        data = pd.DataFrame(features.tolist())
        df = df.join(data)
        print(f"Extraction complete! Added {len(data.columns)} feature columns")
        return df


    def get_feature_names(self) -> list:
        """
        Get list of all feature names this extractor produces

        Useful for understanding what features you'll have for modeling

        Returns:
            List of feature column names
        """

        feature_names = []
        pat_features = [f'has_{key}' for key in self.patterns.keys()]
        sent_features = ['sentiment_compound', 'sentiment_pos', 'sentiment_neg', 'sentiment_neu']
        text_features = ['text_length', 'word_count', 'avg_word_length', 'caps_ratio', 'exclamation_count', 'question_count', 'ellipsis_count']
        feature_names = pat_features + sent_features + text_features
        return feature_names


#test
if __name__ == "__main__":
    extractor = SimpleFeatureExtractor()

    sample_review = "This app keeps crashing after the latest update! Very frustrating."
    features = extractor.extract_features(sample_review)

    print("Sample Review:", sample_review)
    print("\nExtracted Features:")
    for feature, value in features.items():
        print(f"  {feature}: {value}")

    print(f"\nTotal features: {len(features)}")
    print(f"Feature names: {extractor.get_feature_names()}")
