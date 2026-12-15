import json, datetime as dt
import re, btc_grafik as AG
GOLD=[247,147,26]; GRN=[64,160,100]; RED=[226,72,61]; BLU=[96,140,230]; W_=[244,241,232]

def Y(m,x,y,bo=110,r=None,bas=0.2,g="fade"):
    d={"n":"yazi","metin":m,"x":x,"y":y,"boyut":bo,"bas":bas,"giris":g}
    if r: d["renk"]=r
    return d
def O(n,x,y,b=1.0,bas=0.2,g="pop",dg="bob",**k):
    d={"n":n,"x":x,"y":y,"b":b,"bas":bas,"giris":g}
    if dg: d["dongu"]=dg
    d.update(k); return d
def T(m,x,y,r,bas=0.2,b=1.2,g="pop"):
    return {"n":"etiket","metin":m,"x":x,"y":y,"b":b,"renk":r,"bas":bas,"giris":g}
def N(bas_d,bit,x,y,bo=150,son="",bas=0.2,say=1.6,r=None,ond=0):
    d={"n":"sayi","bas_deger":bas_d,"bit":bit,"son_ek":son,"x":x,"y":y,"boyut":bo,"sayma":say,"bas":bas,"giris":"fade","ondalik":ond}
    if r: d["renk"]=r
    return d
def A(x,y,x2,y2,bas=0.3,k=18,r=None):
    d={"n":"ok","x":x,"y":y,"x2":x2,"y2":y2,"bas":bas,"kalinlik":k}
    if r: d["renk"]=r
    return d

YUST,YALT=140,720
def _dim(e):
    n=e["n"]
    if n=="yazi": return len(e.get("metin","x"))*0.42*e["boyut"]/2, 0.55*e["boyut"]
    if n=="sayi": return 8*0.42*e["boyut"]/2, 0.55*e["boyut"]
    if n=="etiket":
        b=e.get("b",1); return (len(e.get("metin","x"))*17+70)*b/2, 64*b
    be=max(e.get("b",1),e.get("b2",e.get("b",1)))
    if n=="kisi": return 100*be, 205*be
    return 190*be, 190*be
def duzelt(c):
    og=c["ogeler"]
    for e in og:
        if e["n"] not in ("ok","cizgi"):
            e["y"]=min(max(e["y"],YUST),YALT); e["x"]=min(max(e["x"],300),1620)
    nes=[e for e in og if e["n"] not in ("ok","cizgi","yazi","sayi","etiket")]
    yaz=[e for e in og if e["n"] in ("yazi","sayi","etiket")]
    for _ in range(4):
        for o in nes:
            orh,orv=_dim(o)
            for t in yaz:
                trh,trv=_dim(t)
                if abs(t["x"]-o["x"])>orh+trh: continue
                if t["y"]>=o["y"]:
                    gerek=o["y"]+orv+trv+14
                    if t["y"]<gerek:
                        t["y"]=min(gerek,YALT)
                        if t["y"]<gerek:
                            kal=t["y"]-trv-14-o["y"]
                            f=max(0.5,kal/orv)
                            o["b"]=o.get("b",1)*f
                            if "b2" in o: o["b2"]=o["b2"]*f
                else:
                    gerek=o["y"]-orv-trv-14
                    if t["y"]>gerek:
                        yeni=o["y"]+(t["y"]-gerek)
                        if yeni+orv<=YALT+60: o["y"]=yeni
                        else:
                            kal=(YALT+60)-(t["y"]+trv+14)
                            f=max(0.5,kal/(2*orv))
                            o["b"]=o.get("b",1)*f
                            if "b2" in o: o["b2"]=o["b2"]*f
                            orh,orv=_dim(o)
                            o["y"]=t["y"]+trv+14+orv
    return c
def C(*ogeler,kam=None):
    d={"ogeler":list(ogeler)}
    if kam: d["kamera"]=kam
    return duzelt(d)
def S(an,cizim=None,hv=None,**k):
    d={}
    if an: d["an"]=an
    if hv: d["hv"]=hv
    if cizim: d["cizim"]=cizim
    d.update(k); return d
# arka plan: g = senin gorselin (ozel/altin_<g>.jpg); hv = hareketli stok klip (bulunamazsa g gorseli yedek olur)
def IMG(an,cizim,g,kr=0.45,h="zi"):      # yalniz gorsel
    return S(an,cizim,None,g=g,karart=kr,h=h)
def VID(an,cizim,hv,g="sikke_kulce",kr=0.5):  # hareketli stok klip (+ yedek gorsel)
    return S(an,cizim,hv,g=g,karart=kr)
_GOLDV0=["gold bars","gold bullion","gold bar","gold","bullion","gold ingot","gold coins","gold coin"]; COINV=["gold coins","gold coin","coins stack","coins","money coins","gold"]
BORSA=["stock market chart","trading screen","candlestick chart","stock exchange","stock chart","trader monitors","stock market"]
BANKA=["bank interior","bank building","bank","atm machine","money"]
DOVIZ=["dollar bills","us dollar","dollar","banknotes","money","currency"]
MARKET=["supermarket shopping","price tags","shopping cart","grocery store","supermarket"]
EV=["house keys","real estate"]


BTCV=["bitcoin","bitcoin coin","cryptocurrency","crypto trading","bitcoin mining","blockchain","crypto","digital currency"]
GOLDV=["gold bars","gold bullion","gold bar","gold coins","gold"]
BG="kapak_bg"
# ---- grafik
_s=AG.veri(); _n=len(_s)
def fr(d):
    i=min(range(_n),key=lambda q:abs((_s[q][0]-d).days)); return i/(_n-1)
F_ZIRVE=fr(dt.date(2025,10,6)); F_TAS=fr(dt.date(2025,10,12)); F_25=fr(dt.date(2025,12,31)); F_DIP=fr(dt.date(2026,12,5))
GG=("zirve","tasfiye","dip")
def GR(an,ciz,goster=(),yeni=(),cizim=None):
    sp={"arka":BG,"ciz":list(ciz),"goster":list(goster),"yeni":[list(x) for x in yeni]}
    return S(an,cizim,fgraf=sp)
