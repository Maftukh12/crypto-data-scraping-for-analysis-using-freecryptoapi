"""
Demo script with mock data to demonstrate the crypto scraping system
This script simulates API responses for testing purposes
"""
import pandas as pd
from datetime import datetime, timedelta
import random
import json
from pathlib import Path
import config
from data_collector import DataCollector
from analyzer import CryptoAnalyzer

def generate_mock_price_data(symbols, num_snapshots=5):
    """Generate mock cryptocurrency price data"""
    
    # Base prices for cryptocurrencies
    base_prices = {
        'BTC': 94250.45,
        'ETH': 3245.67,
        'BNB': 612.34,
        'XRP': 0.5234,
        'ADA': 0.4567,
        'DOGE': 0.0823,
        'SOL': 145.23,
        'MATIC': 0.8934,
        'DOT': 7.234,
        'AVAX': 38.45
    }
    
    all_data = []
    
    for i in range(num_snapshots):
        timestamp = datetime.now() - timedelta(hours=num_snapshots-i-1)
        
        for symbol in symbols:
            base_price = base_prices.get(symbol, 100.0)
            
            # Add some random variation
            price_variation = random.uniform(-0.05, 0.05)  # ±5%
            price = base_price * (1 + price_variation)
            
            change_24h = random.uniform(-10, 15)  # -10% to +15%
            change_7d = random.uniform(-20, 30)
            
            volume_24h = base_price * random.uniform(1e9, 5e9)
            market_cap = base_price * random.uniform(1e11, 2e12)
            
            record = {
                'timestamp': timestamp,
                'symbol': symbol,
                'currency': 'USD',
                'price': round(price, 2),
                'market_cap': round(market_cap, 2),
                'volume_24h': round(volume_24h, 2),
                'change_24h': round(change_24h, 2),
                'change_7d': round(change_7d, 2),
            }
            all_data.append(record)
    
    return pd.DataFrame(all_data)


def main():
    """Run demo with mock data"""
    
    print("=" * 70)
    print("CRYPTO SCRAPING SYSTEM - DEMO MODE")
    print("Using mock data for demonstration")
    print("=" * 70)
    print()
    
    # Generate mock data
    symbols = config.DEFAULT_CRYPTOS
    print(f"Generating mock data for {len(symbols)} cryptocurrencies...")
    print(f"Symbols: {', '.join(symbols)}")
    print()
    
    df = generate_mock_price_data(symbols, num_snapshots=10)
    
    print(f"Generated {len(df)} data records")
    print()
    
    # Save data using collector
    print("Saving data...")
    collector = DataCollector()
    
    # Save latest snapshot
    latest_df = df[df['timestamp'] == df['timestamp'].max()]
    paths = collector.save_snapshot(latest_df, "snapshot")
    
    print(f"Saved to:")
    print(f"  CSV: {paths['csv']}")
    print(f"  JSON: {paths['json']}")
    print()
    
    # Save all data as historical
    historical_path = config.HISTORICAL_DIR / "demo_historical.csv"
    df.to_csv(historical_path, index=False)
    print(f"Historical data saved to: {historical_path}")
    print()
    
    # Run analysis
    print("=" * 70)
    print("RUNNING ANALYSIS")
    print("=" * 70)
    print()
    
    analyzer = CryptoAnalyzer()
    
    # Statistics
    stats = analyzer.calculate_statistics(df)
    print("OVERALL STATISTICS:")
    print(f"  Total Records: {stats['total_records']}")
    print(f"  Cryptocurrencies: {', '.join(stats['symbols'])}")
    print(f"  Date Range: {stats['date_range']['start']} to {stats['date_range']['end']}")
    print()
    
    if 'price' in stats:
        print("PRICE STATISTICS:")
        print(f"  Average: ${stats['price']['mean']:,.2f}")
        print(f"  Median: ${stats['price']['median']:,.2f}")
        print(f"  Min: ${stats['price']['min']:,.2f}")
        print(f"  Max: ${stats['price']['max']:,.2f}")
        print()
    
    # Top performers
    top = analyzer.get_top_performers(df, 5)
    if not top.empty:
        print("TOP 5 PERFORMERS (24h):")
        for _, row in top.iterrows():
            print(f"  {row['symbol']}: +{row['change_24h']:.2f}% (${row['price']:,.2f})")
        print()
    
    # Bottom performers
    bottom = analyzer.get_bottom_performers(df, 5)
    if not bottom.empty:
        print("BOTTOM 5 PERFORMERS (24h):")
        for _, row in bottom.iterrows():
            print(f"  {row['symbol']}: {row['change_24h']:.2f}% (${row['price']:,.2f})")
        print()
    
    # Trends
    trends = analyzer.get_price_trends(df)
    if not trends.empty:
        print("PRICE TRENDS:")
        for _, row in trends.iterrows():
            print(f"  {row['symbol']}: {row['trend']} {row['price_change_pct']:.2f}% "
                  f"(Volatility: {row['volatility']:.2f}%)")
        print()
    
    # Generate report
    print("=" * 70)
    print("GENERATING REPORT")
    print("=" * 70)
    print()
    
    report_path = config.ANALYSIS_DIR / "demo_report.txt"
    report = analyzer.generate_report(df, report_path)
    print(report)
    
    print()
    print("=" * 70)
    print("DEMO COMPLETE!")
    print("=" * 70)
    print()
    print("Files created:")
    print(f"  1. {paths['latest_csv']}")
    print(f"  2. {paths['latest_json']}")
    print(f"  3. {historical_path}")
    print(f"  4. {report_path}")
    print()
    print("You can now:")
    print("  - Run 'python main.py' to use the interactive CLI")
    print("  - View the saved data files in the 'data/' directory")
    print("  - Modify config.py to customize settings")
    print()
    print("NOTE: This demo used mock data. To use real data:")
    print("  1. Verify your API key is active at freecryptoapi.com/panel")
    print("  2. Check the API documentation for correct endpoints")
    print("  3. Update crypto_scraper.py if needed")


if __name__ == "__main__":
    main()
