import json,datetime as dt
out={}
try:
    import yfinance as yf
    df=yf.download("BTC-USD",start="2025-09-01",end=(dt.date.today()+dt.timedelta(days=2)).isoformat(),interval="1d",progress=False,auto_adjust=False)
    s=df["Close"]
    if hasattr(s,"columns"): s=s.iloc[:,0]
    out["btc"]={str(i.date()):float(v) for i,v in s.dropna().items()}
    for k in ("High","Low"):
        h=df[k]
        if hasattr(h,"columns"): h=h.iloc[:,0]
        out["btc_"+k.lower()]={str(i.date()):float(v) for i,v in h.dropna().items()}
    print("btc",len(out["btc"]),list(out["btc"].items())[-3:])
except Exception as e:
    print("yf hata",e)
if len(out.get("btc",{}))<100:
    import requests
    r=requests.get("https://stooq.com/q/d/l/?s=btcusd&i=d",timeout=30)
    import csv,io
    rows=list(csv.DictReader(io.StringIO(r.text)))
    out["btc"]={x["Date"]:float(x["Close"]) for x in rows if x["Date"]>="2025-09-01"}
    print("stooq",len(out["btc"]))
json.dump(out,open("btc_ham.json","w"))