def Z(olaylar,y=520,gen=1500):
    return {"n":"zaman","x":960,"y":y,"gen":gen,"olaylar":olaylar}

# ---- metni oku, cumle gruplarina bol
def _bol(govde):
    govde=re.sub(r"\s*\n\s*"," ",govde.strip())
    sent=re.split(r"(?<=[.?!:])\s+",govde)
    m=[];buf=""
    for x in sent:
        buf=(buf+" "+x).strip()
        if len(buf.split())>=6 and not buf.endswith(":"):
            m.append(buf);buf=""
    if buf:
        if m: m[-1]+=" "+buf
        else: m.append(buf)
    return m
_md=open("/home/claude/mgo-robot/uzun_bitcoin_metin.md",encoding="utf-8").read()
_md=_md.replace("20-30 bin dolar","20 ile 30 bin dolar").replace("5.744 liradan 6.181 liraya","5 bin 744 liradan 6 bin 181 liraya")
_p=re.split(r"\n\[(\d [^\]]+)\]\n",_md)
SEC_METIN={_p[i][2:].strip():_bol(_p[i+1]) for i in range(1,len(_p),2)}

def _an(c):
    k=[w for w in re.sub(r"[\"“”]","",c).split()]
    return " ".join(k[:4])

sahneler=[]
def BOL(anahtar,etiket,sahnel,bolum):
    """sahnel: cumle gruplariyla ayni sayida sahne (ya da (sahne,[ek (ifade,sahne)...]) )"""
    m=SEC_METIN[anahtar]
    assert len(m)==len(sahnel),(anahtar,len(m),len(sahnel))
    plan=[]
    for i,(c,sc) in enumerate(zip(m,sahnel)):
        ekler=[]
        if isinstance(sc,tuple): sc,ekler=sc
        if i==0: sc.pop("an",None)
        else: sc["an"]=_an(c)
        plan.append(sc)
        for ifade,es in ekler:
            es["an"]=ifade; plan.append(es)
    sahneler.append({"etiket":etiket,"satirlar":m,"plan":plan,"bolum":bolum})

# 1 GIRIS
BOL("GİRİŞ - kanca","01 · GİRİŞ",[
 VID(None,C({**Y("BİTCOİN ALINIR MI?",960,400,130,GOLD,0.1,"pop"),"son":2.2},O("btc",960,640,1.2,0.4,dg="pulse",son=2.2),O("takvim",470,420,1.4,2.4),T("1 YIL ÖNCE",470,630,BLU,2.6,1.3),N(0,86,1180,420,180," BİN $",2.8,1.2,W_),O("btc",1620,440,0.9,3.2)),BTCV,"kapak_bg",0.5),
 VID("",C(O("btc",520,430,1.4,0.1),A(720,430,1000,430,0.6,18,GRN),N(0,126,1330,420,180," BİN $",0.9,1.6,GRN),Y("EKİM REKORU",1330,640,60,W_,1.3)),BTCV,"zirve"),
 VID("",C(O("btc",560,430,1.3,0.1),O("grafik_asagi",1000,430,1.4,0.7,dg=None),N(0,45,1450,420,180," BİN $",0.9,1.4,RED),Y("BUGÜN",1450,600,60,W_,1.2)),BORSA,"dusus"),
 VID("",C(N(0,65,620,420,210,"%",0.1,1.4,RED),Y("ZİRVEDEN AŞAĞIDA",620,620,55,W_,0.9),O("takvim",1330,420,1.2,1.2),Y("GEÇEN YILIN YARISI",1330,640,52,GOLD,1.6)),BTCV,"dusus"),
 VID("",C(O("kisi",560,440,1.5,0.1,duygu="dusunceli"),O("soru",1260,400,1.5,0.7,dg="pulse"),Y("DİP GÖRÜLDÜ MÜ?",960,690,90,GOLD,1.0)),BTCV,BG),
 VID("",C(O("takvim",470,420,1.4,0.1),T("2027",470,630,BLU,0.3,1.4),O("soru",960,420,1.4,1.0,dg="pulse"),O("terazi",1450,430,1.4,2.2),Y("ALMANIN TAM ZAMANI MI?",960,700,70,GOLD,3.0)),BTCV,BG),
 VID("",C(O("kisi",560,440,1.5,0.1,duygu="normal"),O("laptop",1160,440,1.5,0.8),Y("AKTİF İŞLEM YAPAN TRADER",1000,690,60,GOLD,1.4),O("belge",1560,430,1.0,2.4)),BORSA,BG),
 VID("",C(O("terazi",960,400,1.9,0.1),Y("AL YA DA SAT DEMEYECEĞİM",960,690,80,GOLD,0.7)),BTCV,BG),
 VID("",C(O("beyin",560,430,1.5,0.1),O("belge",1100,430,1.4,0.8),Y("SADE DİLLE GERÇEKLER",960,690,80,GOLD,1.2)),BTCV,BG),
 VID("",C(O("unlem",960,390,1.7,0.1),Y("TÜRK YATIRIMCI İÇİN TABLOYU DEĞİŞTİREN RAKAM",960,690,60,GOLD,0.7),O("bayrak",1500,430,1.0,1.5,ulke="tr")),BTCV,BG),
],"Giriş")

