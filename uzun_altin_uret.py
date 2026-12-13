import json, datetime as dt
import altin_grafik as AG
GOLD=[255,196,46]; GRN=[64,160,100]; RED=[226,72,61]; BLU=[96,140,230]; W_=[244,241,232]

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
GOLDV=["gold bars","gold bullion","gold bar","gold","bullion","gold ingot","gold coins","gold coin"]; COINV=["gold coins","gold coin","coins stack","coins","money coins","gold"]
BORSA=["stock market chart","trading screen","candlestick chart","stock exchange","stock chart","trader monitors","stock market"]
BANKA=["bank interior","bank building","bank","atm machine","money"]
DOVIZ=["dollar bills","us dollar","dollar","banknotes","money","currency"]
MARKET=["supermarket shopping","price tags","shopping cart","grocery store","supermarket"]
EV=["house keys","real estate"]

# ---- grafik sahnesi
_s=AG.veri(); _n=len(_s)
def fr(d):
    i=min(range(_n),key=lambda q:abs((_s[q][0]-d).days)); return i/(_n-1)
F_ZIRVE=fr(dt.date(2026,1,29)); F_SUB=fr(dt.date(2026,2,3)); F_MART=fr(dt.date(2026,3,31))
def GR(an,ciz,goster=(),yeni=(),cizim=None,arka="sikke_kulce"):
    sp={"arka":arka,"ciz":list(ciz),"goster":list(goster),"yeni":[list(x) for x in yeni]}
    return S(an,cizim,fgraf=sp)

sahneler=[]
def SEC(etiket,satirlar,plan,bolum):
    sahneler.append({"etiket":etiket,"satirlar":satirlar,"plan":plan,"bolum":bolum})

# 1 ACILIS
SEC("01 · AÇILIŞ",[
 "Altını olan mutlaka izlesin.",
 "Ocak'ta altın tarihi rekor kırdı. Herkes altın uçuyor diyordu. Bugün ise o zirveden uzakta.",
 "Ve herkes aynı soruları soruyor.",
 "Çok çıkmıştı, şimdi neden düşüyor? Hazır bu kadar düşükken alsam mı? Ama alırsam daha da düşer mi? Çok düştü, buradan alırsam tekrar o yüksek rakamları görür mü?",
 "Ev ya da araba almak için altın biriktirenlerin de kafası karışık: bozdurayım mı, bekleyeyim mi?",
 "Bu videoyu tam bunun için hazırladık. Altının bu yıl başına neler geldiğini, büyük bankaların ne beklediğini, grafiğin ne anlattığını ve hangi durumda ne mantıklı olabileceğini sade bir dille konuşacağız.",
 "Amacımız al ya da sat demek değil. Altınla ilgili bir işlem yapacaksan net fikirlerle hareket etmen. Baştan söyleyeyim: Bu video yatırım tavsiyesi değildir."],[
 VID(None,C(Y("ALTINI OLAN",960,250,150,W_,0.1,"pop"),Y("MUTLAKA İZLESİN!",960,440,150,GOLD,0.5,"pop"),O("altin",960,640,1.1,0.9,dg="pulse")),GOLDV,"sikke_kulce",0.5),
 IMG("Ocak'ta altın tarihi rekor",C(O("takvim",470,400,1.4,0.1),T("OCAK",470,610,BLU,0.3,1.3),O("grafik_yukari",1000,400,1.8,0.6,dg=None),Y("TARİHİ REKOR",1450,420,80,GOLD,1.2)),"sikke_kulce"),
 VID("Herkes altın uçuyor",C(O("kisi",560,440,1.5,0.1,duygu="mutlu"),O("konusma",1260,330,1.5,0.7,metin="ALTIN UÇUYOR!"),O("roket",1500,560,1.0,1.3)),COINV,"sikke_kulce"),
 VID("Bugün ise o zirveden",C(O("grafik_asagi",620,420,1.8,0.1,dg=None),Y("ZİRVEDEN UZAK",1300,420,90,RED,0.8)),BORSA,"fed_dusus"),
 IMG("Ve herkes aynı soruları",C(O("soru",960,380,2.0,0.1,dg="pulse"),Y("AYNI SORULAR",960,690,120,GOLD,0.6,"pop")),"kapak_bg"),
 VID("Çok çıkmıştı şimdi neden",C(O("kisi",560,440,1.5,0.1,duygu="dusunceli"),O("konusma",1260,340,1.5,0.6,metin="NEDEN DÜŞÜYOR?"),O("grafik_asagi",1500,580,0.9,1.2,dg=None)),BORSA,"fed_dusus"),
 VID("Hazır bu kadar düşükken",C(O("kisi",560,440,1.5,0.1,duygu="dusunceli"),O("konusma",1260,340,1.5,0.6,metin="ALSAM MI?"),O("altin",1500,590,0.9,1.2)),GOLDV,"sikke_kulce"),
 VID("Ama alırsam daha da",C(O("altin",560,430,1.5,0.1),O("grafik_asagi",1260,420,1.6,0.6,dg=None),Y("DAHA DA DÜŞER Mİ?",1000,690,80,RED,1.0)),BORSA,"fed_dusus"),
 VID("Çok düştü buradan alırsam",C(O("altin",560,430,1.5,0.1),O("grafik_yukari",1260,420,1.6,0.6,dg=None),Y("TEKRAR YÜKSELİR Mİ?",1000,690,80,GRN,1.0)),GOLDV,"sikke_kulce"),
 IMG("Ev ya da araba almak",C(O("ev",520,420,1.5,0.1),O("araba",1400,440,1.4,0.5),O("altin",960,430,1.1,0.9),Y("BOZDURAYIM MI, BEKLEYEYİM Mİ?",960,690,70,GOLD,1.6)),"sikke_kulce"),
 VID("Bu videoyu tam bunun",C(O("altin",420,420,1.3,0.1),O("banka",960,420,1.3,0.9),O("grafik",1500,420,1.3,1.7,dg=None),Y("ALTIN · BANKALAR · GRAFİK",960,680,70,W_,2.2)),GOLDV,"sikke_kulce"),
 IMG("Amacımız al ya da",C(O("terazi",960,400,1.8,0.1),Y("AL YA DA SAT DEMEK DEĞİL",960,690,80,GOLD,0.8)),"kapak_bg"),
 VID("Baştan söyleyeyim",C(O("uyari",960,400,1.8,0.1),Y("YATIRIM TAVSİYESİ DEĞİLDİR",960,690,80,RED,0.7)),GOLDV,"sikke_kulce")],
 "Açılış")

