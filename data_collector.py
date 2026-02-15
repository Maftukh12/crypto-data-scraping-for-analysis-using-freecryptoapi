"""
Data Collector Module
Handles scraping and storing cryptocurrency data
"""
import pandas as pd
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import config
from crypto_scraper import CryptoAPIClient

logger = logging.getLogger(__name__)


class DataCollector:
    """Collects and stores cryptocurrency data"""
    
    def __init__(self, api_client: CryptoAPIClient = None):
        """
        Initialize data collector
        
        Args:
            api_client: CryptoAPIClient instance (creates new if None)
        """
        self.client = api_client or CryptoAPIClient()
        self.data_cache = []
        
    def collect_live_prices(self, symbols: List[str] = None, convert: str = "USD") -> pd.DataFrame:
        """
        Collect live prices for cryptocurrencies
        
        Args:
            symbols: List of crypto symbols (uses DEFAULT_CRYPTOS if None)
            convert: Currency to convert to
            
        Returns:
            DataFrame with price data
        """
        if symbols is None:
            symbols = config.DEFAULT_CRYPTOS
        
        logger.info(f"Collecting live prices for {len(symbols)} cryptocurrencies...")
        
        data_records = []
        timestamp = datetime.now()
        
        for symbol in symbols:
            try:
                price_data = self.client.get_price(symbol, convert)
                
                if price_data:
                    record = {
                        'timestamp': timestamp,
                        'symbol': symbol,
                        'currency': convert,
                        'price': price_data.get('price', 0),
                        'market_cap': price_data.get('market_cap', 0),
                        'volume_24h': price_data.get('volume_24h', 0),
                        'change_24h': price_data.get('change_24h', 0),
                        'change_7d': price_data.get('change_7d', 0),
                    }
                    data_records.append(record)
                    logger.info(f"✓ Collected {symbol}: ${record['price']:.2f}")
                else:
                    logger.warning(f"✗ Failed to collect {symbol}")
                    
            except Exception as e:
                logger.error(f"Error collecting {symbol}: {e}")
        
        df = pd.DataFrame(data_records)
        self.data_cache.extend(data_records)
        
        logger.info(f"Successfully collected {len(data_records)}/{len(symbols)} prices")
        return df
    
    def collect_conversions(self, amount: float, from_currencies: List[str], 
                          to_currencies: List[str]) -> pd.DataFrame:
        """
        Collect conversion rates
        
        Args:
            amount: Amount to convert
            from_currencies: Source currencies
            to_currencies: Target currencies
            
        Returns:
            DataFrame with conversion data
        """
        logger.info(f"Collecting conversion rates...")
        
        data_records = []
        timestamp = datetime.now()
        
        for from_curr in from_currencies:
            for to_curr in to_currencies:
                if from_curr == to_curr:
                    continue
                    
                try:
                    conv_data = self.client.get_conversion(amount, from_curr, to_curr)
                    
                    if conv_data:
                        record = {
                            'timestamp': timestamp,
                            'from_currency': from_curr,
                            'to_currency': to_curr,
                            'amount': amount,
                            'converted_amount': conv_data.get('result', 0),
                            'rate': conv_data.get('rate', 0)
                        }
                        data_records.append(record)
                        logger.info(f"✓ {from_curr} → {to_curr}: {record['rate']:.6f}")
                        
                except Exception as e:
                    logger.error(f"Error converting {from_curr} to {to_curr}: {e}")
        
        df = pd.DataFrame(data_records)
        return df
    
    def save_to_csv(self, df: pd.DataFrame, filename: str, directory: Path = None) -> Path:
        """
        Save DataFrame to CSV
        
        Args:
            df: DataFrame to save
            filename: Output filename
            directory: Output directory (defaults to LIVE_PRICES_DIR)
            
        Returns:
            Path to saved file
        """
        if directory is None:
            directory = config.LIVE_PRICES_DIR
        
        filepath = directory / filename
        df.to_csv(filepath, index=False)
        logger.info(f"Saved CSV to {filepath}")
        return filepath
    
    def save_to_json(self, df: pd.DataFrame, filename: str, directory: Path = None) -> Path:
        """
        Save DataFrame to JSON
        
        Args:
            df: DataFrame to save
            filename: Output filename
            directory: Output directory (defaults to LIVE_PRICES_DIR)
            
        Returns:
            Path to saved file
        """
        if directory is None:
            directory = config.LIVE_PRICES_DIR
        
        filepath = directory / filename
        df.to_json(filepath, orient='records', date_format='iso', indent=2)
        logger.info(f"Saved JSON to {filepath}")
        return filepath
    
    def save_snapshot(self, df: pd.DataFrame, prefix: str = "snapshot") -> Dict[str, Path]:
        """
        Save data snapshot in both CSV and JSON formats
        
        Args:
            df: DataFrame to save
            prefix: Filename prefix
            
        Returns:
            Dictionary with paths to saved files
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        csv_filename = f"{prefix}_{timestamp}.csv"
        json_filename = f"{prefix}_{timestamp}.json"
        
        csv_path = self.save_to_csv(df, csv_filename)
        json_path = self.save_to_json(df, json_filename)
        
        # Also save as "latest" for easy access
        latest_csv = self.save_to_csv(df, f"{prefix}_latest.csv")
        latest_json = self.save_to_json(df, f"{prefix}_latest.json")
        
        return {
            'csv': csv_path,
            'json': json_path,
            'latest_csv': latest_csv,
            'latest_json': latest_json
        }
    
    def aggregate_historical_data(self, source_dir: Path = None) -> pd.DataFrame:
        """
        Aggregate all historical snapshots into single DataFrame
        
        Args:
            source_dir: Directory containing snapshot files
            
        Returns:
            Aggregated DataFrame
        """
        if source_dir is None:
            source_dir = config.LIVE_PRICES_DIR
        
        csv_files = list(source_dir.glob("snapshot_*.csv"))
        
        if not csv_files:
            logger.warning("No snapshot files found")
            return pd.DataFrame()
        
        logger.info(f"Aggregating {len(csv_files)} snapshot files...")
        
        dfs = []
        for csv_file in csv_files:
            try:
                df = pd.read_csv(csv_file)
                dfs.append(df)
            except Exception as e:
                logger.error(f"Error reading {csv_file}: {e}")
        
        if dfs:
            aggregated = pd.concat(dfs, ignore_index=True)
            aggregated['timestamp'] = pd.to_datetime(aggregated['timestamp'])
            aggregated = aggregated.sort_values('timestamp')
            logger.info(f"Aggregated {len(aggregated)} records")
            return aggregated
        
        return pd.DataFrame()
    
    def get_cache_stats(self) -> Dict:
        """Get statistics about cached data"""
        return {
            'cached_records': len(self.data_cache),
            'client_requests': self.client.request_count
        }


if __name__ == "__main__":
    # Test the collector
    collector = DataCollector()
    
    print("Collecting live prices...")
    df = collector.collect_live_prices(['BTC', 'ETH', 'BNB'])
    print(df)
    
    print("\nSaving snapshot...")
    paths = collector.save_snapshot(df)
    print(f"Saved to: {paths}")
    
    print(f"\nStats: {collector.get_cache_stats()}")