# 2 NE OLDU
BOL("NE OLDU?","02 · NE OLDU",[
 GR(None,(0,F_ZIRVE)),
 GR("",(F_ZIRVE,F_ZIRVE),(),[("zirve",0.4)],C(N(0,126,1250,330,150," BİN $",0.8,1.8,GOLD),Y("6 EKİM 2025 REKORU",1250,450,50,W_,1.2))),
 GR("",(F_ZIRVE,F_TAS),("zirve",),[("tasfiye",0.8)],C(Y("10 EKİM",1450,340,120,RED,0.5,"pop"),Y("EN BÜYÜK TASFİYE",1450,450,50,W_,1.3))),
 VID("",C(O("kisi",520,440,1.5,0.1,duygu="korkmus"),O("para",1000,430,1.2,0.7),O("carpi",1000,430,1.0,1.5),Y("KALDIRAÇLI POZİSYONLAR KAPANDI",960,690,55,RED,1.6),N(0,10,1500,420,150," MİLYAR $+",1.0,1.5,RED)),BORSA,"dusus"),
 VID("",C(O("kisi",420,440,1.2,0.1,duygu="normal"),A(560,430,860,430,0.7,16,GOLD),O("para",1060,430,1.5,1.0),Y("x10",1060,300,100,RED,1.6,"pop"),Y("ÖDÜNÇ GÜÇLE BÜYÜK BAHİS",960,690,55,GOLD,1.4)),BORSA,"dusus"),
 VID("",C(O("grafik_asagi",520,430,1.5,0.1,dg=None),A(740,430,1040,430,0.8,16,RED),O("carpi",1180,430,1.2,1.4),Y("POZİSYON OTOMATİK KAPANIR",960,690,60,RED,1.2),Y("HERKES AŞAĞI ÇEKİLİR",960,760,40,W_,2.2)),BORSA,"dusus"),
 (VID("",C(O("banka",560,430,1.6,0.1),A(760,430,1070,430,0.7,18,RED),O("btc",1260,430,1.2,1.0),T("ETF'LERDEN ÇIKIŞ",960,680,RED,1.4,1.4)),BTCV,"etf"),[]),
 VID("",C(O("sutun",560,430,1.6,0.1,veri=[0.4,0.5,0.62,0.85,0.5,0.25]),Y("KASIM: MİLYARLARCA $ ÇIKTI",1250,380,52,RED,0.9),O("belge",1250,560,1.0,1.8),Y("ETF = BORSADA BİTCOİN",1250,690,48,GOLD,2.6)),BORSA,"etf"),
 VID("",C(O("kisi",520,440,1.5,0.1,duygu="korkmus"),A(720,430,1040,430,0.7,18,RED),O("btc",1220,430,1.2,1.0),O("grafik_asagi",1560,440,0.9,1.6,dg=None),Y("SATIŞ BASKISI",960,690,80,RED,1.2)),BTCV,"dusus"),
 GR("",(F_TAS,F_25),("zirve","tasfiye"),(),C(Y("2025: EKSİ KAPANIŞ",1100,300,70,RED,0.8))),
 GR("",(F_25,1.0),("zirve","tasfiye"),[("dip",1.4)],C(N(0,41,1100,330,150," BİN $",0.6,1.4,RED),Y("ARALIK DİBİ",1100,450,50,W_,1.4))),
 VID("",C(O("takvim",520,430,1.4,0.1),Y("2025 ↓",520,640,70,RED,0.4),O("takvim",1180,430,1.4,1.0),Y("2026 ↓",1180,640,70,RED,1.4),Y("İLK KEZ",960,330,90,GOLD,2.0,"pop")),BORSA,"dusus"),
 VID("",C(O("kisi",560,440,1.5,0.1,duygu="dusunceli"),O("soru",1160,420,1.5,0.7,dg="pulse"),Y("ŞAŞIRTICI MI? HAYIR.",960,690,85,GOLD,1.2)),BTCV,BG),
 VID("",C(O("grafik",520,430,1.5,0.1,dg=None),O("saat",1000,430,1.3,0.9),Y("RİTMİ OLAN BİR PİYASA",960,690,75,GOLD,1.3),O("tik",1500,430,0.9,2.0)),BTCV,BG),
],"Ne oldu")

# 3 DONGU
BOL("DÖRT YILLIK DÖNGÜ","03 · DÖNGÜ",[
 (VID("",C(O("takvim",470,430,1.5,0.1),Y("4 YILLIK DÖNGÜ",1250,340,90,GOLD,0.4,"pop"),O("btc",1400,560,0.9,0.9)),BTCV,"halving"),[("Yaklaşık dört yılda bir",VID("",C(O("btc",560,430,1.4,0.1),Y("HALVING",1250,360,110,GOLD,0.3,"pop"),O("saat",1250,540,0.9,0.9)),BTCV,"halving"))]),
 VID("",C(O("btc",420,430,1.4,0.1),Y("÷2",960,430,220,RED,0.7,"pop"),O("btc",1500,430,0.9,1.0),Y("YENİ ÜRETİM YARIYA İNER",960,700,60,W_,1.3)),BTCV,"halving"),
 (VID("",C(O("terazi",560,430,1.6,0.1),Y("ARZ AZALIR",1260,430,90,GRN,0.7,"pop")),BTCV,"halving"),[("Zirveler halving'den",VID("",C(Z([{"t":"ARALIK 2017","m":"ZİRVE","bas":0.4},{"t":"KASIM 2021","m":"ZİRVE","bas":1.2},{"t":"EKİM 2025","m":"ZİRVE","bas":2.0}],560),Y("HALVING'DEN ~18 AY SONRA",960,330,70,GOLD,0.2)),BTCV,"zirve"))]),
 VID("",C(O("takvim",520,430,1.4,0.1),N(0,14,1000,420,170," AY",0.7,1.2,RED),Y("SONRA AYI PİYASASI",1300,640,55,RED,1.1),O("grafik_asagi",1620,440,0.9,1.5,dg=None)),BORSA,"dusus"),
 VID("",C(O("takvim",520,430,1.4,0.1),Y("2026 SONU",520,640,52,BLU,0.4),A(720,430,1020,430,0.8,16,GOLD),Y("2027 BAŞI",1330,430,80,GOLD,1.1,"pop"),Y("DİP BÖLGESİ",1330,560,52,GRN,1.7)),BTCV,BG),
 VID("",C(O("takvim",560,430,1.5,0.1),T("NİSAN 2028",1000,430,BLU,0.6,1.8),O("btc",1500,430,1.0,1.2)),BTCV,"halving"),
 VID("",C(O("bitki",560,430,1.5,0.1),Y("2027",1060,330,150,GOLD,0.5,"pop"),Y("TOPARLANMA VE BİRİKİM YILI",1060,500,50,GRN,1.3)),BTCV,BG),
 VID("",C(O("uyari",960,390,1.8,0.1),Y("ÖNEMLİ BİR UYARI",960,690,90,RED,0.6)),BTCV,BG),
 VID("",C(Y("4 KEZ TUTTU",620,380,95,GRN,0.2,"pop"),O("tik",620,560,1.0,0.8),Y("5.'DE?",1350,380,130,RED,1.6,"pop"),O("soru",1350,560,1.2,2.0,dg="pulse")),BTCV,BG),
 VID("",C(O("takvim",520,430,1.4,0.1),Y("2025",520,640,60,W_,0.4),O("btc",1000,430,1.2,0.9),O("grafik_asagi",1450,430,1.4,1.5,dg=None),Y("İLK KEZ EKSİ BİTTİ",960,700,60,RED,2.0)),BORSA,"dusus"),
 VID("",C(O("saat",560,430,1.5,0.1),O("uyari",1160,430,1.4,0.8),Y("DÖNGÜ ESKİSİ GİBİ ÇALIŞMIYOR OLABİLİR",960,700,52,GOLD,1.3)),BTCV,BG),
],"Döngü")

