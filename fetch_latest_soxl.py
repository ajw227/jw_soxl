#!/usr/bin/env python3
"""
Fetch latest SOXL 1d data up to today using yfinance, update data/SOXL_1d.csv,
and write soxl_latest.json for static GitHub Pages consumption.
"""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
import yfinance as yf


def _fill_trailing_nan_close(ticker: yf.Ticker, df_new: pd.DataFrame) -> pd.DataFrame:
    """Fill trailing NaN Close in yfinance history using fast_info.last_price."""
    if df_new.empty or "Close" not in df_new.columns:
        return df_new
    if pd.isna(df_new["Close"].iloc[-1]):
        try:
            last_px = getattr(ticker.fast_info, "last_price", None)
            if last_px and float(last_px) > 0:
                df_new.iloc[-1, df_new.columns.get_loc("Close")] = float(last_px)
        except Exception:
            pass
    return df_new


def main():
    base_dir = Path(__file__).resolve().parent
    csv_path = base_dir / "data" / "SOXL_1d.csv"
    json_path = base_dir / "soxl_latest.json"

    df_old = pd.read_csv(csv_path)
    df_old["datetime"] = df_old["datetime"].astype(str).str.slice(0, 10)
    df_old["Close"] = pd.to_numeric(df_old["Close"], errors="coerce")
    df_old = df_old.dropna(subset=["Close"])

    ticker = yf.Ticker("SOXL")
    df_new = ticker.history(period="1mo")
    if not df_new.empty:
        df_new.index.name = "datetime"
        df_new = df_new.reset_index()
        df_new["datetime"] = df_new["datetime"].apply(lambda d: str(d)[:10])
        cols = ["datetime", "Close", "High", "Low", "Open", "Volume"]
        df_new = df_new[[c for c in cols if c in df_new.columns]]
        df_new["Close"] = pd.to_numeric(df_new["Close"], errors="coerce")
        df_new = _fill_trailing_nan_close(ticker, df_new)
        df_new = df_new.dropna(subset=["Close"])
        combined = pd.concat([df_old, df_new], ignore_index=True)
    else:
        combined = df_old

    combined = combined.drop_duplicates(subset=["datetime"], keep="last")
    combined = combined.sort_values("datetime").reset_index(drop=True)
    combined.to_csv(csv_path, index=False)

    closes = combined["Close"].astype(float).tolist()
    dates = combined["datetime"].astype(str).tolist()
    n = len(closes)
    tail_start = max(0, n - 120)
    hist_dates = dates[tail_start:]
    hist_closes = [round(closes[i], 2) for i in range(tail_start, n)]
    hist_sma50 = [round(sum(closes[max(0, i - 49):i + 1]) / min(50, i + 1), 2) for i in range(tail_start, n)]
    hist_sma200 = [round(sum(closes[max(0, i - 199):i + 1]) / min(200, i + 1), 2) for i in range(tail_start, n)]

    tqqq_csv_path = base_dir / "data" / "TQQQ_1d.csv"
    tqqq_price = None
    tqqq_sma50 = None
    tqqq_sma200 = None
    try:
        t_ticker = yf.Ticker("TQQQ")
        if tqqq_csv_path.exists():
            df_t_old = pd.read_csv(tqqq_csv_path)
            df_t_old["datetime"] = df_t_old["datetime"].astype(str).str.slice(0, 10)
            df_t_old["Close"] = pd.to_numeric(df_t_old["Close"], errors="coerce")
            df_t_old = df_t_old.dropna(subset=["Close"])
            tqqq_hist = t_ticker.history(period="1mo")
        else:
            df_t_old = pd.DataFrame(columns=["datetime", "Close", "High", "Low", "Open", "Volume"])
            tqqq_hist = t_ticker.history(start="2010-02-01")

        if not tqqq_hist.empty:
            tqqq_hist.index.name = "datetime"
            df_t_new = tqqq_hist.reset_index()
            df_t_new["datetime"] = df_t_new["datetime"].apply(lambda d: str(d)[:10])
            cols = ["datetime", "Close", "High", "Low", "Open", "Volume"]
            df_t_new = df_t_new[[c for c in cols if c in df_t_new.columns]]
            df_t_new["Close"] = pd.to_numeric(df_t_new["Close"], errors="coerce")
            df_t_new = _fill_trailing_nan_close(t_ticker, df_t_new)
            df_t_new = df_t_new.dropna(subset=["Close"])
            t_combined = pd.concat([df_t_old, df_t_new], ignore_index=True) if not df_t_old.empty else df_t_new
        else:
            t_combined = df_t_old

        t_combined = t_combined.drop_duplicates(subset=["datetime"], keep="last").sort_values("datetime").reset_index(drop=True)
        t_combined.to_csv(tqqq_csv_path, index=False)
        t_closes = t_combined["Close"].astype(float).tolist()
        if t_closes:
            tqqq_price = round(t_closes[-1], 2)
            tqqq_sma50 = round(sum(t_closes[-50:]) / len(t_closes[-50:]), 4)
            tqqq_sma200 = round(sum(t_closes[-200:]) / len(t_closes[-200:]), 4)
    except Exception:
        pass

    usd_krw = None
    try:
        fx_ticker = yf.Ticker("KRW=X")
        fx_hist = fx_ticker.history(period="5d")
        if not fx_hist.empty and "Close" in fx_hist.columns:
            fx_valid = pd.to_numeric(fx_hist["Close"], errors="coerce").dropna()
            if not fx_valid.empty:
                usd_krw = round(float(fx_valid.iloc[-1]), 2)
        if usd_krw is None:
            last_fx = getattr(fx_ticker.fast_info, "last_price", None)
            if last_fx and float(last_fx) > 0:
                usd_krw = round(float(last_fx), 2)
    except Exception:
        pass

    latest = {
        "ok": True,
        "date": dates[-1],
        "price": round(closes[-1], 4),
        "tqqqPrice": tqqq_price,
        "tqqqSma50": tqqq_sma50,
        "tqqqSma200": tqqq_sma200,
        "usdKrw": usd_krw,
        "sma50": round(sum(closes[-50:]) / len(closes[-50:]), 4),
        "sma200": round(sum(closes[-200:]) / len(closes[-200:]), 4),
        "history": {
            "dates": hist_dates,
            "closes": hist_closes,
            "sma50": hist_sma50,
            "sma200": hist_sma200,
        },
    }
    json_path.write_text(json.dumps(latest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated CSV ({len(combined)} rows) & soxl_latest.json: {latest}")


if __name__ == "__main__":
    main()
