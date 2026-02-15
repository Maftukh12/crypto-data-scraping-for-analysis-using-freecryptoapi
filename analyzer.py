"""
Analyzer Module
Provides analysis functions for cryptocurrency data
"""
import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Optional
from pathlib import Path
import config

logger = logging.getLogger(__name__)


class CryptoAnalyzer:
    """Analyzes cryptocurrency data"""
    
    def __init__(self):
        """Initialize analyzer"""
        pass
    
    def load_data(self, filepath: Path) -> pd.DataFrame:
        """
        Load data from CSV file
        
        Args:
            filepath: Path to CSV file
            
        Returns:
            DataFrame with loaded data
        """
        try:
            df = pd.read_csv(filepath)
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            logger.info(f"Loaded {len(df)} records from {filepath}")
            return df
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            return pd.DataFrame()
    
    def calculate_statistics(self, df: pd.DataFrame, symbol: str = None) -> Dict:
        """
        Calculate basic statistics for cryptocurrency data
        
        Args:
            df: DataFrame with price data
            symbol: Specific symbol to analyze (analyzes all if None)
            
        Returns:
            Dictionary with statistics
        """
        if df.empty:
            return {}
        
        if symbol:
            df = df[df['symbol'] == symbol]
        
        stats = {
            'total_records': len(df),
            'symbols': df['symbol'].unique().tolist() if 'symbol' in df.columns else [],
            'date_range': {
                'start': df['timestamp'].min() if 'timestamp' in df.columns else None,
                'end': df['timestamp'].max() if 'timestamp' in df.columns else None
            }
        }
        
        if 'price' in df.columns:
            stats['price'] = {
                'mean': float(df['price'].mean()),
                'median': float(df['price'].median()),
                'min': float(df['price'].min()),
                'max': float(df['price'].max()),
                'std': float(df['price'].std())
            }
        
        if 'volume_24h' in df.columns:
            stats['volume_24h'] = {
                'mean': float(df['volume_24h'].mean()),
                'total': float(df['volume_24h'].sum())
            }
        
        if 'change_24h' in df.columns:
            stats['change_24h'] = {
                'mean': float(df['change_24h'].mean()),
                'positive_count': int((df['change_24h'] > 0).sum()),
                'negative_count': int((df['change_24h'] < 0).sum())
            }
        
        return stats
    
    def calculate_volatility(self, df: pd.DataFrame, symbol: str) -> float:
        """
        Calculate price volatility for a cryptocurrency
        
        Args:
            df: DataFrame with price data
            symbol: Cryptocurrency symbol
            
        Returns:
            Volatility (standard deviation of returns)
        """
        symbol_df = df[df['symbol'] == symbol].sort_values('timestamp')
        
        if len(symbol_df) < 2:
            return 0.0
        
        prices = symbol_df['price'].values
        returns = np.diff(prices) / prices[:-1]
        volatility = np.std(returns) * 100  # As percentage
        
        return float(volatility)
    
    def get_price_trends(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze price trends for all cryptocurrencies
        
        Args:
            df: DataFrame with price data
            
        Returns:
            DataFrame with trend analysis
        """
        if df.empty or 'symbol' not in df.columns:
            return pd.DataFrame()
        
        trends = []
        
        for symbol in df['symbol'].unique():
            symbol_df = df[df['symbol'] == symbol].sort_values('timestamp')
            
            if len(symbol_df) < 2:
                continue
            
            first_price = symbol_df.iloc[0]['price']
            last_price = symbol_df.iloc[-1]['price']
            price_change = ((last_price - first_price) / first_price) * 100
            
            trend = {
                'symbol': symbol,
                'first_price': first_price,
                'last_price': last_price,
                'price_change_pct': price_change,
                'trend': 'UP' if price_change > 0 else 'DOWN',
                'volatility': self.calculate_volatility(df, symbol),
                'data_points': len(symbol_df)
            }
            trends.append(trend)
        
        trends_df = pd.DataFrame(trends)
        trends_df = trends_df.sort_values('price_change_pct', ascending=False)
        
        return trends_df
    
    def get_top_performers(self, df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
        """
        Get top performing cryptocurrencies
        
        Args:
            df: DataFrame with price data
            n: Number of top performers to return
            
        Returns:
            DataFrame with top performers
        """
        if 'change_24h' not in df.columns:
            return pd.DataFrame()
        
        # Get latest data for each symbol
        latest = df.sort_values('timestamp').groupby('symbol').last().reset_index()
        top = latest.nlargest(n, 'change_24h')[['symbol', 'price', 'change_24h', 'volume_24h']]
        
        return top
    
    def get_bottom_performers(self, df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
        """
        Get worst performing cryptocurrencies
        
        Args:
            df: DataFrame with price data
            n: Number of bottom performers to return
            
        Returns:
            DataFrame with bottom performers
        """
        if 'change_24h' not in df.columns:
            return pd.DataFrame()
        
        # Get latest data for each symbol
        latest = df.sort_values('timestamp').groupby('symbol').last().reset_index()
        bottom = latest.nsmallest(n, 'change_24h')[['symbol', 'price', 'change_24h', 'volume_24h']]
        
        return bottom
    
    def compare_cryptocurrencies(self, df: pd.DataFrame, symbols: List[str]) -> pd.DataFrame:
        """
        Compare multiple cryptocurrencies
        
        Args:
            df: DataFrame with price data
            symbols: List of symbols to compare
            
        Returns:
            DataFrame with comparison data
        """
        comparison = []
        
        for symbol in symbols:
            symbol_df = df[df['symbol'] == symbol]
            
            if symbol_df.empty:
                continue
            
            latest = symbol_df.sort_values('timestamp').iloc[-1]
            stats = self.calculate_statistics(df, symbol)
            
            comp = {
                'symbol': symbol,
                'current_price': latest.get('price', 0),
                'change_24h': latest.get('change_24h', 0),
                'volume_24h': latest.get('volume_24h', 0),
                'market_cap': latest.get('market_cap', 0),
                'avg_price': stats.get('price', {}).get('mean', 0),
                'volatility': self.calculate_volatility(df, symbol)
            }
            comparison.append(comp)
        
        return pd.DataFrame(comparison)
    
    def generate_report(self, df: pd.DataFrame, output_file: Path = None) -> str:
        """
        Generate analysis report
        
        Args:
            df: DataFrame with price data
            output_file: Path to save report (optional)
            
        Returns:
            Report as string
        """
        report_lines = []
        report_lines.append("=" * 60)
        report_lines.append("CRYPTOCURRENCY ANALYSIS REPORT")
        report_lines.append("=" * 60)
        report_lines.append("")
        
        # Overall statistics
        stats = self.calculate_statistics(df)
        report_lines.append(f"Total Records: {stats.get('total_records', 0)}")
        report_lines.append(f"Cryptocurrencies: {', '.join(stats.get('symbols', []))}")
        
        date_range = stats.get('date_range', {})
        if date_range.get('start'):
            report_lines.append(f"Date Range: {date_range['start']} to {date_range['end']}")
        report_lines.append("")
        
        # Price statistics
        if 'price' in stats:
            report_lines.append("PRICE STATISTICS:")
            price_stats = stats['price']
            report_lines.append(f"  Average: ${price_stats['mean']:.2f}")
            report_lines.append(f"  Median: ${price_stats['median']:.2f}")
            report_lines.append(f"  Min: ${price_stats['min']:.2f}")
            report_lines.append(f"  Max: ${price_stats['max']:.2f}")
            report_lines.append(f"  Std Dev: ${price_stats['std']:.2f}")
            report_lines.append("")
        
        # Top performers
        top = self.get_top_performers(df, 5)
        if not top.empty:
            report_lines.append("TOP 5 PERFORMERS (24h):")
            for _, row in top.iterrows():
                report_lines.append(f"  {row['symbol']}: +{row['change_24h']:.2f}% (${row['price']:.2f})")
            report_lines.append("")
        
        # Bottom performers
        bottom = self.get_bottom_performers(df, 5)
        if not bottom.empty:
            report_lines.append("BOTTOM 5 PERFORMERS (24h):")
            for _, row in bottom.iterrows():
                report_lines.append(f"  {row['symbol']}: {row['change_24h']:.2f}% (${row['price']:.2f})")
            report_lines.append("")
        
        # Trends
        trends = self.get_price_trends(df)
        if not trends.empty:
            report_lines.append("PRICE TRENDS:")
            for _, row in trends.iterrows():
                report_lines.append(f"  {row['symbol']}: {row['trend']} {row['price_change_pct']:.2f}% "
                                  f"(Volatility: {row['volatility']:.2f}%)")
            report_lines.append("")
        
        report_lines.append("=" * 60)
        
        report = "\n".join(report_lines)
        
        if output_file:
            output_file.write_text(report)
            logger.info(f"Report saved to {output_file}")
        
        return report


def analyze_crypto_data(filepath: str):
    """
    Convenience function to analyze crypto data from file
    
    Args:
        filepath: Path to CSV file
    """
    analyzer = CryptoAnalyzer()
    df = analyzer.load_data(Path(filepath))
    
    if df.empty:
        print("No data to analyze")
        return
    
    report = analyzer.generate_report(df)
    print(report)
    
    # Save report
    report_path = config.ANALYSIS_DIR / f"report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.txt"
    report_path.write_text(report)
    print(f"\nReport saved to: {report_path}")


if __name__ == "__main__":
    # Test analyzer
    print("Analyzer module loaded successfully")