# 4 UZMANLAR
BOL("UZMANLAR NE DİYOR","04 · UZMANLAR",[
 VID("",C(O("banka",420,430,1.3,0.1),O("banka",960,430,1.3,0.5),O("banka",1500,430,1.3,0.9),Y("2027 İÇİN TAHMİNLER",960,690,80,GOLD,1.4)),BTCV,"kasa"),
 VID("",C(O("buyutec",560,430,1.6,0.1),Y("BİRBİRİNDEN FARKLI",1260,380,80,RED,0.7),Y("BAŞLI BAŞINA BİR DERS",1260,520,48,W_,1.6)),BTCV,BG),
 VID("",C(T("BİTFİNEX",560,320,BLU,0.1,1.6),Y("2027 SONU",560,470,50,W_,0.5),N(0,60,1200,330,140," - ",0.5,1.2,GRN),N(0,85,1500,330,140," BİN $",0.9,1.4,GRN),O("grafik_yukari",1240,600,1.1,1.4,dg=None)),BTCV,BG),
 (VID("",C(O("uyari",620,420,1.5,0.1),Y("DİP RİSKİ DE VAR",1260,330,70,RED,0.5),O("etiket",1260,500,0.7,0.8,metin="39 BİN $")),BTCV,"dusus"),[("39 bin dolara kadar",VID("",C(T("39 BİN $",620,330,RED,0.1,1.7),O("grafik_asagi",620,540,1.3,0.5,dg=None),T("YENİ REKOR: 2028",1330,420,GOLD,1.0,1.6),O("takvim",1330,600,1.0,1.6)),BTCV,"dusus"))]),
 VID("",C(T("STANDARD CHARTERED",960,310,BLU,0.1,1.5),N(0,200,620,480,160," BİN $",0.5,1.2,W_),A(820,480,1120,480,1.4,18,RED),N(0,100,1400,480,160," BİN $",1.8,1.2,GOLD),Y("2027 SONU HEDEFİ: YARIYA İNDİ",960,700,52,RED,3.0)),BTCV,BG),
 VID("",C(O("grafik_yukari",560,430,1.4,0.1,dg=None),O("etiket",1160,430,0.9,0.8,metin="ESKİSİ KADAR DEĞİL"),Y("İYİMSER AMA...",960,690,65,GOLD,1.3)),BTCV,BG),
 VID("",C(O("kisi",520,440,1.5,0.1,duygu="korkmus"),O("konusma",1260,340,1.5,0.7,metin="ÇOK DAHA KÖTÜMSER!")),BORSA,"dusus"),
 VID("",C(T("BİR BORSA KURUCUSU",960,310,BLU,0.1,1.5),O("takvim",520,470,1.2,0.5),Y("2027 3. ÇEYREK",520,640,45,W_,0.8),N(0,20,1150,470,150," ile 30",1.2,1.0,RED),Y("BİN $ BÖLGESİ",1250,640,55,RED,1.8)),BORSA,"dusus"),
 VID("",C(N(0,20,620,430,200," BİN",0.1,1.0,RED),Y("↔",960,430,160,W_,0.9),N(0,100,1330,430,200," BİN",0.8,1.4,GRN)),BTCV,BG),
 VID("",C(Y("5 KAT FARK",960,330,150,GOLD,0.2,"pop"),O("soru",960,560,1.4,1.0,dg="pulse"),Y("KİMSE BİLMİYOR",960,760,80,RED,1.7)),BTCV,BG),
 VID("",C(O("terazi",960,400,1.8,0.1),Y("HER TAHMİN BİR SENARYO",960,690,85,GOLD,0.7)),BTCV,BG),
 VID("",C(O("kisi",520,440,1.5,0.1,duygu="korkmus"),A(720,430,1040,430,0.8,18,RED),O("para",1230,430,1.4,1.0),Y("TEK TAHMİNE BAĞLANMAK",960,690,65,RED,1.3),Y("EN ÇOK YAPILAN HATA",960,760,50,W_,2.0)),BORSA,"dusus"),
],"Uzmanlar")