# 2 BU YIL ALTINA NE OLDU
SEC("02 · BU YIL ALTINA NE OLDU",[
 "Hikâyeyi baştan alalım.",
 "Ocak'ta altın rekor üstüne rekor kırdı. Gram altın 7 bin 811 liraya kadar çıktı.",
 "Ama yükseliş o kadar hızlıydı ki, rekordan sadece bir gün sonra altın yüzde 9 düştü. Yatırımcılar başka yerlerdeki kayıpları kapatmak için nakit ihtiyacıyla altını sattı.",
 "Sonra Mart'ta ikinci dalga geldi. Savaş korkusu petrolü yükseltti, petrol enflasyon korkusunu büyüttü. Fed de faiz indirmeyeceğini, hatta artırabileceğini söyledi.",
 "Altın Mart'ta yüzde 12 düştü. Bu, 17 yılın en sert aylık düşüşüydü.",
 "Üçüncü darbe Aralık'ta geldi: Fed faizi gerçekten artırdı. Ertesi gün altın bir günde yaklaşık yüzde 4 düştü.",
 "Mantık basit. Altın faiz ödemez. Faiz yükselince insanlar parayı mevduata ya da tahvile koyar, altın geride kalır."],[
 GR(None,(0,F_ZIRVE)),
 GR("Ocak'ta altın rekor",(F_ZIRVE,F_ZIRVE),(),[("zirve",0.4)],C(N(0,7811,1250,330,150," TL",0.8,1.8,GOLD),Y("GRAM ALTIN REKORU",1250,450,50,W_,1.2))),
 GR("Ama yükseliş o kadar",(F_ZIRVE,F_SUB),("zirve",),(),C(Y("-%9",1500,360,190,RED,2.4,"pop"))),
 VID("Yatırımcılar başka yerlerdeki",C(O("kisi",560,440,1.5,0.1,duygu="korkmus"),O("altin",1000,430,1.1,0.7),A(1130,430,1480,430,1.1,18,GOLD),O("para",1560,430,1.2,1.4),Y("NAKİT İHTİYACI",1060,690,80,W_,1.6)),BORSA,"fed_dusus"),
 GR("Sonra Mart'ta ikinci",(F_SUB,F_MART),("zirve",),[("mart",1.6)]),
 VID("Savaş korkusu petrolü",C(O("fabrika",520,430,1.5,0.1),A(700,430,1000,430,0.7,18,RED),T("PETROL ↑",1250,420,RED,1.0,1.8),O("unlem",1500,560,1.0,1.4)),BORSA,"fed_dusus"),
 IMG("Fed de faiz",C(O("banka",560,430,1.6,0.1),T("FED",560,640,BLU,0.3,1.3),O("ok",1060,430,1.0,0.8),Y("FAİZ İNDİRMEZ",1380,330,70,W_,0.9),Y("HATTA ARTIRABİLİR",1380,450,70,RED,1.6)),"fed_bina"),
 GR("Altın Mart'ta yüzde 12",(F_MART,F_MART),("zirve","mart"),(),C(Y("-%12",1500,360,190,RED,0.5,"pop"))),
 VID("Bu 17 yılın en sert",C(O("takvim",560,430,1.6,0.1),T("17 YIL",560,640,GOLD,0.4,1.5),Y("EN SERT AYLIK DÜŞÜŞ",1250,430,80,RED,1.0)),BORSA,"fed_dusus"),
 GR("Üçüncü darbe Aralık'ta",(F_MART,1.0),("zirve","mart"),[("bugun",1.9)]),
 IMG("Fed faizi gerçekten artırdı",C(O("banka",560,430,1.6,0.1),O("grafik_yukari",1160,420,1.6,0.8,dg=None),T("FAİZ ARTTI",1160,650,BLU,1.2,1.5)),"fed_bina"),
 IMG("Ertesi gün altın bir",C(O("altin",560,430,1.6,0.1),A(760,430,1120,430,0.7,20,RED),Y("-%4",1380,420,200,RED,1.0,"pop"),Y("BİR GÜNDE",1380,600,60,W_,1.6)),"fed_dusus"),
 VID("Mantık basit",C(O("terazi",960,400,1.9,0.1),Y("FAİZ ÖDEMEZ",960,690,100,GOLD,0.7)),BANKA,"merkez_kasa"),
 VID("Faiz yükselince insanlar",C(O("kisi",420,430,1.3,0.1,duygu="normal"),A(560,430,820,430,0.7,16,GOLD),O("banka",960,430,1.4,1.0),Y("MEVDUAT · TAHVİL",960,650,52,BLU,1.2)),BANKA,"merkez_kasa"),
 VID("altın geride kalır",C(O("altin",760,430,1.5,0.1),O("grafik_asagi",1260,430,1.5,0.7,dg=None),Y("ALTIN GERİDE KALIR",1000,690,70,RED,1.2)),GOLDV,"sikke_kulce")],
 "Bu yıl altına ne oldu")

