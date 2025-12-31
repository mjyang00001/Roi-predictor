"""Configuration for Google Play Store scraper"""

# Target banking apps with their Play Store package IDs
BANKING_APPS = {
    "Chase Mobile": "com.chase.sig.android",
    "Wells Fargo Mobile": "com.wf.wellsfargomobile",
    "Bank of America Mobile": "com.infonow.bofa",
    "Citi Mobile": "com.citi.citimobile",
    "Capital One Mobile": "com.konylabs.capitalone",
}

# Scraping parameters
REVIEWS_PER_APP = 5000  
TEST_REVIEW_COUNT = 50  #INITIAL TESTING CHANGE LATER
LANGUAGE = "en"  
SORT_ORDER = "newest"  

# Rate limiting (be respectful to Play Store)
MIN_DELAY_SECONDS = 1.0  
MAX_DELAY_SECONDS = 3.0  
RETRY_ATTEMPTS = 3  
RETRY_DELAY_SECONDS = 5  

# Data validation
MIN_REVIEW_LENGTH = 10  
MAX_REVIEW_LENGTH = 10000  

# Output settings
OUTPUT_DIR = "data/raw"  
CHECKPOINT_INTERVAL = 500  
LOG_FILE = "logs/scraper.log"  

# Data quality thresholds
MAX_TRUNCATION_RATE = 0.3  # Warn if >30% reviews truncated
MIN_AVG_REVIEW_LENGTH = 50  # Warn if average review is too short
