from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict
from enum import Enum


class Market(Enum):
    INDONESIA = "IDX"
    US = "US"
    CRYPTO = "CRYPTO"


@dataclass
class StockData:
    """Stock data model"""
    symbol: str
    name: str = ""
    current_price: float = 0.0
    previous_close: float = 0.0
    open_price: float = 0.0
    day_high: float = 0.0
    day_low: float = 0.0
    volume: int = 0
    market_cap: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.now)
    change: float = 0.0
    change_percent: float = 0.0
    
    def __post_init__(self):
        if self.previous_close and self.previous_close > 0:
            self.change = self.current_price - self.previous_close
            self.change_percent = (self.change / self.previous_close) * 100
    
    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "name": self.name,
            "current_price": self.current_price,
            "previous_close": self.previous_close,
            "open_price": self.open_price,
            "day_high": self.day_high,
            "day_low": self.day_low,
            "volume": self.volume,
            "market_cap": self.market_cap,
            "change": self.change,
            "change_percent": self.change_percent,
            "timestamp": self.timestamp.isoformat(),
        }
    
    def format_price(self, currency: str = "IDR") -> str:
        if currency == "IDR":
            return f"Rp {self.current_price:,.0f}"
        return f"${self.current_price:.2f}"
    
    def format_change(self) -> str:
        sign = "+" if self.change >= 0 else ""
        return f"{sign}{self.change:.2f} ({sign}{self.change_percent:.2f}%)"


@dataclass
class PortfolioItem:
    """Portfolio holding"""
    symbol: str
    name: str
    shares: float
    avg_cost: float
    current_price: float = 0.0
    
    @property
    def market_value(self) -> float:
        return self.shares * self.current_price
    
    @property
    def profit_loss(self) -> float:
        return self.market_value - (self.shares * self.avg_cost)
    
    @property
    def profit_loss_percent(self) -> float:
        cost = self.shares * self.avg_cost
        return (self.profit_loss / cost * 100) if cost > 0 else 0
    
    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "name": self.name,
            "shares": self.shares,
            "avg_cost": self.avg_cost,
            "current_price": self.current_price,
            "market_value": self.market_value,
            "profit_loss": self.profit_loss,
            "profit_loss_percent": self.profit_loss_percent,
        }


@dataclass
class PriceAlert:
    """Alert configuration"""
    symbol: str
    condition: str  # "above", "below", "change_percent"
    value: float
    message: str = ""
    triggered: bool = False
    timestamp: Optional[datetime] = None