# 3 BUGUN NEREDEYIZ
SEC("03 · BUGÜN NEREDEYİZ",[
 "Peki bugün neredeyiz?",
 "Cuma kapanışına göre gram altın yaklaşık 6 bin 150 lira. Zirveden yaklaşık beşte bir kadar aşağıda.",
 "Ama ilginç bir şey var. Yıl başında gram altın yaklaşık 6 bin 50 liraydı. Yani yıl başına göre neredeyse aynı yerde. Dünya altını bu kadar düşmüşken gram nasıl yerinde kaldı?",
 "Cevap dolar kuru. Gram altın, hem dünyadaki altın fiyatına hem de dolar kuruna bağlı. Dünyada altın düştü, ama dolar lira karşısında yükseldi. İkisi birbirini götürdü.",
 "Ve kimsenin söylemediği kısım: Aynı sürede fiyatlar yaklaşık yüzde 29 arttı. Yani gram altın liradan yerinde saydı ama marketteki fiyatlar arttı. Altın bu yıl enflasyonun gerisinde kaldı."],[
 VID(None,C(O("kisi",560,440,1.5,0.1,duygu="dusunceli"),O("soru",1260,400,1.6,0.7,dg="pulse"),Y("BUGÜN NEREDEYİZ?",960,690,90,GOLD,1.0)),GOLDV,"sikke_kulce"),
 VID("Cuma kapanışına göre gram",C(T("GRAM ALTIN",960,300,GOLD,0.1,1.5),N(0,6150,960,470,230," TL",0.4,1.8,W_),Y("11 ARALIK CUMA KAPANIŞI",960,690,60,GOLD,1.4)),DOVIZ,"sikke_kulce"),
 VID("Zirveden yaklaşık beşte",C(O("grafik_asagi",620,430,1.7,0.1,dg=None),Y("ZİRVEDEN %20 AŞAĞIDA",1280,430,80,RED,0.8)),BORSA,"fed_dusus"),
 IMG("Ama ilginç bir şey",C(O("takvim",470,420,1.4,0.1),T("YIL BAŞI",470,630,BLU,0.3,1.3),N(0,6050,1100,420,190," TL",0.6,1.4,W_),O("unlem",1560,430,1.0,1.3)),"sikke_kulce"),
 VID("Yani yıl başına göre",C(O("altin",620,430,1.5,0.1),Y("=",960,420,200,GOLD,0.6),O("altin",1300,430,1.5,0.9),Y("NEREDEYSE AYNI YER",960,690,80,W_,1.3)),GOLDV,"sikke_kulce"),
 VID("Dünya altını bu kadar",C(O("dunya",560,430,1.6,0.1),O("grafik_asagi",1060,430,1.4,0.7,dg=None),O("soru",1450,430,1.3,1.3,dg="pulse"),Y("GRAM NASIL YERİNDE KALDI?",960,690,70,GOLD,1.9)),BORSA,"fed_dusus"),
 VID("Cevap dolar kuru",C(O("banknot",960,400,1.9,0.1),Y("DOLAR KURU",960,690,120,GOLD,0.7,"pop")),DOVIZ,"sikke_kulce"),
 IMG("Gram altın hem dünyadaki",C(O("dunya",470,430,1.5,0.1),T("ONS ALTIN",470,650,GOLD,0.4,1.3),Y("+",800,420,160,W_,1.0),O("banknot",1130,430,1.4,1.2),T("DOLAR KURU",1130,650,GRN,1.6,1.3),Y("=",1450,420,160,W_,2.0),O("altin",1650,430,1.2,2.3),T("GRAM",1650,650,GOLD,2.5,1.2)),"sikke_kulce"),
 VID("Dünyada altın düştü",C(O("grafik_asagi",520,430,1.6,0.1,dg=None),Y("DÜNYA ALTINI ↓",520,650,52,RED,0.4),O("grafik_yukari",1400,430,1.6,1.3,dg=None),T("DOLAR ↑",1400,650,GRN,1.6,1.3)),DOVIZ,"sikke_kulce"),
 VID("İkisi birbirini götürdü",C(O("terazi",960,400,2.0,0.1),Y("İKİSİ BİRBİRİNİ GÖTÜRDÜ",960,690,80,GOLD,0.9)),GOLDV,"sikke_kulce"),
 VID("Ve kimsenin söylemediği",C(O("unlem",960,400,1.9,0.1),Y("KİMSENİN SÖYLEMEDİĞİ KISIM",960,690,80,RED,0.7)),MARKET,"kapak_bg"),
 VID("Aynı sürede fiyatlar",C(O("market",560,430,1.7,0.1),O("grafik_yukari",1160,420,1.5,0.7,dg=None),N(0,29,1480,420,180,"%",0.8,1.4,RED)),MARKET,"kapak_bg"),
 IMG("Yani gram altın liradan",C(O("altin",560,430,1.5,0.1),Y("YERİNDE",560,650,70,W_,0.5),O("market",1360,430,1.5,1.0),Y("%29 PAHALANDI",1360,650,70,RED,1.4)),"sikke_kulce"),
 VID("Altın bu yıl enflasyonun",C(O("terazi",960,400,1.9,0.1),Y("ALTIN ENFLASYONUN GERİSİNDE",960,690,75,RED,0.8)),GOLDV,"sikke_kulce")],
 "Bugün neredeyiz")

