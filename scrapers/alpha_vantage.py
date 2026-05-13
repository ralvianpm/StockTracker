"""
Alpha Vantage - Stock data source
API: https://www.alphavantage.co/documentation/
Free tier: 25 requests/day, 5 requests/minute
"""

import requests
import time
from typing import Optional, Dict, List
from datetime import datetime
from loguru import logger


class AlphaVantageScraper:
    """Stock data from Alpha Vantage"""
    
    BASE_URL = "https://www.alphavantage.co/query"
    API_KEY = "53PD00UKIACQBK9Z"  # User provided key
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or self.API_KEY
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        })
    
    def _make_request(self, params: dict) -> Optional[dict]:
        """Make API request with rate limit handling"""
        params["apikey"] = self.api_key
        
        try:
            resp = self.session.get(self.BASE_URL, params=params, timeout=10)
            
            if resp.status_code == 429:
                logger.warning("Rate limited by Alpha Vantage")
                return None
            
            resp.raise_for_status()
            return resp.json()
            
        except Exception as e:
            logger.error(f"Request error: {e}")
            return None
    
    def get_quote(self, symbol: str) -> Optional[Dict]:
        """Get real-time quote for a symbol"""
        params = {
            "function": "GLOBAL_QUOTE",
            "symbol": symbol,
        }
        
        data = self._make_request(params)
        
        if not data or "Global Quote" not in data or not data["Global Quote"]:
            logger.warning(f"No data for {symbol}")
            return None
        
        q = data["Global Quote"]
        
        return {
            "symbol": symbol,
            "price": float(q.get("05. price", 0)),
            "change": float(q.get("09. change", 0)),
            "change_percent": float(q.get("10. change percent", "0").replace("%", "")),
            "volume": int(q.get("06. volume", 0)),
            "high": float(q.get("03. high", 0)),
            "low": float(q.get("04. low", 0)),
            "open": float(q.get("02. open", 0)),
            "previous_close": float(q.get("08. previous close", 0)),
            "timestamp": q.get("07. latest trading day", ""),
        }
    
    def get_multiple_quotes(self, symbols: List[str]) -> List[Dict]:
        """Get quotes for multiple symbols with rate limiting"""
        results = []
        
        for i, symbol in enumerate(symbols):
            quote = self.get_quote(symbol)
            if quote:
                results.append(quote)
            
            # Rate limit: 1 request per 12 seconds for free tier
            if i < len(symbols) - 1:
                time.sleep(12)
        
        return results


def get_quote(symbol: str) -> Optional[Dict]:
    """Quick function to get single quote"""
    scraper = AlphaVantageScraper()
    return scraper.get_quote(symbol)
