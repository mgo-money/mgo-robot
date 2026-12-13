import json,sys,datetime as dt
out={}
try:
    import yfinance as yf
    for ad,sym in (("ons","GC=F"),("kur","USDTRY=X")):
        df=yf.download(sym,start="2024-12-01",end="2026-12-14",interval="1d",progress=False,auto_adjust=False)
        s=df["Close"]
        if hasattr(s,"columns"): s=s.iloc[:,0]
        out[ad]={str(i.date()):float(v) for i,v in s.dropna().items()}
        print(ad,len(out[ad]),list(out[ad].items())[-2:])
except Exception as e:
    print("yf hata",e)
if len(out.get("ons",{}))<100 or len(out.get("kur",{}))<100:
    import requests,io,csv
    for ad,sym in (("ons","xauusd"),("kur","usdtry")):
        r=requests.get(f"https://stooq.com/q/d/l/?s={sym}&i=d",timeout=30)
        rows=list(csv.DictReader(io.StringIO(r.text)))
        out[ad]={x["Date"]:float(x["Close"]) for x in rows if x["Date"]>="2024-12-01"}
        print("stooq",ad,len(out[ad]))
json.dump(out,open("altin_ham.json","w"))
