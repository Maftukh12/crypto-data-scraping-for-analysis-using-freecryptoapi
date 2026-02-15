"""
Crypto API Client for FreeCryptoAPI
Handles all API interactions with error handling and retry logic
"""
import requests
import time
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import config

# Setup logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class CryptoAPIClient:
    """Client for interacting with FreeCryptoAPI"""
    
    def __init__(self, api_key: str = None):
        """
        Initialize the API client
        
        Args:
            api_key: FreeCryptoAPI key (defaults to config.API_KEY)
        """
        self.api_key = api_key or config.API_KEY
        self.base_url = config.BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'CryptoScraper/1.0',
            'Accept': 'application/json'
        })
        self.request_count = 0
        self.last_request_time = None
        
    def _make_request(self, endpoint: str, params: Dict = None, retry: int = 3) -> Optional[Dict]:
        """
        Make API request with retry logic
        
        Args:
            endpoint: API endpoint (e.g., '/price')
            params: Query parameters
            retry: Number of retry attempts
            
        Returns:
            JSON response as dictionary or None on failure
        """
        if params is None:
            params = {}
        
        # Add API key to params
        params['apikey'] = self.api_key
        
        # Rate limiting
        if self.last_request_time:
            elapsed = time.time() - self.last_request_time
            if elapsed < config.REQUEST_DELAY:
                time.sleep(config.REQUEST_DELAY - elapsed)
        
        url = f"{self.base_url}{endpoint}"
        
        for attempt in range(retry):
            try:
                logger.debug(f"Making request to {url} with params: {params}")
                response = self.session.get(url, params=params, timeout=10)
                self.last_request_time = time.time()
                self.request_count += 1
                
                if response.status_code == 200:
                    logger.info(f"Successfully fetched data from {endpoint}")
                    return response.json()
                elif response.status_code == 401:
                    logger.error("Invalid API key")
                    return None
                elif response.status_code == 429:
                    logger.warning("Rate limit exceeded, waiting...")
                    time.sleep(5 * (attempt + 1))
                    continue
                else:
                    logger.error(f"API error: {response.status_code} - {response.text}")
                    
            except requests.exceptions.Timeout:
                logger.warning(f"Request timeout (attempt {attempt + 1}/{retry})")
                time.sleep(2 * (attempt + 1))
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error: {e}")
                time.sleep(2 * (attempt + 1))
        
        return None
    
    def get_price(self, symbol: str, convert: str = "USD") -> Optional[Dict]:
        """
        Get current price for a cryptocurrency
        
        Args:
            symbol: Crypto symbol (e.g., 'BTC', 'ETH')
            convert: Currency to convert to (default: USD)
            
        Returns:
            Price data dictionary or None
        """
        params = {
            'symbol': symbol.upper(),
            'convert': convert.upper()
        }
        return self._make_request('/price', params)
    
    def get_multiple_prices(self, symbols: List[str], convert: str = "USD") -> Dict[str, Any]:
        """
        Get prices for multiple cryptocurrencies
        
        Args:
            symbols: List of crypto symbols
            convert: Currency to convert to
            
        Returns:
            Dictionary mapping symbols to their price data
        """
        results = {}
        for symbol in symbols:
            data = self.get_price(symbol, convert)
            if data:
                results[symbol] = data
            time.sleep(0.5)  # Small delay between requests
        return results
    
    def get_conversion(self, amount: float, from_currency: str, to_currency: str) -> Optional[Dict]:
        """
        Convert between cryptocurrencies or to fiat
        
        Args:
            amount: Amount to convert
            from_currency: Source currency
            to_currency: Target currency
            
        Returns:
            Conversion data or None
        """
        params = {
            'amount': amount,
            'from': from_currency.upper(),
            'to': to_currency.upper()
        }
        return self._make_request('/convert', params)
    
    def get_market_data(self, symbol: str) -> Optional[Dict]:
        """
        Get comprehensive market data for a cryptocurrency
        
        Args:
            symbol: Crypto symbol
            
        Returns:
            Market data dictionary or None
        """
        params = {'symbol': symbol.upper()}
        return self._make_request('/market', params)
    
    def test_connection(self) -> bool:
        """
        Test API connection
        
        Returns:
            True if connection successful, False otherwise
        """
        logger.info("Testing API connection...")
        result = self.get_price('BTC')
        if result:
            logger.info("✓ API connection successful!")
            return True
        else:
            logger.error("✗ API connection failed")
            return False
    
    def get_stats(self) -> Dict:
        """
        Get client statistics
        
        Returns:
            Dictionary with request count and other stats
        """
        return {
            'total_requests': self.request_count,
            'api_key': self.api_key[:8] + '...' if self.api_key else None,
            'base_url': self.base_url
        }


if __name__ == "__main__":
    # Test the client
    client = CryptoAPIClient()
    
    print("Testing API connection...")
    if client.test_connection():
        print("\nFetching Bitcoin price...")
        btc_data = client.get_price('BTC')
        if btc_data:
            print(f"BTC Price Data: {btc_data}")
        
        print("\nFetching multiple prices...")
        prices = client.get_multiple_prices(['BTC', 'ETH', 'BNB'])
        for symbol, data in prices.items():
            print(f"{symbol}: {data}")
        
        print(f"\nClient Stats: {client.get_stats()}")
