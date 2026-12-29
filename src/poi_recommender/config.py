# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
USER_FILE = RAW_DATA_DIR / "yelp_academic_dataset_user.json"
REVIEW_FILE = RAW_DATA_DIR / "yelp_academic_dataset_review.json"
BUSINESS_FILE = RAW_DATA_DIR / "yelp_academic_dataset_business.json"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
RESULTS_DIR = PROJECT_ROOT / "results"

DEFAULT_MAX_REVIEWS = 300_000
DEFAULT_MIN_USER_INTERACTIONS = 2
DEFAULT_MIN_BUSINESS_INTERACTIONS = 2
DEFAULT_TOP_K = 5
DEFAULT_MIN_RELEVANT_STARS = 4.0
RANDOM_SEED = 42