# 4 KIM ALIYOR KIM SATIYOR
SEC("04 · KİM ALIYOR, KİM SATIYOR",[
 "Altını şu an kim alıyor, kim satıyor?",
 "Dünya Altın Konseyi'nin verilerine göre bir ayrışma var.",
 "Merkez bankaları ve büyük kurumlar düşüşü fırsat gördü. Merkez bankalarının altın alımı üçüncü çeyrekte geçen yıla göre yüzde 42 arttı.",
 "Küçük yatırımcı ise geri çekildi. Külçe, sikke ve mücevher talebi geriledi. Türkiye'de de aynı: zirveden altın alanlar temkinli, bir daha yanmayayım havasında.",
 "Ama dikkat: Merkez bankası desteği her zaman garanti değil. Yılın ilk çeyreğinde alımlar beklenenden çok daha az kalmıştı."],[
 IMG(None,C(O("kisi",420,440,1.4,0.1,duygu="normal"),O("banka",960,430,1.4,0.6),O("altin",1500,430,1.3,1.1),Y("KİM ALIYOR? KİM SATIYOR?",960,690,75,GOLD,1.6)),"merkez_kasa",0.4),
 VID("Dünya Altın Konseyi'nin verilerine",C(O("dunya",560,430,1.6,0.1),O("altin",1000,430,1.2,0.7),Y("DÜNYA ALTIN KONSEYİ",1260,330,60,GOLD,0.3),O("belge",1400,470,1.2,0.9)),GOLDV,"merkez_kasa"),
 VID("Merkez bankaları ve büyük",C(O("banka",560,430,1.7,0.1),A(760,430,1110,430,0.7,20,GRN),O("altin",1300,430,1.5,1.0),Y("DÜŞÜŞÜ FIRSAT GÖRDÜ",960,660,52,GRN,1.3)),GOLDV,"merkez_kasa"),
 IMG("Merkez bankalarının altın alımı",C(O("banka",560,430,1.5,0.1),O("grafik_yukari",1000,430,1.4,0.7,dg=None),N(0,42,1400,420,200,"%",0.9,1.4,GRN),Y("3. ÇEYREK, GEÇEN YILA GÖRE",960,690,55,W_,1.4)),"merkez_kasa"),
 VID("Küçük yatırımcı ise",C(O("kisi",520,440,1.5,0.1,duygu="korkmus"),A(720,430,420,430,0.7,16,RED),T("GERİ ÇEKİLDİ",960,420,RED,0.9,1.6)),COINV,"sikke_kulce"),
 VID("Külçe sikke ve mücevher",C(O("altin",470,430,1.3,0.1),O("coin",960,430,1.3,0.7),O("elmas",1450,430,1.3,1.3),Y("TALEP GERİLEDİ",960,690,80,RED,1.9)),COINV,"sikke_kulce"),
 VID("Türkiye'de de aynı",C(O("bayrak",560,430,1.5,0.1,ulke="tr"),O("kisi",1160,440,1.4,0.7,duygu="dusunceli"),O("konusma",1500,330,1.1,1.3,metin="BİR DAHA YANMAYAYIM")),COINV,"sikke_kulce"),
 IMG("Ama dikkat Merkez bankası",C(O("uyari",960,400,1.8,0.1),Y("DESTEK GARANTİ DEĞİL",960,690,85,RED,0.7)),"merkez_kasa"),
 VID("Yılın ilk çeyreğinde alımlar",C(O("takvim",560,430,1.5,0.1),T("İLK ÇEYREK",560,650,BLU,0.3,1.3),O("grafik_asagi",1260,430,1.5,0.9,dg=None),Y("BEKLENENDEN AZ",1260,650,70,RED,1.3)),GOLDV,"merkez_kasa")],
 "Kim alıyor, kim satıyor")

# 5 GRAFIK
GX=("zirve","mart")
SEC("05 · GRAFİK NE SÖYLÜYOR",[
 "Grafik ne söylüyor? Teknik analizi tahmin gibi değil, piyasa nereye bakıyor diye okuyalım.",
 "Gram altında en önemli çizgi, 6 bin lira civarı. Bu seviye hem psikolojik hem teknik destek olarak izleniyor.",
 "Dünya altınında karşılığı, onsta yaklaşık 3 bin 650 dolar.",
 "Bu çizginin altında kalınırsa analistler bir sonraki durak olarak gramda yaklaşık 5 bin 750 civarına bakıyor.",
 "Yukarıda ise ilk büyük engel, gramda yaklaşık 6 bin 350 ile 6 bin 600 arası. Dünya altınında bu, 3 bin 850 ile 4 bin dolar arası.",
 "Bir analize göre ons altın 3 bin 650 ile 3 bin 690 bandının üzerinde kaldığı sürece 3 bin 830 ile 3 bin 850 dolar bölgesine doğru yükseliş bekleniyor.",
 "Altın bu bölgeyi kalıcı olarak aşarsa, bazı analistler bunu trend dönüyor diye okuyor. Aşamazsa, yatay seyir devam edebilir.",
 "Yani özet: 6 bin altında risk, 6 bin 600 üstünde umut. Arada bekleme bölgesi."],[
 GR(None,(0,1),GX,[("bugun",2.6)]),
 GR("Gram altında en önemli",(1,1),GX+("bugun",),[("destek",0.5)]),
 GR("Dünya altınında karşılığı",(1,1),GX+("bugun","destek"),(),C(Y("ONS ≈ 3.650 $",1080,330,58,GOLD,0.4))),
 GR("Bu çizginin altında kalınırsa",(1,1),GX+("bugun","destek"),[("derin",0.6)]),
 GR("Yukarıda ise ilk büyük",(1,1),GX+("bugun","destek","derin"),[("direnc",0.6)]),
 GR("Dünya altınında bu",(1,1),GX+("bugun","destek","derin","direnc"),(),C(Y("ONS ≈ 3.850-4.000 $",1080,330,58,GOLD,0.4))),
 GR("Bir analize göre ons",(1,1),GX+("bugun","destek","derin","direnc"),(),C(Y("ONS 3.650-3.690 ÜSTÜ",1080,330,58,GRN,0.4))),
 GR("Altın bu bölgeyi kalıcı",(1,1),GX+("bugun","destek","derin","direnc"),(),C(Y("KALICI AŞARSA: TREND DÖNÜYOR",1080,330,58,GRN,0.4))),
 GR("Aşamazsa yatay seyir",(1,1),GX+("bugun","destek","derin","direnc"),(),C(Y("AŞAMAZSA: YATAY SEYİR",1080,330,58,BLU,0.4))),
 GR("Yani özet",(1,1),GX+("bugun","destek","derin","direnc"),(),C(Y("6 BİN ALTINDA RİSK",1080,330,58,RED,0.4),Y("6.600 ÜSTÜNDE UMUT",1080,420,58,GRN,1.6)))],
 "Grafik ne söylüyor")

