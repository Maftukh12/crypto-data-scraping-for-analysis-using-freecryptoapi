"""
Crypto Data Scraping System - Main CLI Application
Interactive command-line interface for cryptocurrency data collection and analysis
"""
import sys
import logging
from datetime import datetime
from pathlib import Path
from tabulate import tabulate
from colorama import init, Fore, Style
import config
from crypto_scraper import CryptoAPIClient
from data_collector import DataCollector
from analyzer import CryptoAnalyzer

# Initialize colorama for Windows
init(autoreset=True)

logger = logging.getLogger(__name__)


class CryptoScraperCLI:
    """Command-line interface for crypto scraper"""
    
    def __init__(self):
        """Initialize CLI"""
        self.client = CryptoAPIClient()
        self.collector = DataCollector(self.client)
        self.analyzer = CryptoAnalyzer()
        
    def print_header(self):
        """Print application header"""
        print(f"\n{Fore.CYAN}{'=' * 70}")
        print(f"{Fore.CYAN}{'CRYPTO DATA SCRAPING SYSTEM':^70}")
        print(f"{Fore.CYAN}{'Powered by FreeCryptoAPI':^70}")
        print(f"{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}\n")
    
    def print_menu(self):
        """Print main menu"""
        menu_items = [
            ["1", "Scrape Live Prices", "Collect current cryptocurrency prices"],
            ["2", "View Latest Data", "Display most recent collected data"],
            ["3", "Analyze Historical Data", "Run analysis on collected data"],
            ["4", "Compare Cryptocurrencies", "Compare multiple cryptos"],
            ["5", "Generate Report", "Create detailed analysis report"],
            ["6", "Test API Connection", "Verify API connectivity"],
            ["7", "View Statistics", "Show scraper statistics"],
            ["0", "Exit", "Quit application"]
        ]
        
        print(f"{Fore.YELLOW}MAIN MENU:{Style.RESET_ALL}")
        print(tabulate(menu_items, headers=["Option", "Action", "Description"], 
                      tablefmt="grid"))
        print()
    
    def scrape_live_prices(self):
        """Scrape live cryptocurrency prices"""
        print(f"\n{Fore.GREEN}=== SCRAPE LIVE PRICES ==={Style.RESET_ALL}\n")
        
        # Ask for custom symbols or use defaults
        use_default = input(f"Use default cryptocurrencies ({', '.join(config.DEFAULT_CRYPTOS[:5])}...)? (y/n): ").lower()
        
        if use_default == 'y':
            symbols = config.DEFAULT_CRYPTOS
        else:
            symbols_input = input("Enter cryptocurrency symbols (comma-separated, e.g., BTC,ETH,BNB): ")
            symbols = [s.strip().upper() for s in symbols_input.split(',')]
        
        currency = input("Convert to currency (default: USD): ").upper() or "USD"
        
        print(f"\n{Fore.CYAN}Collecting data for {len(symbols)} cryptocurrencies...{Style.RESET_ALL}\n")
        
        try:
            df = self.collector.collect_live_prices(symbols, currency)
            
            if df.empty:
                print(f"{Fore.RED}No data collected. Please check your API key and connection.{Style.RESET_ALL}")
                return
            
            # Display collected data
            display_df = df[['symbol', 'price', 'change_24h', 'volume_24h', 'market_cap']].copy()
            display_df['price'] = display_df['price'].apply(lambda x: f"${x:,.2f}")
            display_df['change_24h'] = display_df['change_24h'].apply(lambda x: f"{x:+.2f}%")
            display_df['volume_24h'] = display_df['volume_24h'].apply(lambda x: f"${x:,.0f}")
            display_df['market_cap'] = display_df['market_cap'].apply(lambda x: f"${x:,.0f}")
            
            print(tabulate(display_df, headers='keys', tablefmt='grid', showindex=False))
            
            # Save data
            save = input(f"\n{Fore.YELLOW}Save this data? (y/n): {Style.RESET_ALL}").lower()
            if save == 'y':
                paths = self.collector.save_snapshot(df, "snapshot")
                print(f"\n{Fore.GREEN}✓ Data saved successfully!{Style.RESET_ALL}")
                print(f"  CSV: {paths['csv']}")
                print(f"  JSON: {paths['json']}")
            
        except Exception as e:
            print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}")
            logger.error(f"Error in scrape_live_prices: {e}")
    
    def view_latest_data(self):
        """View latest collected data"""
        print(f"\n{Fore.GREEN}=== LATEST DATA ==={Style.RESET_ALL}\n")
        
        latest_csv = config.LIVE_PRICES_DIR / "snapshot_latest.csv"
        
        if not latest_csv.exists():
            print(f"{Fore.YELLOW}No data available. Please scrape data first (Option 1).{Style.RESET_ALL}")
            return
        
        try:
            df = self.analyzer.load_data(latest_csv)
            
            if df.empty:
                print(f"{Fore.YELLOW}No data found.{Style.RESET_ALL}")
                return
            
            # Display data
            display_df = df[['symbol', 'price', 'change_24h', 'volume_24h']].copy()
            display_df['price'] = display_df['price'].apply(lambda x: f"${x:,.2f}")
            display_df['change_24h'] = display_df['change_24h'].apply(lambda x: f"{x:+.2f}%")
            display_df['volume_24h'] = display_df['volume_24h'].apply(lambda x: f"${x:,.0f}")
            
            print(tabulate(display_df, headers='keys', tablefmt='grid', showindex=False))
            print(f"\n{Fore.CYAN}Timestamp: {df['timestamp'].iloc[0]}{Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}")
    
    def analyze_historical_data(self):
        """Analyze historical data"""
        print(f"\n{Fore.GREEN}=== ANALYZE HISTORICAL DATA ==={Style.RESET_ALL}\n")
        
        # Aggregate all snapshots
        print(f"{Fore.CYAN}Aggregating historical data...{Style.RESET_ALL}")
        df = self.collector.aggregate_historical_data()
        
        if df.empty:
            print(f"{Fore.YELLOW}No historical data available.{Style.RESET_ALL}")
            return
        
        # Calculate statistics
        stats = self.analyzer.calculate_statistics(df)
        
        print(f"\n{Fore.YELLOW}OVERALL STATISTICS:{Style.RESET_ALL}")
        print(f"Total Records: {stats['total_records']}")
        print(f"Cryptocurrencies: {', '.join(stats['symbols'])}")
        print(f"Date Range: {stats['date_range']['start']} to {stats['date_range']['end']}")
        
        if 'price' in stats:
            print(f"\n{Fore.YELLOW}PRICE STATISTICS:{Style.RESET_ALL}")
            print(f"  Average: ${stats['price']['mean']:,.2f}")
            print(f"  Median: ${stats['price']['median']:,.2f}")
            print(f"  Min: ${stats['price']['min']:,.2f}")
            print(f"  Max: ${stats['price']['max']:,.2f}")
        
        # Show trends
        trends = self.analyzer.get_price_trends(df)
        if not trends.empty:
            print(f"\n{Fore.YELLOW}PRICE TRENDS:{Style.RESET_ALL}")
            display_trends = trends[['symbol', 'trend', 'price_change_pct', 'volatility']].copy()
            display_trends['price_change_pct'] = display_trends['price_change_pct'].apply(lambda x: f"{x:+.2f}%")
            display_trends['volatility'] = display_trends['volatility'].apply(lambda x: f"{x:.2f}%")
            print(tabulate(display_trends, headers='keys', tablefmt='grid', showindex=False))
    
    def compare_cryptocurrencies(self):
        """Compare multiple cryptocurrencies"""
        print(f"\n{Fore.GREEN}=== COMPARE CRYPTOCURRENCIES ==={Style.RESET_ALL}\n")
        
        latest_csv = config.LIVE_PRICES_DIR / "snapshot_latest.csv"
        
        if not latest_csv.exists():
            print(f"{Fore.YELLOW}No data available. Please scrape data first.{Style.RESET_ALL}")
            return
        
        df = self.analyzer.load_data(latest_csv)
        available_symbols = df['symbol'].unique().tolist()
        
        print(f"Available cryptocurrencies: {', '.join(available_symbols)}")
        symbols_input = input("\nEnter symbols to compare (comma-separated): ")
        symbols = [s.strip().upper() for s in symbols_input.split(',')]
        
        comparison = self.analyzer.compare_cryptocurrencies(df, symbols)
        
        if comparison.empty:
            print(f"{Fore.YELLOW}No data found for selected symbols.{Style.RESET_ALL}")
            return
        
        # Format for display
        display_comp = comparison.copy()
        display_comp['current_price'] = display_comp['current_price'].apply(lambda x: f"${x:,.2f}")
        display_comp['change_24h'] = display_comp['change_24h'].apply(lambda x: f"{x:+.2f}%")
        display_comp['volume_24h'] = display_comp['volume_24h'].apply(lambda x: f"${x:,.0f}")
        
        print(f"\n{tabulate(display_comp, headers='keys', tablefmt='grid', showindex=False)}")
    
    def generate_report(self):
        """Generate analysis report"""
        print(f"\n{Fore.GREEN}=== GENERATE REPORT ==={Style.RESET_ALL}\n")
        
        # Aggregate data
        df = self.collector.aggregate_historical_data()
        
        if df.empty:
            print(f"{Fore.YELLOW}No data available for report generation.{Style.RESET_ALL}")
            return
        
        # Generate report
        report_path = config.ANALYSIS_DIR / f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        report = self.analyzer.generate_report(df, report_path)
        
        print(report)
        print(f"\n{Fore.GREEN}✓ Report saved to: {report_path}{Style.RESET_ALL}")
    
    def test_connection(self):
        """Test API connection"""
        print(f"\n{Fore.GREEN}=== TEST API CONNECTION ==={Style.RESET_ALL}\n")
        
        print(f"{Fore.CYAN}Testing connection to FreeCryptoAPI...{Style.RESET_ALL}\n")
        
        if self.client.test_connection():
            print(f"{Fore.GREEN}✓ API connection successful!{Style.RESET_ALL}")
            
            # Get BTC price as test
            btc_data = self.client.get_price('BTC')
            if btc_data:
                print(f"\nSample data (BTC):")
                print(f"  Price: ${btc_data.get('price', 'N/A')}")
                print(f"  24h Change: {btc_data.get('change_24h', 'N/A')}%")
        else:
            print(f"{Fore.RED}✗ API connection failed{Style.RESET_ALL}")
            print(f"\nPlease check:")
            print(f"  1. Your API key is correct")
            print(f"  2. You have internet connection")
            print(f"  3. FreeCryptoAPI service is available")
    
    def view_statistics(self):
        """View scraper statistics"""
        print(f"\n{Fore.GREEN}=== SCRAPER STATISTICS ==={Style.RESET_ALL}\n")
        
        client_stats = self.client.get_stats()
        collector_stats = self.collector.get_cache_stats()
        
        stats_data = [
            ["API Key", client_stats['api_key']],
            ["Base URL", client_stats['base_url']],
            ["Total API Requests", client_stats['total_requests']],
            ["Cached Records", collector_stats['cached_records']],
            ["Data Directory", str(config.DATA_DIR)]
        ]
        
        print(tabulate(stats_data, headers=["Metric", "Value"], tablefmt='grid'))
        
        # Count saved files
        csv_files = list(config.LIVE_PRICES_DIR.glob("*.csv"))
        json_files = list(config.LIVE_PRICES_DIR.glob("*.json"))
        
        print(f"\n{Fore.YELLOW}SAVED FILES:{Style.RESET_ALL}")
        print(f"  CSV files: {len(csv_files)}")
        print(f"  JSON files: {len(json_files)}")
    
    def run(self):
        """Run the CLI application"""
        self.print_header()
        
        while True:
            self.print_menu()
            choice = input(f"{Fore.CYAN}Select an option: {Style.RESET_ALL}").strip()
            
            if choice == '1':
                self.scrape_live_prices()
            elif choice == '2':
                self.view_latest_data()
            elif choice == '3':
                self.analyze_historical_data()
            elif choice == '4':
                self.compare_cryptocurrencies()
            elif choice == '5':
                self.generate_report()
            elif choice == '6':
                self.test_connection()
            elif choice == '7':
                self.view_statistics()
            elif choice == '0':
                print(f"\n{Fore.GREEN}Thank you for using Crypto Data Scraping System!{Style.RESET_ALL}\n")
                break
            else:
                print(f"{Fore.RED}Invalid option. Please try again.{Style.RESET_ALL}")
            
            input(f"\n{Fore.CYAN}Press Enter to continue...{Style.RESET_ALL}")


def main():
    """Main entry point"""
    try:
        cli = CryptoScraperCLI()
        cli.run()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}Operation cancelled by user.{Style.RESET_ALL}\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}Fatal error: {e}{Style.RESET_ALL}\n")
        logger.error(f"Fatal error in main: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
