import os
os.makedirs("kuba", exist_ok=True)
import yfinance as yf, json, pandas as pd
out = {}
syms = {"altin":"GC=F","dxy":"DX-Y.NYB","brent":"BZ=F","wti":"CL=F","usdtry":"USDTRY=X","btc":"BTC-USD"}
for k,s in syms.items():
    try:
        d = yf.download(s, start="2026-02-10", interval="1d", progress=False, auto_adjust=False)
        d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
        out[k+"_gun"] = [[str(i.date()), float(r["Close"])] for i, r in d.iterrows()]
        out[k+"_ohlc"] = [[str(i.date()), float(r["Open"]), float(r["High"]), float(r["Low"]), float(r["Close"])] for i, r in d.iterrows()]
    except Exception as e:
        out[k+"_gun"] = str(e)
    try:
        h = yf.download(s, period="5d", interval="15m", progress=False, auto_adjust=False)
        h.columns = [c[0] if isinstance(c, tuple) else c for c in h.columns]
        out[k+"_15dk"] = [[str(i), float(r["Close"])] for i, r in h.iterrows()]
    except Exception as e:
        out[k+"_15dk"] = str(e)
json.dump(out, open("kuba/veri.json","w"), ensure_ascii=False)
for k in syms:
    g = out[k+"_gun"]; print(k, g[-3:] if isinstance(g, list) else g)
    h = out[k+"_15dk"]; print(k, "15dk", h[-2:] if isinstance(h, list) else h)