# 6 BUYUK BANKALAR
SEC("06 · BÜYÜK BANKALAR NE BEKLİYOR",[
 "Büyük bankalar ne bekliyor?",
 "Önce dürüst bir not: Bu yıl bankaların tahminleri çok yanıldı. Goldman Sachs Ocak'ta yıl sonu için 5 bin 400 dolar diyordu. Bugün altın o rakamın çok altında.",
 "Şimdiki beklentiye bakalım. Bankaların çoğu 2027 sonu için altının bugünkünden yukarıda olacağını söylüyor. Tahminlerin ortası, bugünkü kurla gram altında yaklaşık 7 bin 900 liraya denk geliyor. En kötümser yaklaşık 7 bin, en iyimser yaklaşık 8 bin 900.",
 "Ama hemen hepsi şunu da ekliyor: Toparlanma 2027'nin ikinci yarısına kalabilir. Çünkü Goldman'a göre Batılı yatırımcılar ancak Fed faiz indirmeye başlayınca altına geri döner. Fed ise şu an faiz artırıyor.",
 "Bir de kur etkisi var. Piyasa, dolarda 12 ay sonrası için bugünkünden yaklaşık beşte bir yüksek bir seviye bekliyor. Bu gerçekleşirse, dünyada altın hiç yükselmese bile gram altın liradan yükselir. Ama enflasyon da arttığı için kazancın alım gücüne yansıması sınırlı olur."],[
 VID(None,C(O("banka",420,430,1.4,0.1),O("banka",960,430,1.4,0.5),O("banka",1500,430,1.4,0.9),Y("BÜYÜK BANKALAR NE BEKLİYOR?",960,690,70,GOLD,1.5)),BANKA,"fed_bina"),
 VID("Önce dürüst bir not",C(O("uyari",960,400,1.8,0.1),Y("BANKALAR DA YANILDI",960,690,90,RED,0.7)),BORSA,"fed_dusus"),
 IMG("Goldman Sachs Ocak'ta yıl",C(O("banka",560,430,1.5,0.1),T("GOLDMAN SACHS",560,650,GOLD,0.3,1.3),O("hedef",1260,430,1.5,0.9),Y("OCAK TAHMİNİ: 5.400 $",1260,650,60,W_,1.5)),"fed_bina"),
 VID("Bugün altın o rakamın",C(O("hedef",620,430,1.5,0.1),A(820,430,1120,430,0.6,18,RED),O("grafik_asagi",1300,430,1.5,1.0,dg=None),Y("TAHMİNİN ÇOK ALTINDA",960,690,75,RED,1.4)),BORSA,"fed_dusus"),
 VID("Şimdiki beklentiye bakalım",C(O("buyutec",960,400,1.9,0.1),Y("ŞİMDİKİ BEKLENTİ",960,690,100,GOLD,0.7)),BANKA,"fed_bina"),
 VID("Bankaların çoğu 2027",C(O("takvim",560,430,1.6,0.1),T("2027 SONU",560,650,BLU,0.3,1.3),O("grafik_yukari",1260,430,1.6,0.9,dg=None),Y("ŞİMDİKİNDEN YUKARI",1260,650,65,GRN,1.4)),BANKA,"fed_bina"),
 VID("Tahminlerin ortası bugünkü",C(Y("TAHMİNLERİN ORTASI",960,300,52,GOLD,0.1),N(0,7900,960,470,220," TL",0.5,1.8,W_),Y("GRAM ALTIN · BUGÜNKÜ KURLA",960,690,55,GOLD,1.8)),GOLDV,"sikke_kulce"),
 VID("En kötümser yaklaşık",C(T("EN KÖTÜMSER",560,320,RED,0.1,1.4),N(0,7000,560,480,150," TL",0.4,1.4,W_)),GOLDV,"sikke_kulce"),
 VID("en iyimser yaklaşık",C(T("EN KÖTÜMSER",560,320,RED,0.0,1.4),Y("7.000 TL",560,480,110,W_,0.0),T("EN İYİMSER",1360,320,GRN,0.1,1.4),N(0,8900,1360,480,150," TL",0.4,1.4,W_)),GOLDV,"sikke_kulce"),
 VID("Ama hemen hepsi şunu",C(O("takvim",560,430,1.6,0.1),Y("2027 İKİNCİ YARI",560,650,52,BLU,0.3),O("saat",1260,430,1.5,0.9),Y("TOPARLANMA GEÇ GELEBİLİR",960,690,65,GOLD,1.4)),BORSA,"fed_dusus"),
 IMG("Çünkü Goldman'a göre",C(O("kisi",420,440,1.3,0.1,duygu="normal"),Y("BATILI YATIRIMCI",420,650,52,GOLD,0.3),A(600,430,900,430,0.8,16,GOLD),O("banka",1040,430,1.4,1.0),T("FED İNDİRİM",1040,650,BLU,1.2,1.2),A(1200,430,1500,430,1.6,16,GOLD),O("altin",1560,430,1.2,1.9)),"fed_bina"),
 IMG("Fed ise şu an faiz",C(O("banka",620,430,1.6,0.1),O("grafik_yukari",1260,430,1.5,0.7,dg=None),Y("FED ŞU AN FAİZ ARTIRIYOR",960,690,70,RED,1.0)),"fed_bina"),
 VID("Bir de kur etkisi var",C(O("banknot",960,400,1.9,0.1),Y("KUR ETKİSİ",960,690,110,GOLD,0.7)),DOVIZ,"sikke_kulce"),
 VID("Piyasa dolarda 12 ay",C(O("takvim",560,430,1.5,0.1),T("12 AY SONRASI",560,650,BLU,0.3,1.3),O("banknot",1260,430,1.4,0.9),Y("DOLAR ≈ %20 YUKARI",1260,650,60,GRN,1.4)),DOVIZ,"sikke_kulce"),
 VID("Bu gerçekleşirse dünyada altın",C(O("altin",470,430,1.3,0.1),Y("YATAY",470,640,70,W_,0.4),O("ok",960,430,1.0,0.9),O("altin",1450,430,1.5,1.2),Y("GRAM YÜKSELİR",1450,640,70,GRN,1.5)),GOLDV,"sikke_kulce"),
 VID("Ama enflasyon da arttığı",C(O("market",560,430,1.6,0.1),O("terazi",1260,430,1.6,0.9),Y("KAZANCIN ALIM GÜCÜ SINIRLI",960,690,65,RED,1.4)),MARKET,"kapak_bg")],
 "Büyük bankalar")

