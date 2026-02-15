"""
Test script to discover the correct FreeCryptoAPI endpoint
"""
import requests
import json

API_KEY = "gzgbpdqozw7oojzzir98"

# Try different endpoint configurations
test_configs = [
    {
        "name": "Config 1: Query param apikey",
        "url": "https://api.freecryptoapi.com/v1/price",
        "params": {"apikey": API_KEY, "symbol": "BTC"}
    },
    {
        "name": "Config 2: Query param api_key",
        "url": "https://api.freecryptoapi.com/v1/price",
        "params": {"api_key": API_KEY, "symbol": "BTC"}
    },
    {
        "name": "Config 3: Header Authorization",
        "url": "https://api.freecryptoapi.com/v1/price",
        "params": {"symbol": "BTC"},
        "headers": {"Authorization": f"Bearer {API_KEY}"}
    },
    {
        "name": "Config 4: Header X-API-Key",
        "url": "https://api.freecryptoapi.com/v1/price",
        "params": {"symbol": "BTC"},
        "headers": {"X-API-Key": API_KEY}
    },
    {
        "name": "Config 5: Different base URL",
        "url": "https://freecryptoapi.com/api/v1/price",
        "params": {"apikey": API_KEY, "symbol": "BTC"}
    },
    {
        "name": "Config 6: Crypto endpoint",
        "url": "https://api.freecryptoapi.com/v1/crypto",
        "params": {"apikey": API_KEY, "symbol": "BTC"}
    },
    {
        "name": "Config 7: Market endpoint",
        "url": "https://api.freecryptoapi.com/v1/market",
        "params": {"apikey": API_KEY, "symbol": "BTC"}
    },
    {
        "name": "Config 8: Ticker endpoint",
        "url": "https://api.freecryptoapi.com/v1/ticker",
        "params": {"apikey": API_KEY, "symbol": "BTC"}
    }
]

print("Testing FreeCryptoAPI Endpoints...\n")
print("=" * 70)

for config in test_configs:
    print(f"\n{config['name']}")
    print(f"URL: {config['url']}")
    
    try:
        headers = config.get('headers', {})
        headers['User-Agent'] = 'CryptoScraper/1.0'
        
        response = requests.get(
            config['url'],
            params=config['params'],
            headers=headers,
            timeout=10
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("[SUCCESS]")
            try:
                data = response.json()
                print(f"Response: {json.dumps(data, indent=2)}")
            except:
                print(f"Response (text): {response.text[:200]}")
        else:
            print("[FAILED]")
            print(f"Response: {response.text[:200]}")
            
    except Exception as e:
        print(f"[ERROR]: {e}")
    
    print("-" * 70)

print("\n" + "=" * 70)
print("Testing complete!")
