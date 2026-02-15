# Crypto Data Scraping System

Sistem scraping data cryptocurrency menggunakan FreeCryptoAPI untuk analisis pasar crypto.

## 🚀 Features

- **Live Price Scraping**: Mengumpulkan harga real-time untuk berbagai cryptocurrency
- **Data Storage**: Menyimpan data dalam format CSV dan JSON
- **Statistical Analysis**: Analisis statistik, volatility, dan trend
- **Interactive CLI**: Antarmuka command-line yang user-friendly
- **Report Generation**: Generate laporan analisis lengkap
- **Rate Limiting**: Otomatis mengatur request untuk menghindari quota overuse

## 📋 Prerequisites

- Python 3.7 atau lebih tinggi
- API Key dari FreeCryptoAPI (sudah dikonfigurasi)

## 🔧 Installation

1. **Clone atau download repository ini**

2. **Setup environment variables:**
```bash
# Copy .env.example ke .env
copy .env.example .env

# Edit .env dan masukkan API key Anda
# FREECRYPTO_API_KEY=your_api_key_here
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## 📖 Usage

### Menjalankan Aplikasi CLI

```bash
python main.py
```

Aplikasi akan menampilkan menu interaktif dengan opsi:

1. **Scrape Live Prices** - Mengumpulkan harga cryptocurrency terkini
2. **View Latest Data** - Melihat data terakhir yang dikumpulkan
3. **Analyze Historical Data** - Analisis data historis
4. **Compare Cryptocurrencies** - Membandingkan beberapa crypto
5. **Generate Report** - Membuat laporan analisis lengkap
6. **Test API Connection** - Tes koneksi ke API
7. **View Statistics** - Melihat statistik scraper

### Menggunakan Module Secara Langsung

#### Test API Connection
```python
from crypto_scraper import CryptoAPIClient

client = CryptoAPIClient()
client.test_connection()
```

#### Scrape Data
```python
from data_collector import DataCollector

collector = DataCollector()
df = collector.collect_live_prices(['BTC', 'ETH', 'BNB'])
paths = collector.save_snapshot(df)
print(f"Data saved to: {paths}")
```

#### Analyze Data
```python
from analyzer import CryptoAnalyzer

analyzer = CryptoAnalyzer()
df = analyzer.load_data('data/live_prices/snapshot_latest.csv')
report = analyzer.generate_report(df)
print(report)
```

## 📁 Project Structure

```
d:\data cryptod\
├── main.py                 # CLI application
├── crypto_scraper.py       # API client
├── data_collector.py       # Data collection module
├── analyzer.py             # Analysis module
├── config.py               # Configuration
├── requirements.txt        # Dependencies
├── README.md              # Documentation
└── data/                  # Data storage
    ├── live_prices/       # Real-time snapshots
    ├── historical/        # Historical data
    └── analysis/          # Analysis reports
```

## 🔑 API Configuration

API Key disimpan dengan aman di file `.env`:
- **File**: `.env` (tidak di-commit ke git)
- **Template**: `.env.example` (contoh konfigurasi)
- **Base URL**: `https://api.freecryptoapi.com/v1`
- **Tier**: Basic (100,000 requests/month)

> [!IMPORTANT]
> Jangan pernah commit file `.env` ke version control! File ini sudah ditambahkan ke `.gitignore`.

## 📊 Default Cryptocurrencies

Sistem secara default melacak:
- BTC (Bitcoin)
- ETH (Ethereum)
- BNB (Binance Coin)
- XRP (Ripple)
- ADA (Cardano)
- DOGE (Dogecoin)
- SOL (Solana)
- MATIC (Polygon)
- DOT (Polkadot)
- AVAX (Avalanche)

## 💾 Data Storage

Data disimpan dalam dua format:
- **CSV**: Untuk analisis dengan Excel/Pandas
- **JSON**: Untuk integrasi dengan aplikasi lain

File snapshot:
- `snapshot_YYYYMMDD_HHMMSS.csv/json` - Snapshot dengan timestamp
- `snapshot_latest.csv/json` - Snapshot terbaru (selalu diupdate)

## 📈 Analysis Features

- **Price Statistics**: Mean, median, min, max, standard deviation
- **Volatility Calculation**: Mengukur volatilitas harga
- **Trend Analysis**: Identifikasi trend naik/turun
- **Performance Ranking**: Top dan bottom performers
- **Comparison**: Membandingkan multiple cryptocurrencies

## ⚠️ Rate Limiting

Sistem mengimplementasikan rate limiting untuk menghindari quota overuse:
- Max 80 requests/hour
- 1 second delay antar request
- Otomatis retry pada rate limit error

## 🐛 Troubleshooting

### API Connection Failed
1. Periksa file `.env` sudah dibuat dan berisi API key
2. Verifikasi API key masih valid di freecryptoapi.com/panel
3. Periksa koneksi internet
4. Cek status FreeCryptoAPI service

### Missing API Key Error
```bash
# Pastikan file .env sudah dibuat
copy .env.example .env
# Edit .env dan masukkan API key Anda
```

### No Data Collected
1. Pastikan API key benar
2. Cek log file di `data/scraper.log`
3. Test koneksi dengan option 6 di menu

### Import Error
```bash
pip install -r requirements.txt --upgrade
```

## 📝 Logging

Log disimpan di `data/scraper.log` dengan informasi:
- API requests
- Errors dan warnings
- Data collection status

## 🔄 Upgrade to Pro

Untuk fitur advanced (RSI, MACD, OHLC historical data), upgrade ke tier Pro di:
https://freecryptoapi.com/panel

## 📧 Support

Untuk pertanyaan atau issue:
- Email: [email protected]
- FreeCryptoAPI Docs: https://freecryptoapi.com/documentation

## 📄 License

Free to use for personal and educational purposes.

---

**Developed with ❤️ for Crypto Analysis**