# 7 ALIM SATIM
SEC("07 · HANGİ DURUMDA MANTIKLI",[
 "Peki hangi durumda alım ya da satım mantıklı olabilir?",
 "Sana al ya da sat diyemem. Ama profesyonellerin nelere baktığını söyleyebilirim.",
 "Almayı düşünenler için analistlerin baktığı üç koşul var.",
 "Bir: Fed'in faiz artırımını bitirdiğine dair sinyal.",
 "İki: Altının yukarıda konuştuğumuz direnç bölgesini kalıcı olarak geçmesi.",
 "Üç: Tek seferde değil, parça parça alım. Çünkü dibi kimse bilmiyor.",
 "Altını olanlar için ise: Ne kadara aldığın kararını belirlememeli. Önemli olan, bugünden sonra altının senin hedefine yetip yetmediği.",
 "Vaden uzunsa düşüş geçici olabilir. Parayı yakında kullanacaksan, bu yıl altının bir ayda yüzde 12 düşebildiğini gördük."],[
 VID(None,C(O("terazi",960,400,1.9,0.1),Y("NE ZAMAN MANTIKLI?",960,690,100,GOLD,0.7)),GOLDV,"sikke_kulce"),
 VID("Sana al ya da",C(O("kisi",560,440,1.5,0.1,duygu="normal"),O("konusma",1260,340,1.5,0.7,metin="NEYE BAKIYORLAR?")),BORSA,"fed_dusus"),
 VID("Almayı düşünenler için",C(O("buyutec",560,430,1.6,0.1),Y("ALMAYI DÜŞÜNENLER",1260,380,80,GOLD,0.5),T("3 KOŞUL",1260,520,BLU,1.0,1.6)),GOLDV,"sikke_kulce"),
 IMG("Bir Fed'in faiz",C(Y("1",420,430,260,GRN,0.1,"pop"),O("banka",900,430,1.6,0.5),O("tik",1330,430,1.1,1.3),Y("FED FAİZ ARTIRIMINI BİTİRDİ",960,690,65,W_,1.1)),"fed_bina"),
 VID("İki Altının yukarıda",C(Y("2",420,430,260,GRN,0.1,"pop"),O("altin",900,430,1.4,0.5),O("grafik_yukari",1330,430,1.3,1.1,dg=None),Y("DİRENCİ KALICI GEÇMESİ",960,690,65,W_,1.3)),GOLDV,"sikke_kulce"),
 VID("Üç Tek seferde değil",C(Y("3",420,430,260,GRN,0.1,"pop"),O("altin",800,430,1.0,0.5),O("altin",1020,430,1.0,0.9),O("altin",1240,430,1.0,1.3),Y("PARÇA PARÇA ALIM",960,690,80,W_,1.5)),COINV,"sikke_kulce"),
 VID("Çünkü dibi kimse",C(O("buyutec",960,400,1.8,0.1),O("soru",1330,380,1.2,0.8,dg="pulse"),Y("DİBİ KİMSE BİLMİYOR",960,690,85,GOLD,0.9)),BORSA,"fed_dusus"),
 VID("Altını olanlar için ise",C(O("kisi",520,440,1.5,0.1,duygu="normal"),O("altin",1060,430,1.5,0.7),Y("ALTINI OLANLAR",1060,650,70,GOLD,1.0)),GOLDV,"sikke_kulce"),
 IMG("Ne kadara aldığın kararını",C(O("etiket",560,430,1.3,0.1,metin="NE KADARA ALDIN"),O("carpi",560,430,1.0,0.8),O("hedef",1260,430,1.5,1.2),Y("ASIL SORU: HEDEFİNE YETİYOR MU?",960,690,65,GOLD,1.6)),"sikke_kulce"),
 VID("Vaden uzunsa düşüş",C(O("takvim",560,430,1.7,0.1),O("grafik_yukari",1260,430,1.5,0.8,dg=None),Y("VADE UZUNSA GEÇİCİ OLABİLİR",960,690,65,GRN,1.1)),GOLDV,"sikke_kulce"),
 VID("Parayı yakında kullanacaksan",C(O("saat",560,430,1.6,0.1),O("grafik_asagi",1260,430,1.5,0.8,dg=None),N(0,12,1260,640,110,"% / 1 AY",1.2,1.2,RED)),BORSA,"fed_dusus")],
 "Hangi durumda mantıklı")

# 8 EV ARABA
SEC("08 · EV VE ARABA ALACAKLARA",[
 "Ev ve araba alacaklara özel bir not.",
 "Şu soruyu sor: Bu parayı kaç ay sonra kullanacağım?",
 "Hedefin bir iki yıl içindeyse altının oynaklığı planını bozabilir. Hedefin uzaksa zamanın var.",
 "Parayı kısmen bozdurup kalanını beklemek de bir yöntem. Çünkü amaç doğru tahmin etmek değil, hedefe ulaşmak."],[
 IMG(None,C(O("ev",520,430,1.6,0.1),O("araba",1400,450,1.5,0.5),O("altin",960,430,1.1,0.9,dg="pulse"),Y("EV VE ARABA ALACAKLARA",960,690,75,GOLD,1.3)),"sikke_kulce"),
 VID("Şu soruyu sor",C(O("takvim",560,430,1.7,0.1),O("soru",1260,430,1.6,0.8,dg="pulse"),Y("KAÇ AY SONRA KULLANACAĞIM?",960,690,70,GOLD,1.2)),COINV,"sikke_kulce"),
 VID("Hedefin bir iki yıl",C(O("takvim",420,430,1.1,0.1),O("grafik",960,430,1.4,0.6),O("ev",1500,430,1.2,1.2,dg="sarsinti"),Y("YAKIN HEDEF: OYNAKLIK PLANI BOZAR",960,690,60,RED,1.6)),BORSA,"fed_dusus"),
 VID("Hedefin uzaksa zamanın",C(O("takvim",420,430,1.6,0.1),O("grafik_yukari",960,430,1.4,0.7,dg=None),O("ev",1500,430,1.2,1.3,dg=None),Y("UZAK HEDEF: ZAMANIN VAR",960,690,65,GRN,1.6)),GOLDV,"sikke_kulce"),
 IMG("Parayı kısmen bozdurup",C(O("altin",520,430,1.5,0.1),A(720,430,1060,430,0.7,18,GOLD),O("para",1220,430,1.3,1.0),O("ev",1500,330,0.8,1.4),O("araba",1500,560,0.8,1.8),T("BİR KISMI",900,630,GOLD,1.1,1.2)),"sikke_kulce"),
 VID("Çünkü amaç doğru tahmin",C(O("hedef",960,400,1.9,0.1),Y("AMAÇ HEDEFE ULAŞMAK",960,690,85,GOLD,0.8)),GOLDV,"sikke_kulce")],
 "Ev ve araba")

