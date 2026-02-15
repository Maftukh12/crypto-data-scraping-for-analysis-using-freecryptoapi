"""
Configuration file for Crypto Data Scraping System
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Configuration
API_KEY = os.getenv("FREECRYPTO_API_KEY")
BASE_URL = os.getenv("FREECRYPTO_BASE_URL", "https://api.freecryptoapi.com/v1")

# Validate API key
if not API_KEY:
    raise ValueError(
        "API key not found! Please create a .env file with FREECRYPTO_API_KEY. "
        "See .env.example for template."
    )

# Alternative base URLs to try if primary fails
ALTERNATIVE_URLS = [
    "https://freecryptoapi.com/api/v1",
    "https://api.freecryptoapi.com"
]

# Default cryptocurrencies to track
DEFAULT_CRYPTOS = [
    "BTC",   # Bitcoin
    "ETH",   # Ethereum
    "BNB",   # Binance Coin
    "XRP",   # Ripple
    "ADA",   # Cardano
    "DOGE",  # Dogecoin
    "SOL",   # Solana
    "MATIC", # Polygon
    "DOT",   # Polkadot
    "AVAX"   # Avalanche
]

# Fiat currencies for conversion
FIAT_CURRENCIES = ["USD", "EUR", "GBP", "JPY", "IDR"]

# Data storage configuration
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
LIVE_PRICES_DIR = DATA_DIR / "live_prices"
HISTORICAL_DIR = DATA_DIR / "historical"
ANALYSIS_DIR = DATA_DIR / "analysis"

# Create directories if they don't exist
for directory in [DATA_DIR, LIVE_PRICES_DIR, HISTORICAL_DIR, ANALYSIS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Rate limiting (to avoid exceeding 100k requests/month)
# Assuming 30 days/month: 100,000 / 30 = ~3,333 requests/day
# Being conservative: 2,000 requests/day = ~83 requests/hour
MAX_REQUESTS_PER_HOUR = 80
REQUEST_DELAY = 1  # seconds between requests

# Logging configuration
LOG_LEVEL = "INFO"
LOG_FILE = DATA_DIR / "scraper.log"

# Export formats
EXPORT_FORMATS = ["csv", "json"]