# 5 GRAFIK
GA=GG
BOL("GRAFİK NE SÖYLÜYOR","05 · GRAFİK",[
 GR(None,(0,1),GG,[("bugun",2.4)]),
 GR("",(1,1),GG+("bugun",),[("destek",0.6)],C(Y("ARALIK DİBİ ≈ 41 BİN $",1100,330,56,GRN,0.7))),
 (GR("",(1,1),GG+("bugun","destek"),(),C(Y("İLK DESTEK",1100,330,60,GRN,0.4))),[("Bu çizginin altında kalınırsa",GR("",(1,1),GG+("bugun","destek"),[("derin",0.5)],C(Y("SONRAKİ DURAK: 38-39 BİN $",1050,330,52,BLU,0.5))))]),
 (GR("",(1,1),GG+("bugun","destek","derin"),(),C(Y("BİTFİNEX DİP TAHMİNİ BURADA",1050,330,50,BLU,0.4))),[("Yukarıda ise ilk büyük",GR("",(1,1),GG+("bugun","destek","derin"),[("direnc",0.5)],C(Y("İLK BÜYÜK ENGEL ≈ 51 BİN $",1050,330,52,RED,0.5))))]),
 VID("",C(O("kisi",420,440,1.3,0.1,duygu="normal"),O("para",960,430,1.4,0.8),Y("YATIRIMCILARIN ORTALAMA MALİYETİ",960,690,52,GOLD,1.3),O("hedef",1500,430,1.2,1.8)),BTCV,"coin"),
 VID("",C(O("kisi",420,440,1.3,0.1,duygu="korkmus"),A(560,430,880,430,0.7,16,RED),O("para",1060,430,1.3,1.0),Y("ZARARDAKİLER ÇIKIŞ FIRSATI GÖRÜR",960,690,52,RED,1.4)),BORSA,"dusus"),
 (GR("",(1,1),GG+("bugun","destek","derin","direnc"),(),C(Y("O YÜZDEN DİRENÇ",1100,330,60,RED,0.4))),[("Daha yukarıda yaklaşık 60",GR("",(1,1),GG+("bugun","destek","derin","direnc"),[("kirilim",0.5)],C(Y("DAHA YUKARIDA ≈ 60 BİN $",1050,330,52,GRN,0.5))))]),
 GR("",(1,1),GG+("bugun","destek","derin","direnc","kirilim"),(),C(Y("BU YIL TUTUNDUĞU YER",1050,320,52,GOLD,0.4),Y("KASIM'DA AŞAĞI KIRILDI",1050,410,52,RED,1.6))),
 GR("",(1,1),GG+("bugun","destek","derin","direnc","kirilim"),(),C(Y("ŞİMDİ TERSİNE: DİRENÇ",1050,320,52,RED,0.4),Y("60 BİN KALICI GERİ ALINIRSA = KIRILIM",1050,410,44,GRN,1.8),Y("TOPARLANMA GÜÇLENİR",1050,490,52,GRN,3.2))),
 GR("",(1,1),GG+("bugun","destek","derin","direnc","kirilim"),(),C(Y("41 BİN ALTI: RİSK",1050,320,52,RED,0.4),Y("51 BİN: İLK ENGEL",1050,400,52,GOLD,1.8),Y("60 BİN ÜSTÜ: UMUT",1050,480,52,GRN,3.2))),
],"Grafik")

# 6 SENARYO
SY=GG+("bugun","destek","derin","direnc","kirilim")
BOL("ÜÇ SENARYO","06 · SENARYO",[
 VID("",C(O("kisi",560,440,1.5,0.1,duygu="dusunceli"),O("buyutec",1160,430,1.5,0.7),Y("TAHMİN DEĞİL SENARYO",960,690,75,GOLD,1.1)),BTCV,BG),
 (VID("",C(Y("3",960,380,300,GOLD,0.2,"pop"),Y("SENARYO",960,640,100,W_,0.9)),BTCV,BG),[("Birincisi temel senaryo",GR("",(1,1),SY,[("s_yatay",0.4)],C(Y("1 · TEMEL: YATAY",1000,320,60,BLU,0.5))))]),
 GR("",(1,1),SY+("s_yatay",),(),C(Y("DİP İLE DİRENÇ ARASI",1000,320,60,BLU,0.5),Y("AYLARCA SIKIŞIR",1000,410,52,W_,1.4))),
 VID("",C(O("saat",520,430,1.5,0.1),Y("SIKICI DÖNEM",1180,360,80,W_,0.6),Y("NE BÜYÜK YÜKSELİŞ NE ÇÖKÜŞ",1180,500,45,GOLD,1.6)),BTCV,BG),
 GR("",(1,1),SY+("s_yatay",),(),C(Y("YAVAŞ YAVAŞ TOPARLANIR",1000,320,60,BLU,0.4),Y("BİTFİNEX: DAHA ÇOK BU TARAF",1000,410,46,W_,1.6))),
 (GR("",(1,1),SY+("s_yatay",),[("s_iyi",0.6)],C(Y("2 · İYİMSER",1000,320,60,GRN,0.5))),[("ETF'lere para girişi",VID("",C(O("banka",420,430,1.3,0.1),A(560,430,820,430,0.6,16,GRN),O("btc",960,430,1.1,0.9),O("grafik_yukari",1440,430,1.1,1.6,dg=None),Y("ETF GİRİŞİ · FAİZ GEVŞER · HALVING YAKLAŞIR",960,690,46,GRN,1.2)),BTCV,"etf"))]),
 GR("",(1,1),SY+("s_yatay","s_iyi"),(),C(Y("2027 2. YARI: GÜÇLÜ TOPARLANMA",1000,320,52,GRN,0.4))),
 GR("",(1,1),SY+("s_yatay","s_iyi"),[("s_kotu",0.6)],C(Y("3 · KÖTÜMSER",1000,320,60,RED,0.5),Y("DİP HENÜZ GÖRÜLMEDİ",1000,410,52,W_,1.4))),
 VID("",C(O("kasa",560,430,1.5,0.1),O("carpi",560,430,1.0,0.9),O("banka",1250,430,1.4,1.0),Y("KALDIRAÇ YÜKSEK · ETF ÇIKIŞI SÜRÜYOR",960,690,48,RED,1.4)),BORSA,"dusus"),
 GR("",(1,1),SY+("s_yatay","s_iyi","s_kotu"),(),C(Y("40 BİN ALTI KIRILIRSA",1000,320,52,RED,0.4),Y("YENİ DÜŞÜŞ",1000,410,70,RED,1.6))),
 VID("",C(O("kisi",560,440,1.5,0.1,duygu="dusunceli"),O("soru",1160,420,1.5,0.7,dg="pulse"),Y("HANGİSİ? KİMSE BİLMİYOR",960,690,75,GOLD,1.1),O("kalkan",1560,430,0.9,2.6)),BTCV,BG),
],"Senaryo")