# 9 BES SORU
SEC("09 · KENDİNE SORACAĞIN 5 SORU",[
 "Kendine soracağın beş soru.",
 "Bir: Altını ne için tutuyorum? Korunmak için mi, kazanmak için mi?",
 "İki: Birikimimin ne kadarı altında? Hepsi tek yerde mi?",
 "Üç: Bu parayı ne zaman kullanacağım?",
 "Dört: Alış ve satış arasındaki farkı hesapladım mı?",
 "Beş: Planım var mı, yoksa sadece haberleri mi izliyorum?"],[
 IMG(None,C(O("soru",960,380,2.0,0.1,dg="pulse"),Y("5 SORU",960,690,160,GOLD,0.6,"pop")),"kapak_bg",0.55),
 IMG("Bir Altını ne için",C(Y("1",360,420,260,GRN,0.1,"pop"),Y("NE İÇİN TUTUYORUM?",1060,330,80,W_,0.5),O("kalkan",780,600,1.1,1.0),Y("KORUNMAK",780,690,45,W_,1.4),O("grafik_yukari",1300,600,1.0,1.8,dg=None),Y("KAZANMAK",1300,690,45,W_,2.2)),"kapak_bg",0.55),
 IMG("İki Birikimimin ne kadarı",C(Y("2",360,420,260,BLU,0.1,"pop"),Y("NE KADARI ALTINDA?",1060,330,80,W_,0.5),O("pasta",1060,600,1.2,1.0),Y("HEPSİ TEK YERDE Mİ?",1500,640,50,RED,2.2)),"kapak_bg",0.55),
 IMG("Üç Bu parayı ne",C(Y("3",360,420,260,GOLD,0.1,"pop"),Y("NE ZAMAN KULLANACAĞIM?",1060,330,80,W_,0.5),O("takvim",880,600,1.2,1.0),O("saat",1240,600,1.2,1.6)),"kapak_bg",0.55),
 IMG("Dört Alış ve satış",C(Y("4",360,420,260,RED,0.1,"pop"),Y("ALIŞ-SATIŞ FARKI",1060,330,80,W_,0.5),O("terazi",1060,590,1.3,1.0)),"kapak_bg",0.55),
 IMG("Beş Planım var mı",C(Y("5",360,420,260,GRN,0.1,"pop"),Y("PLANIM VAR MI?",1060,330,80,W_,0.5),O("belge",880,600,1.2,1.0),O("tik",1240,600,1.0,1.6)),"kapak_bg",0.55),
 IMG("yoksa sadece haberleri",C(O("kisi",560,440,1.5,0.1,duygu="dusunceli"),O("telefon",1280,430,1.6,0.6),Y("SADECE HABER Mİ?",960,700,80,GOLD,1.0)),"kapak_bg",0.55)],
 "Kendine soracağın 5 soru")

