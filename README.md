# NSE Desk

A phone-friendly web app for tracking NSE holdings, with buy/hold/sell signals, market news and stock ideas.

- `index.html` – the app (installable to the home screen)
- `data/prices.json` – prices, refreshed every 10 minutes in market hours by the `Update prices` GitHub Action
- `data/market.json` – signals, news and ideas, refreshed each weekday evening by Claude
- `data/watch.json` – symbols the price job tracks

Holdings (quantities and buy prices) are stored only on your device, not in this repository.

For information only, not financial advice.