# 7 TL
BOL("TÜRK YATIRIMCI İÇİN - TL BÖLÜMÜ","07 · TL",[
 VID("",C(O("unlem",960,390,1.7,0.1),Y("SÖZ VERDİĞİM RAKAM",960,690,85,GOLD,0.7),O("bayrak",1500,430,1.0,1.4,ulke="tr")),BTCV,BG),
 VID("",C(O("takvim",470,430,1.3,0.1),Y("86 BİN $",470,640,60,W_,0.4),A(640,430,940,430,0.8,16,RED),Y("45 BİN $",1330,430,100,RED,1.2,"pop"),O("btc",1700,430,0.7,1.6)),BTCV,BG),
 VID("",C(N(0,48,960,420,260,"%",0.2,1.6,RED),Y("DOLAR BAZINDA KAYIP",960,700,75,W_,1.0)),BORSA,"dusus"),
 VID("",C(O("bayrak",470,420,1.3,0.1,ulke="tr"),Y("43 TL",900,370,100,W_,0.8),A(1060,420,1260,420,1.3,16,GRN),Y("51 TL",1480,370,100,GOLD,1.7),N(0,19,1200,630,150,"%",2.2,1.2,GRN),Y("DOLAR 1 YILDA",1200,730,45,W_,2.4)),DOVIZ,"kasa"),
 VID("",C(Y("TL İLE KAYIP",600,330,70,W_,0.2),N(0,38,960,500,300,"%",0.5,1.6,RED),Y("BİTCOİN / TL",1360,330,60,GOLD,1.0)),BTCV,"dusus"),
 VID("",C(O("terazi",560,430,1.6,0.1),Y("DOLAR KAYBI HAFİFLETTİ",1260,370,65,GRN,0.7),Y("AMA YİNE DE ÇOK BÜYÜK",1260,520,50,RED,1.7)),BORSA,"dusus"),
 VID("",C(O("kisi",520,440,1.5,0.1,duygu="dusunceli"),O("altin",1160,430,1.4,0.8),Y("PEKİ ALTIN NE YAPTI?",960,700,80,GOLD,1.0)),GOLDV,"kasa"),
 VID("",C(T("GRAM ALTIN",700,320,GOLD,0.1,1.5),N(0,5744,560,480,120," TL",0.4,1.2,W_),A(820,480,1060,480,1.2,16,GRN),N(0,6181,1400,480,120," TL",1.6,1.2,GOLD),Y("1 YILDA ~%8",960,700,70,GRN,2.8)),GOLDV,"kasa"),
 VID("",C(O("altin",520,430,1.4,0.1),Y("ÇOK YÜKSEK DEĞİL",1200,370,65,W_,0.6),Y("AMA EKSİ DE DEĞİL",1200,520,65,GRN,1.6)),GOLDV,"kasa"),
 (VID("",C(O("banknot",520,430,1.4,0.1),N(0,19,1000,420,190,"%",0.5,1.2,GRN),Y("DOLAR",1000,620,50,W_,0.9)),DOVIZ,"kasa"),[("Ama bu da enflasyonun",VID("",C(O("sepet",520,430,1.5,0.1),Y("ENFLASYONUN ALTINDA",1250,380,60,RED,0.6),Y("DOLARI TUTAN GERÇEK KAZANÇ SAĞLAMADI",1250,520,40,W_,1.5)),DOVIZ,"kasa"))]),
 VID("",C(O("sutun",960,420,2.3,0.1,veri=[0.19,0.08,-0.38 if False else 0.38]),T("DOLAR +%19",470,730,GRN,0.8,1.2),T("ALTIN +%8",960,730,GOLD,1.2,1.2),T("BİTCOİN -%38",1450,730,RED,1.6,1.2)),BTCV,BG),
 VID("",C(O("terazi",960,400,1.8,0.1),Y("EN YÜKSEK GETİRİ İHTİMALİ",960,640,60,GRN,0.8),Y("EN BÜYÜK DÜŞÜŞ",960,730,60,RED,1.6)),BTCV,BG),
 VID("",C(O("kalkan",560,430,1.5,0.1),Y("ALTIN VE DOLAR: SAKİN",1260,430,65,BLU,0.7)),GOLDV,"kasa"),
 VID("",C(O("btc",560,430,1.4,0.1,dg="sarsinti"),Y("BİTCOİN: UÇTAN UCA SAVRULUYOR",1260,430,55,RED,0.8)),BTCV,BG),
 VID("",C(O("altin",470,430,1.2,0.1),O("banknot",960,430,1.2,0.6),O("telefon",1450,430,1.3,1.1),Y("ALTIN VE DOLAR VİDEOLARI KANALDA",960,700,52,GOLD,1.6)),GOLDV,"kasa"),
],"TL")