# 10 KAPANIS
SEC("10 · KAPANIŞ",[
 "Toparlayalım.",
 "Altın Ocak'ta aşırı ısındı, sonra faiz, güçlü dolar ve enflasyon korkusuyla düştü. Gram altın, dolar sayesinde yıl başında kaldı ama enflasyon kadar kazandırmadı. Merkez bankaları alıyor, küçük yatırımcı temkinli. Gramda 6 bin lira kritik çizgi. Bankalar 2027 için yukarı yönlü ama temkinli, ve bu yıl onlar da yanıldı.",
 "Peki bütün bunlar sana ne anlatıyor? Sana şunu yap demeden genel bir çerçeve çizeyim.",
 "Altını olanlar: Önce altının ne için durduğunu hatırla. Hedefin uzaksa kısa vadeli dalgalanma seni korkutmasın. Hedefin yakınsa, paranın bir kısmını güvene almayı düşünebilirsin.",
 "Almayı düşünenler: Tek seferde değil, parça parça düşün. Önce acil durum birikimin, sonra altın.",
 "Herkes için: Panikle satma. Çok düştü, artık yükselir diye hepsini tek seferde alma. Borç alıp altın alma. Kısa vadede kullanacağın parayı altına koyma. Bir bankanın tek rakamına kilitlenme.",
 "Ocak'ta herkes açgözlüydü, altın uçuyor diyordu. Bugün herkes korkuyor, daha çok düşer mi diye soruyor. Dünyanın en ünlü yatırımcılarından Warren Buffett bu hâli bir cümleyle özetlemişti:",
 "Başkaları açgözlü olduğunda korkulu, başkaları korktuğunda açgözlü ol."],[
 VID(None,C(O("altin",960,400,1.9,0.1),Y("TOPARLAYALIM",960,690,110,GOLD,0.7)),GOLDV,"sikke_kulce"),
 GR("Altın Ocak'ta aşırı",(0,1),GX+("bugun",),(),None),
 VID("Merkez bankaları alıyor",C(O("banka",560,430,1.5,0.1),A(760,430,1060,430,0.6,18,GRN),O("altin",1250,430,1.4,0.9),Y("6.000 KRİTİK ÇİZGİ",960,660,52,GOLD,1.6)),GOLDV,"merkez_kasa"),
 IMG("Peki bütün bunlar sana",C(O("kisi",560,440,1.6,0.1,duygu="dusunceli"),O("konusma",1260,340,1.5,0.7,metin="BANA NE ANLATIYOR?")),"sikke_kulce"),
 VID("Altını olanlar Önce",C(O("kisi",420,440,1.3,0.1,duygu="normal"),Y("ALTINI OLANLAR",420,650,52,GOLD,0.3),O("hedef",960,430,1.4,0.9),Y("AMACINI HATIRLA",960,690,50,W_,1.2),O("takvim",1500,430,1.3,1.6)),GOLDV,"sikke_kulce"),
 VID("Almayı düşünenler Tek",C(O("altin",640,430,1.0,0.1),O("altin",900,430,1.0,0.5),O("altin",1160,430,1.0,0.9),Y("PARÇA PARÇA",960,650,80,GOLD,1.2),Y("ÖNCE ACİL DURUM BİRİKİMİ",960,720,45,W_,1.8)),COINV,"sikke_kulce"),
 VID("Herkes için Panikle",C(O("carpi",480,430,1.3,0.1),Y("PANİK SATIŞ",480,650,55,RED,0.4),O("carpi",960,430,1.3,0.9),Y("HEPSİNİ TEK SEFERDE",960,650,45,RED,1.0),O("carpi",1440,430,1.3,1.5),Y("BORÇLA ALMAK",1440,650,50,RED,2.0)),BORSA,"fed_dusus"),
 VID("Kısa vadede kullanacağın parayı",C(O("saat",560,430,1.5,0.1),O("carpi",560,430,1.0,0.8),O("banka",1260,430,1.5,1.2),O("carpi",1260,430,1.0,2.0),Y("TEK RAKAMA KİLİTLENME",960,690,65,RED,2.4)),GOLDV,"sikke_kulce"),
 VID("Ocak'ta herkes açgözlüydü",C(O("kisi",560,440,1.5,0.1,duygu="mutlu"),O("konusma",1260,340,1.5,0.6,metin="ALTIN UÇUYOR!"),T("OCAK: AÇGÖZLÜ",960,660,GRN,1.2,1.2)),COINV,"sikke_kulce"),
 VID("Bugün herkes korkuyor",C(O("kisi",560,440,1.5,0.1,duygu="korkmus"),O("konusma",1260,340,1.5,0.6,metin="DAHA ÇOK DÜŞER Mİ?"),T("BUGÜN: KORKU",960,660,RED,1.2,1.3)),BORSA,"fed_dusus"),
 S("Dünyanın en ünlü yatırımcılarından",C(Y("WARREN BUFFETT",1130,330,100,GOLD,0.4,"pop"),Y("BU HÂLİ BİR CÜMLEYLE ÖZETLEMİŞTİ",1130,480,50,W_,1.4)),GOLDV,g="sikke_kulce",karart=0.5,kart={"g":"buffett","yuk":520,"yan":"sol","x":420,"y":470}),
 S("Başkaları açgözlü olduğunda",C(Y("BAŞKALARI AÇGÖZLÜ",1130,300,100,W_,0.2),Y("OLDUĞUNDA KORKULU,",1130,420,100,RED,1.5),Y("BAŞKALARI KORKTUĞUNDA",1130,540,100,W_,2.7),Y("AÇGÖZLÜ OL.",1130,660,110,GRN,4.1,"pop")),GOLDV,g="sikke_kulce",karart=0.55,kart={"g":"buffett","yuk":520,"yan":"sol","x":420,"y":470})],
 "Son")

plan={"id":"altin","kanal":"finans","foto_on":"altin_","foto_zoom":0.05,
 "baslik":"Altını Olan Mutlaka İzlesin! Altında Son Durum Ne? 2027'de Altın Ne Olacak?",
 "aciklama":"Altın Ocak'ta rekor kırdı, sonra düştü. Peki bugün neredeyiz? Gram altın ve ons altın bu yıl neler yaşadı, Dünya Altın Konseyi verileri ne söylüyor, büyük bankalar 2027 için ne bekliyor, grafik ne anlatıyor ve hangi durumda alım ya da satım mantıklı olabilir? Ev ya da araba için altın biriktirenler için de bir bölüm var.\n\nBu video yatırım tavsiyesi değildir. Fiyatlar 11 Aralık 2026 Cuma kapanışına göredir; tahminler garanti değildir. Grafik: günlük kapanış verisi (ons altın x dolar/lira kuru ÷ 31,1035), Yahoo Finance. Kaynaklar: Dünya Altın Konseyi, TÜİK, TCMB Piyasa Katılımcıları Anketi, Goldman Sachs, UBS, JPMorgan, Bank of America, Wells Fargo tahminleri. Görsellerin bir kısmı yapay zekâ ile üretilmiştir.",
 "etiketler":["altın","gram altın","ons altın","2027 altın tahmini","altın yorum","altın düştü mü","altın alınır mı","altın analiz","altın fiyatları","fed faiz","enflasyon","altın grafiği"],
 "muzik":"merak","sahne_bosluk":0.3,"cumle_bosluk":0.16,"soru_bosluk":0.08,"whoosh":0.0,"etiket_goster":False,"ilerleme_cubugu":False,"ses_kilit":False,"outro_sn":8,"abone":False,
 "kapak":"kapak_aday/uzun_altin_kapak.jpg","sahneler":sahneler}
plan["yorum"]="Senin altınla hikâyen ne? Ne zaman aldın, hâlâ tutuyor musun? Yorumlarda yaz, birlikte bakalım."
json.dump(plan,open("/home/claude/mgo-robot/uzun_altin.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(sahneler),sum(len(s["plan"]) for s in sahneler),sum(len(" ".join(s["satirlar"]).split()) for s in sahneler),"kelime")
