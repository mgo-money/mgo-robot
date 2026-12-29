import json,datetime as dt
out={"ons":{},"altin":{},"kur":{},"ohlc":{}}
bit=(dt.date.today()+dt.timedelta(days=2)).isoformat()
try:
    import yfinance as yf
    for ad,sym in (("ons","SI=F"),("altin","GC=F"),("kur","USDTRY=X")):
        df=yf.download(sym,start="2024-12-01",end=bit,interval="1d",progress=False,auto_adjust=False)
        for c in ("Close","Open","High","Low"):
            pass
        cl=df["Close"]
        if hasattr(cl,"columns"): cl=cl.iloc[:,0]
        out[ad]={str(i.date()):float(v) for i,v in cl.dropna().items()}
        print(ad,len(out[ad]),list(out[ad].items())[-2:])
        if ad=="ons":
            def col(n):
                x=df[n]
                return x.iloc[:,0] if hasattr(x,"columns") else x
            o,h,l,c=col("Open"),col("High"),col("Low"),col("Close")
            for i in c.dropna().index:
                out["ohlc"][str(i.date())]=[float(o[i]),float(h[i]),float(l[i]),float(c[i])]
except Exception as e:
    print("yf hata",e)
if len(out["ons"])<100 or len(out["kur"])<100 or len(out["altin"])<100:
    import requests,io,csv
    for ad,sym in (("ons","xagusd"),("altin","xauusd"),("kur","usdtry")):
        r=requests.get(f"https://stooq.com/q/d/l/?s={sym}&i=d",timeout=30)
        rows=list(csv.DictReader(io.StringIO(r.text)))
        out[ad]={x["Date"]:float(x["Close"]) for x in rows if x["Date"]>="2024-12-01"}
        print("stooq",ad,len(out[ad]))
json.dump(out,open("gumus_ham.json","w"))
