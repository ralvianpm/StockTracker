import yfinance as yf
from typing import List, Optional, Dict
from datetime import datetime
from loguru import logger

from .models import StockData


class YahooFinanceScraper:
    """Scrape stock data from Yahoo Finance (FREE, no API key)"""
    
    def get_stock(self, symbol: str, name: str = "") -> Optional[StockData]:
        """Get single stock data"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            if not info or "currentPrice" not in info:
                logger.warning(f"No data found for {symbol}")
                return None
            
            stock = StockData(
                symbol=symbol,
                name=name or info.get("shortName", symbol),
                current_price=info.get("currentPrice", 0) or info.get("regularMarketPrice", 0),
                previous_close=info.get("previousClose", 0) or info.get("regularMarketPreviousClose", 0),
                open_price=info.get("open", 0) or info.get("regularMarketOpen", 0),
                day_high=info.get("dayHigh", 0) or info.get("regularMarketDayHigh", 0),
                day_low=info.get("dayLow", 0) or info.get("regularMarketDayLow", 0),
                volume=info.get("volume", 0) or 0,
                market_cap=info.get("marketCap", None),
                timestamp=datetime.now(),
            )
            
            logger.info(f"Got {symbol}: {stock.format_price()} ({stock.format_change()})")
            return stock
            
        except Exception as e:
            logger.error(f"Error fetching {symbol}: {e}")
            return None
    
    def get_stocks(self, symbols: List[str], names: Dict[str, str] = None) -> List[StockData]:
        """Get multiple stocks"""
        stocks = []
        names = names or {}
        
        for symbol in symbols:
            stock = self.get_stock(symbol, names.get(symbol, symbol))
            if stock:
                stocks.append(stock)
        
        return stocks
    
    def get_historical(self, symbol: str, period: str = "1mo", interval: str = "1d") -> Optional[Dict]:
        """Get historical price data"""
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period, interval=interval)
            
            if hist.empty:
                return None
            
            return {
                "symbol": symbol,
                "dates": hist.index.tolist(),
                "closes": hist["Close"].tolist(),
                "volumes": hist["Volume"].tolist(),
                "highs": hist["High"].tolist(),
                "lows": hist["Low"].tolist(),
            }
        except Exception as e:
            logger.error(f"Error fetching historical {symbol}: {e}")
            return None


def get_stock_info(symbol: str) -> Optional[StockData]:
    """Quick function to get single stock"""
    scraper = YahooFinanceScraper()
    return scraper.get_stock(symbol)