# 8 ALMANIN TAM ZAMANI
BOL("ALMANIN TAM ZAMANI MI?","08 · TAM ZAMAN",[
 VID("",C(O("terazi",960,380,1.8,0.1),Y("ALMANIN TAM ZAMANI MI?",960,690,85,GOLD,0.7)),BTCV,BG),
 VID("",C(Y("\"TAM ZAMAN\"",960,380,140,GOLD,0.2,"pop"),O("carpi",960,560,1.2,0.9),Y("DİYE BİR ŞEY YOK",960,720,80,RED,1.4)),BTCV,BG),
 VID("",C(O("buyutec",560,430,1.6,0.1),O("carpi",560,430,1.0,0.9),Y("DİBİ BİLEN YOK",1260,380,80,RED,0.6),Y("FON YÖNETİCİLERİ BİLE",1260,520,50,W_,1.6)),BORSA,"dusus"),
 VID("",C(O("belge",560,430,1.5,0.1),Y("TAVSİYE DEĞİL",1260,360,75,GOLD,0.6),Y("3 SORU",1260,500,100,W_,1.4,"pop")),BTCV,BG),
 VID("",C(O("kisi",560,440,1.5,0.1,duygu="normal"),O("tik",1160,430,1.2,0.9),Y("SENİN İÇİN UYGUN MU?",1060,700,70,GOLD,1.3)),BTCV,BG),
 VID("",C(Y("1",420,430,260,GRN,0.1,"pop"),Y("KAYBEDEBİLECEĞİM PARA MI?",1160,350,55,W_,0.6),O("kasa",1160,560,1.0,1.2)),BTCV,BG),
 (VID("",C(N(0,65,620,430,220,"%",0.1,1.4,RED),Y("ZİRVEDEN DÜŞÜŞ",620,640,55,W_,0.9),O("grafik_asagi",1400,430,1.4,1.2,dg=None)),BORSA,"dusus"),[("Kira fatura acil",VID("",C(O("ev",420,430,1.2,0.1),O("sepet",780,430,1.2,0.6),O("kasa",1140,430,1.2,1.1),O("kalp",1500,430,1.2,1.6),O("carpi",960,430,2.2,2.4),Y("BU İŞE GİRMEMELİ",960,700,70,RED,2.6)),BTCV,BG))]),
 (VID("",C(Y("2",420,430,260,BLU,0.1,"pop"),Y("NE KADAR BEKLEYEBİLİRİM?",1160,350,55,W_,0.6),O("saat",1160,560,1.0,1.2)),BTCV,BG),[("Bir ay mı yoksa",VID("",C(O("takvim",520,430,1.3,0.1),Y("1 AY",520,640,60,W_,0.5),Y("mı",960,430,100,GOLD,0.9),O("takvim",1400,430,1.6,1.2),Y("4 YIL",1400,640,60,GOLD,1.6)),BTCV,BG))]),
 VID("",C(O("grafik_yukari",520,430,1.4,0.1,dg=None),Y("4 YIL ÖNCE ALAN: KÂRDA",520,640,45,GRN,0.5),O("grafik_asagi",1400,430,1.4,1.4,dg=None),Y("GEÇEN YIL ALAN: ~YARI YARIYA ZARARDA",1400,640,40,RED,2.2)),BORSA,"dusus"),
 VID("",C(Y("3",420,430,260,GOLD,0.1,"pop"),Y("%30 DAHA DÜŞERSE?",1160,350,60,W_,0.6),O("grafik_asagi",1160,560,1.0,1.2,dg=None)),BORSA,"dusus"),
 VID("",C(O("kisi",420,440,1.3,0.1,duygu="korkmus"),Y("PANİK SATIŞ?",420,660,50,RED,0.4),Y("mı",960,430,100,W_,1.0),O("hedef",1500,430,1.4,1.4),Y("PLANA SADIK MI?",1500,660,50,GRN,1.8)),BTCV,BG),
 VID("",C(O("uyari",560,430,1.5,0.1),Y("DÜRÜSTÇE CEVAP VEREMİYORSAN",1260,360,50,W_,0.6),Y("O PARAYI KOYMAMAK DAHA DOĞRU",1260,480,48,RED,1.6)),BTCV,BG),
 VID("",C(O("para",520,430,1.4,0.1),A(720,430,860,430,0.7,14,GOLD),O("btc",1000,300,0.7,1.0),O("btc",1000,560,0.7,1.4),O("btc",1300,430,0.7,1.8),Y("PARÇALARA BÖL",960,720,75,GOLD,1.2)),BTCV,BG),
 VID("",C(O("takvim",520,430,1.4,0.1),Y("HER AY AYNI TUTAR",1260,360,65,GRN,0.6),Y("ORTALAMA MALİYETLENDİRME",1260,500,48,W_,1.6)),BTCV,BG),
 VID("",C(O("grafik",520,430,1.4,0.1,dg=None),Y("DİBİ TUTTURAMAZSIN",1250,350,60,W_,0.6),Y("TEPEDEN DE HEPSİNİ ALMAZSIN",1250,480,52,GRN,1.6)),BTCV,BG),
 VID("",C(O("uyari",960,390,1.7,0.1),Y("TAVSİYE DEĞİL",960,640,90,RED,0.6),Y("SADECE YAYGIN BİR YÖNTEM",960,740,48,W_,1.4)),BTCV,BG),
 (VID("",C(O("btc",520,430,1.3,0.1),O("btc",760,430,0.8,0.5),O("btc",960,430,0.8,0.8),O("btc",1160,430,0.8,1.1),Y("DİĞER KRİPTOLAR",960,700,70,GOLD,1.3)),BTCV,BG),[("Bitcoin düşünce çoğu",VID("",C(O("btc",560,430,1.2,0.1),O("grafik_asagi",560,430,0.4,0.2,dg=None),O("grafik_asagi",1180,430,1.8,1.2,dg=None),Y("ALTCOİNLER DAHA SERT DÜŞER",960,700,60,RED,1.6)),BTCV,"dusus"))]),
 (VID("",C(O("btc",560,430,1.5,0.1,dg="pulse"),Y("EN BÜYÜK · EN KÖKLÜ",1260,400,65,GOLD,0.6),O("tik",1560,430,0.8,1.4)),BTCV,BG),[("Diğerleri daha da",VID("",C(O("uyari",960,400,1.7,0.1),Y("DİĞERLERİ DAHA DA RİSKLİ",960,690,75,RED,0.7)),BTCV,BG))]),
],"Tam zaman")

