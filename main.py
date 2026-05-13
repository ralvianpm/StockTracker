#!/usr/bin/env python3
"""
Stock Tracker - Multiple Data Sources
- Alpha Vantage (default, free)
- Yahoo Finance (backup)
"""

import sys
import os
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
import time

import yaml
from loguru import logger

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from scrapers.alpha_vantage import AlphaVantageScraper, get_quote


class StockTracker:
    """Main stock tracking class"""
    
    def __init__(self, config_path: str = "config/settings.yaml"):
        self.config = self._load_config(config_path)
        self.scraper = AlphaVantageScraper()
    
    def _load_config(self, config_path: str) -> dict:
        path = Path(config_path)
        if path.exists():
            with open(path, "r") as f:
                return yaml.safe_load(f)
        return {}
    
    def get_watchlist(self) -> List[Dict]:
        return self.config.get("tracking", {}).get("watchlist", [])
    
    def get_all_prices(self) -> List[Dict]:
        results = []
        for item in self.get_watchlist():
            symbol = item.get("symbol")
            name = item.get("name", symbol)
            
            quote = self.scraper.get_quote(symbol)
            if quote:
                quote["name"] = name
                results.append(quote)
            
            time.sleep(1.2)  # Rate limit
        
        return results
    
    def format_stocks(self, stocks: List[Dict]) -> str:
        lines = ["📊 *Stock Watchlist*", "═" * 40]
        
        for s in stocks:
            emoji = "🟢" if s["change"] >= 0 else "🔴"
            change_str = f"+{s['change']:.2f}" if s['change'] >= 0 else f"{s['change']:.2f}"
            pct_str = f"+{s['change_percent']:.2f}%" if s['change_percent'] >= 0 else f"{s['change_percent']:.2f}%"
            
            lines.append(
                f"{emoji} *{s['symbol']}* - {s['name']}\n"
                f"   Price: ${s['price']:.2f}\n"
                f"   Change: {change_str} ({pct_str})\n"
                f"   Range: ${s['low']:.2f} - ${s['high']:.2f}"
            )
        
        if stocks:
            avg = sum(s["change_percent"] for s in stocks) / len(stocks)
            lines.append("═" * 40)
            lines.append(f"Avg: {avg:+.2f}%")
        
        return "\n".join(lines)


def run_cli():
    import argparse
    
    parser = argparse.ArgumentParser(description="Stock Tracker")
    parser.add_argument("--symbol", "-s", help="Single stock (e.g., IBM)")
    parser.add_argument("--symbols", nargs="+", help="Multiple stocks")
    parser.add_argument("--source", default="alpha", choices=["alpha", "yahoo"])
    parser.add_argument("--watch", "-w", action="store_true", help="Watch mode")
    parser.add_argument("--interval", "-i", type=int, default=5, help="Interval minutes")
    parser.add_argument("--config", "-c", default="config/settings.yaml")
    
    args = parser.parse_args()
    
    # Setup logging
    logger.remove()
    logger.add(sys.stdout, level="INFO", format="{time:HH:mm:ss} | {level} | {message}")
    
    tracker = StockTracker(config_path=args.config)
    
    if args.symbol:
        print(f"\nFetching {args.symbol}...")
        quote = tracker.scraper.get_quote(args.symbol)
        if quote:
            print(f"\n📈 {quote['symbol']}")
            print(f"   Price: ${quote['price']:.2f}")
            print(f"   Change: {quote['change']:+.2f} ({quote['change_percent']:+.2f}%)")
            print(f"   Range: ${quote['low']:.2f} - ${quote['high']:.2f}")
        else:
            print("❌ No data received")
    
    elif args.symbols:
        print(f"Fetching {len(args.symbols)} stocks...")
        for sym in args.symbols:
            q = tracker.scraper.get_quote(sym)
            if q:
                print(f"\n📈 {q['symbol']}: ${q['price']:.2f} ({q['change_percent']:+.2f}%)")
            time.sleep(1.2)
    
    elif args.watch:
        print(f"Watching every {args.interval} minutes. Ctrl+C to stop.\n")
        while True:
            results = tracker.get_all_prices()
            if results:
                print(tracker.format_stocks(results))
            print("\n")
            time.sleep(args.interval * 60)
    
    else:
        # Default: show watchlist
        results = tracker.get_all_prices()
        if results:
            print(tracker.format_stocks(results))
        else:
            print("No data. Try: python main.py --symbol IBM")


if __name__ == "__main__":
    run_cli()
