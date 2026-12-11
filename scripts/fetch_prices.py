"""Fetch latest NSE prices from Yahoo Finance's public chart endpoint and write data/prices.json."""
import json, time, urllib.parse, urllib.request, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
watch = json.loads((ROOT / "data/watch.json").read_text())
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

try:
    import yfinance as yf
except ImportError:
    yf = None

def quote_yf(ticker):
    t = yf.Ticker(ticker)
    fi = t.fast_info
    price, prev = fi.last_price, fi.previous_close
    if not price:
        raise ValueError("no price")
    return {
        "price": round(float(price), 2),
        "prevClose": round(float(prev), 2) if prev else None,
        "chgPct": round((price / prev - 1) * 100, 2) if prev else None,
        "dayHigh": round(float(fi.day_high), 2) if fi.day_high else None,
        "dayLow": round(float(fi.day_low), 2) if fi.day_low else None,
        "time": datetime.datetime.now(IST).strftime("%d %b, %I:%M %p"),
        "ticker": ticker,
    }

def quote(ticker):
    if yf is not None:
        try:
            return quote_yf(ticker)
        except Exception:
            pass
    return quote_raw(ticker)

def quote_raw(ticker):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/" + urllib.parse.quote(ticker, safe="") + "?range=1d&interval=5m"
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        meta = json.load(r)["chart"]["result"][0]["meta"]
    price = meta.get("regularMarketPrice")
    prev = meta.get("chartPreviousClose") or meta.get("previousClose")
    if not price:
        raise ValueError("no price")
    return {
        "price": round(price, 2),
        "prevClose": round(prev, 2) if prev else None,
        "chgPct": round((price / prev - 1) * 100, 2) if prev else None,
        "dayHigh": meta.get("regularMarketDayHigh"),
        "dayLow": meta.get("regularMarketDayLow"),
        "time": datetime.datetime.fromtimestamp(meta.get("regularMarketTime", time.time()), IST).strftime("%d %b, %I:%M %p"),
        "ticker": ticker,
    }

out_path = ROOT / "data/prices.json"
old = json.loads(out_path.read_text()) if out_path.exists() else {"stocks": {}, "indices": {}}
out = {"updated": datetime.datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST"), "stocks": {}, "indices": {}, "errors": []}

for name, t in watch["indices"].items():
    try:
        out["indices"][name] = quote(t)
    except Exception as e:
        out["errors"].append(f"{name}: {e}")
        if name in old.get("indices", {}):
            out["indices"][name] = old["indices"][name]
    time.sleep(0.4)

for sym, tickers in watch["stocks"].items():
    for t in tickers:
        try:
            out["stocks"][sym] = quote(t)
            break
        except Exception as e:
            err = f"{sym} ({t}): {e}"
        time.sleep(0.4)
    else:
        out["errors"].append(err)
        if sym in old.get("stocks", {}):
            out["stocks"][sym] = old["stocks"][sym]
    time.sleep(0.4)

if not out["stocks"] or all(k in out["errors"][0] for k in [""]) and len(out["errors"]) >= len(watch["stocks"]) + len(watch["indices"]):
    out["updated"] = old.get("updated", out["updated"])  # nothing fetched: keep the old timestamp
out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(f"Updated {len(out['stocks'])} stocks, {len(out['indices'])} indices; {len(out['errors'])} errors")
for e in out["errors"]:
    print("  ", e)
