# Stock Tracker - Yahoo Finance Edition

Real-time stock tracking dari Yahoo Finance.

## Features

- 📈 Track saham IDX (Indonesia) dan US stocks
- 💰 Real-time price dari Yahoo Finance (FREE)
- 📊 Portfolio valuation
- 📜 Historical data storage
- ⏰ Scheduled updates via GitHub Actions

## Quick Start

```bash
pip install -r requirements.txt
python main.py --symbol BBCA.JK
python main.py --symbols BBCA.JK BBRI.JK TLKM.JK
python main.py --watch  # Continuous monitoring
```

## Indonesian Stocks (IDX)

Format: SYMBOL.JK
- BBCA.JK - Bank BCA
- BBRI.JK - Bank BRI
- TLKM.JK - Telkom
- UNTR.JK - United Tractors

## US Stocks

- AAPL, GOOGL, MSFT, TSLA

## License

MIT