# 9 KAPANIS
BOL("KAPANIŞ","09 · KAPANIŞ",[
 (GR(None,(0,1),GG+("bugun",),(),None),[("Bitcoin zirveden yüzde",VID("",C(N(0,65,620,420,220,"%",0.1,1.4,RED),Y("ZİRVEDEN",620,620,55,W_,0.9),N(0,38,1330,420,220,"%",1.2,1.4,RED),Y("TL İLE 1 YILDA",1330,620,55,W_,2.0)),BTCV,"dusus"))]),
 VID("",C(O("saat",560,430,1.5,0.1),Y("DİBE YAKIN OLABİLİRİZ",1260,380,60,GRN,0.6),Y("GARANTİ YOK",1260,520,70,RED,1.6)),BTCV,BG),
 VID("",C(N(0,20,620,420,200," BİN",0.1,1.0,RED),Y("↔",960,420,150,W_,0.9),N(0,100,1330,420,200," BİN",0.8,1.4,GRN),Y("2027 TAHMİNLERİ",960,690,60,GOLD,1.8)),BTCV,BG),
 VID("",C(Y("FİYAT NE OLACAK?",960,320,90,W_,0.2),O("carpi",960,430,1.0,0.9),Y("BENİM PLANIM NE?",960,610,100,GOLD,1.4,"pop"),Y("YATIRIM TAVSİYESİ DEĞİLDİR",960,760,52,RED,2.6)),BTCV,BG),
 VID("",C(O("belge",560,430,1.5,0.1),O("kasa",1160,430,1.3,0.8),Y("KENDİ ARAŞTIRMAN · KAYBEDEBİLECEĞİN PARA",960,700,48,GOLD,1.4)),BTCV,BG),
 VID("",C(O("kalp",520,430,1.4,0.1),Y("BEĞEN",520,640,50,W_,0.4),O("bayrak",960,430,1.2,0.9,ulke="tr"),Y("ABONE OL",960,640,50,RED,1.2),O("yildiz",1400,430,1.4,1.5),Y("TAKİP ET",1400,640,50,GOLD,1.8)),BTCV,BG),
 VID("",C(O("btc",420,430,1.0,0.1),O("altin",780,430,1.0,0.5),O("banknot",1140,430,1.0,0.9),O("grafik",1500,430,1.0,1.3,dg=None),Y("HANGİ VARLIĞIN TEKNİK ANALİZİ?",960,700,55,GOLD,1.2),Y("ALTIN · DOLAR · BİTCOİN · EURO · GÜMÜŞ",960,780,38,W_,2.0)),BTCV,BG),
 VID("",C(O("konusma",960,380,2.0,0.1,metin="YORUMLARA YAZ!"),Y("EN ÇOK İSTENEN ANALİZ VİDEOYA",960,690,60,GOLD,1.0)),BTCV,BG),
],"Son")


# --- senin gorsellerin: bu sahnelerde yalniz gorsel (hareketli klip yok), digerlerinde klip varsa klip, yoksa yedek gorsel
ONLY={(0,1):"adam",(0,5):"telefon",(3,2):"kapak_bg",(5,0):"iki",(5,12):"iki",(6,12):"iki",(7,0):"telefon",(7,12):"iki",(7,14):"telefon",(7,18):"kapak_bg",(7,20):"coin",(8,4):"adam",(8,8):"coin"}
# grafik sahnelerinde grafigin ustune binen yazi etiketlerini kaldir (grafik zaten kendi etiketlerini cizer)
for sec in sahneler:
    for sc in sec["plan"]:
        if sc.get("fgraf") and sc.get("cizim"):
            sc["cizim"]["ogeler"]=[o for o in sc["cizim"]["ogeler"] if o.get("n")!="yazi"]
# daha cok kullanici gorseli: sahne tipi 'dusus' stok klibi olanlardan her 2.sini kullanici gorseliyle degistir
_uimgs=["coin","adam","telefon","iki","kapak_bg"]; _k=0; _n=0
for si,sec in enumerate(sahneler):
    for pi,sc in enumerate(sec["plan"]):
        if sc.get("hv") and pi>0 and (si,pi) not in ONLY:
            _n+=1
            if _n%3==0:
                sc.pop("hv",None); sc["g"]=_uimgs[_k%5]; sc["karart"]=0.5; _k+=1
_cyc=["kapak_bg","coin","adam","telefon","iki"]; _ci=0
for si,sec in enumerate(sahneler):
    for pi,sc in enumerate(sec["plan"]):
        if (si,pi) in ONLY:
            sc.pop("hv",None); sc["g"]=ONLY[(si,pi)]; sc["karart"]=0.55; sc["h"]="zi"
        elif sc.get("hv") and sc.get("g")=="kapak_bg":
            sc["g"]=_cyc[_ci%len(_cyc)]; _ci+=1
plan={"id":"bitcoin","kanal":"finans","foto_on":"btc_","foto_zoom":0.05,"grafik_modul":"btc_grafik",
 "baslik":"2027 Bitcoin Tahmini: Kriptolar Ne Olacak? Bitcoin Almanın Tam Zamanı mı?",
 "aciklama":"Bitcoin 126 bin dolardan 45 bin dolara düştü. Dip görüldü mü? 2027'de Bitcoin ne olur? Kriptolar ne olacak ve Bitcoin almanın tam zamanı mı? Bu videoda zirveden bugüne ne yaşandığını, dört yıllık döngüyü, büyük kurumların 2027 tahminlerini, grafikteki destek, direnç ve kırılım seviyelerini, üç senaryoyu ve Türk yatırımcı için Bitcoin, altın ve doların son bir yıllık TL karşılaştırmasını anlatıyorum.\n\nBu video yatırım tavsiyesi değildir; fiyatlar ve seviyeler 15 Aralık 2026'ya göredir, tahminler garanti değildir. Grafik: günlük kapanış verisi (BTC/USD), Yahoo Finance. Kaynaklar: Bitfinex 2027 görünüm raporu, Standard Chartered, CoinEx, Farside Investors (ETF akışları), Bloomberg HT (gram altın), hisse.net (kur). Görsellerin bir kısmı yapay zekâ ile üretilmiştir.",
 "etiketler":["bitcoin","2027 bitcoin tahmini","bitcoin ne olacak","bitcoin alınır mı","kripto para","bitcoin yorum","bitcoin analiz","bitcoin düşüş","bitcoin destek direnç","bitcoin halving","kripto 2027","bitcoin grafik"],
 "muzik":"merak","sahne_bosluk":0.3,"cumle_bosluk":0.16,"soru_bosluk":0.08,"whoosh":0.0,"etiket_goster":False,"ilerleme_cubugu":False,"ses_kilit":False,"outro_sn":8,"abone":False,
 "kapak":"kapak_aday/uzun_bitcoin_kapak.jpg","sahneler":sahneler}
plan["yorum"]="Hangi varlığın teknik analizini istiyorsun? Altın, dolar, Bitcoin, euro, gümüş: yorumlara yaz, en çok istenen analizi videoya alacağım."
json.dump(plan,open("/home/claude/mgo-robot/uzun_bitcoin.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(sahneler),sum(len(s["plan"]) for s in sahneler),sum(len(" ".join(s["satirlar"]).split()) for s in sahneler),"kelime")
