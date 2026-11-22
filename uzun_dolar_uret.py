import json,sys
GOLD=[255,196,46]; GRN=[64,160,100]; RED=[226,72,61]; BLU=[96,140,230]; MOR=[150,110,220]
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

OBJ_SKIP={"yazi","sayi","ok","cizgi","etiket"}
YUST,YALT=140,720
def _dim(e):
    """(yatay yaricap, dikey yaricap, ust, alt) yaklasik piksel"""
    n=e["n"]
    if n=="yazi":
        return len(e.get("metin","x"))*0.42*e["boyut"]/2, 0.55*e["boyut"]
    if n=="sayi":
        return 8*0.42*e["boyut"]/2, 0.55*e["boyut"]
    if n=="etiket":
        b=e.get("b",1); return (len(e.get("metin","x"))*17+70)*b/2*1.0, 64*b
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

W_=[244,241,232]
def HARITA(bolge,vurgu,rotalar,kutu=(150,150,1620,560),bas=0.0):
    return {"n":"harita","kutu":list(kutu),"bolge":bolge,"vurgu":vurgu,"rotalar":rotalar,"bas":bas}
HV_PARA=["dollar bills","money counting"]
HV_BANKA=["bank","dollar"]
def S2(an,cizim,g,hv=None,kr=0.5):
    return S(an,cizim,hv,g=g,karart=kr)
sahneler=[]
# ---- 1 ACILIS
sahneler.append({"etiket":"01 · AÇILIŞ","satirlar":[
 "Dolarını bozdurmadıysan bu video senin için.",
 "Ocak ayında dolar 43 liraydı. Bugün 50 lirayı geçti.",
 "Peki bu iyi bir haber mi? Cevap, sandığından karışık.",
 "Bu videoda doların nereye gittiğini, bankaların ve piyasanın ne beklediğini ve kendine sorman gereken 5 soruyu anlatacağım.",
 "Baştan söyleyeyim: bu video yatırım tavsiyesi değil."],
 "plan":[
  S2(None,C(Y("DOLARI OLAN",960,230,150,W_,0.1,"pop"),Y("İZLESİN!",960,410,190,GOLD,0.5,"pop"),O("para_yagmuru",960,640,1.3,0.8,dg=None)),"kasa",HV_PARA),
  S2("Ocak ayında dolar",C(O("takvim",420,400,1.3,0.1),T("OCAK",420,610,BLU,0.3,1.3),N(0,43,960,400,230," TL",0.5,1.2,W_),O("kisi",1500,430,1.2,1.0,duygu="normal"),Y("DOLAR",960,610,70,GOLD,0.6)),"kasa",HV_PARA),
  S2("Bugün 50 lirayı",C(O("takvim",420,400,1.3,0.1),T("BUGÜN",420,610,GOLD,0.2,1.3),N(43,50,960,400,240," TL",0.4,1.4,GOLD),O("kisi",1500,430,1.3,0.9,duygu="sasirmis"),O("grafik_yukari",1500,620,0.9,1.4,dg=None)),"yukselis"),
  S2("Peki bu iyi",C(O("kisi",620,440,1.6,0.1,duygu="dusunceli"),O("konusma",1280,330,1.5,0.7,metin="İYİ Mİ?")),"telefon"),
  S2("Cevap, sandığından karışık",C(O("terazi",960,400,2.0,0.1),Y("SANDIĞINDAN KARIŞIK",960,690,90,GOLD,0.7)),"doviz"),
  S2("Bu videoda doların",C(O("dunya",420,400,1.5,0.1),Y("NEREYE GİDİYOR",420,640,60,W_,0.4),O("banka",960,400,1.5,0.9),Y("BANKALAR NE DİYOR",960,640,60,W_,1.2),O("soru",1500,400,1.5,1.7,dg="pulse"),Y("5 SORU",1500,640,60,GOLD,2.0)),"dusus"),
  S2("Baştan söyleyeyim",C(O("uyari",960,400,1.8,0.1),Y("YATIRIM TAVSİYESİ DEĞİL",960,690,80,RED,0.7)),"kasa")]})
# ---- 2 BUGUN KAC
sahneler.append({"etiket":"02 · BUGÜN KAÇ?","satirlar":[
 "13 Kasım'da dolar 50 lira 37 kuruştu. Yıl başında 43 lira 3 kuruş.",
 "Yani yaklaşık 7 lira 34 kuruş artış. Yüzde olarak yüzde 17.",
 "Dolarını Ocak'ta alıp tutan biri, liraya çevirince yüzde 17 kazanmış görünüyor."],
 "plan":[
  S2(None,C(O("takvim",460,400,1.3,0.1),T("13 KASIM",460,610,W_,0.3,1.3),N(0,50.37,1180,400,230," TL",0.5,1.8,GOLD,2),O("para",1700,300,0.8,1.0)),"doviz"),
  S2("Yıl başında 43",C(O("takvim",460,400,1.3,0.1),T("YIL BAŞI",460,610,BLU,0.3,1.3),N(0,43.03,1180,400,230," TL",0.5,1.6,W_,2),O("kisi",1700,430,1.2,1.0,duygu="normal")),"doviz"),
  S2("Yani yaklaşık 7 lira",C(O("grafik_yukari",560,420,1.9,0.1,dg=None),T("+7,34 TL",1360,330,GRN,0.8,1.6),O("para_yagmuru",1360,560,1.0,1.0,dg=None)),"yukselis"),
  S2("Yüzde olarak yüzde",C(N(0,17,960,400,330,"%",0.1,1.4,GRN),Y("YIL BAŞINDAN BERİ",960,690,80,W_,0.8)),"yukselis"),
  S2("Dolarını Ocak'ta",C(O("kisi",560,440,1.5,0.1,duygu="mutlu"),O("konusma",1280,330,1.4,0.7,metin="KAZANDIM!"),O("tik",1280,600,1.0,1.4)),"telefon")]})
# ---- 3 ENFLASYON
sahneler.append({"etiket":"03 · KİMSE BUNU SÖYLEMİYOR","satirlar":[
 "Ama aynı dönemde fiyatlar da arttı.",
 "Ekim ayında yıllık enflasyon yüzde 29,8 oldu. Dolar yüzde 17 arttı.",
 "Yani kazanç var gibi görünüyor ama market, kira ve fatura daha hızlı arttı.",
 "Bu, işin ilk sürprizi."],
 "plan":[
  S2(None,C(O("market",460,400,1.5,0.1),O("ev",960,400,1.3,0.6),O("kart",1460,400,1.2,1.1),Y("FİYATLAR DA ARTTI",960,690,90,RED,1.4)),"basim"),
  S2("Ekim ayında yıllık",C(T("ENFLASYON",560,300,RED,0.1,1.6,"sol"),N(0,29.8,560,520,210,"%",0.4,1.5,RED,1),O("grafik_yukari",560,660,0.7,0.9,dg=None)),"basim"),
  S2("Dolar yüzde 17",C(T("DOLAR",1360,300,GOLD,0.1,1.6,"sag"),N(0,17,1360,520,210,"%",0.4,1.4,GOLD)),"basim"),
  S2("Yani kazanç var",C(O("terazi",960,400,2.0,0.1),Y("KAZANÇ VAR GİBİ",960,690,80,GRN,0.7)),"basim"),
  S2("market, kira ve",C(O("market",460,400,1.4,0.1),A(620,400,800,400,0.4,16,RED),O("ev",960,400,1.4,0.9),A(1120,400,1300,400,1.3,16,RED),O("kart",1500,400,1.3,1.7),Y("HEPSİ DAHA HIZLI ARTTI",960,690,70,RED,2.2)),"basim"),
  S2("Bu, işin ilk",C(O("unlem",960,400,1.9,0.1,dg="pulse"),Y("İLK SÜRPRİZ",960,690,110,GOLD,0.7)),"dusus")]})
# ---- 4 MEHMET BEY
sahneler.append({"etiket":"04 · MEHMET BEY ÖRNEĞİ","satirlar":[
 "Mehmet Bey, 45 yaşında bir memur olsun. Bu bir örnektir.",
 "Ocak'ta 100 bin lirasını dolara çevirdi. Yaklaşık 2 bin 320 dolar etti.",
 "Bugün o dolar yaklaşık 117 bin lira. Yüzde 17 kazanç.",
 "Ama ev sahibi kirayı artırdı, market fişi büyüdü.",
 "Mehmet Bey'in sorusu şu: Kazandım mı, yoksa sadece yerimde mi saydım?"],
 "plan":[
  S2(None,C(O("kisi",600,440,1.7,0.1,duygu="normal"),Y("MEHMET BEY",1330,360,110,GOLD,0.6),Y("45 YAŞ · MEMUR",1330,500,70,W_,1.2),T("ÖRNEKTİR",1330,630,BLU,2.2,1.1)),"telefon",HV_PARA),
  S2("Ocak'ta 100 bin",C(O("kisi",420,440,1.3,0.1,duygu="normal"),N(0,100000,960,330,150," TL",0.3,1.4,W_),O("banka",1560,400,1.2,0.5)),"telefon"),
  S2("Yaklaşık 2 bin",C(O("banka",420,420,1.3,0.1),A(600,420,1000,420,0.3,20,GRN),O("para",1250,420,1.3,0.9),N(0,2320,1600,420,140," $",1.0,1.3,GRN)),"telefon"),
  S2("Bugün o dolar",C(N(0,117000,960,400,240," TL",0.1,1.6,GRN),O("kisi",420,640,1.0,0.8,duygu="mutlu"),O("para_yagmuru",1500,560,1.0,0.6,dg=None)),"kasa"),
  S2("Yüzde 17 kazanç",C(O("grafik_yukari",560,420,1.8,0.1,dg=None),N(0,17,1360,420,300,"%",0.5,1.3,GRN)),"yukselis"),
  S2("Ama ev sahibi",C(O("kisi",420,440,1.3,0.1,duygu="uzgun"),O("ev",1000,420,1.5,0.6),O("konusma",1500,300,1.3,1.1,metin="KİRA ↑"),Y("KİRA ARTTI",1000,660,70,RED,1.4)),"basim"),
  S2("market fişi büyüdü",C(O("market",560,420,1.6,0.1),O("belge",1250,420,1.5,0.7),Y("FİŞ BÜYÜDÜ",1250,660,80,RED,1.2)),"basim"),
  S2("Mehmet Bey'in sorusu",C(O("kisi",560,440,1.6,0.1,duygu="dusunceli"),O("soru",1280,400,1.8,0.7,dg="pulse"),Y("KAZANDIM MI?",960,700,100,GOLD,1.3)),"telefon"),
  S2("yoksa sadece yerimde",C(O("terazi",960,400,2.0,0.1),Y("YERİMDE Mİ SAYDIM?",960,690,90,GOLD,0.6)),"doviz")]})
# ---- 5 DORT GUC
sahneler.append({"etiket":"05 · DOLARI ETKİLEYEN GÜÇLER","satirlar":[
 "Dolar kuru tek bir şeyle oynamaz.",
 "Ben dört şeye bakıyorum. Birincisi faiz. İkincisi enflasyon. Üçüncüsü piyasanın beklentisi. Dördüncüsü senin kendi planın.",
 "Sırayla gidelim."],
 "plan":[
  S2(None,C(O("dunya",560,400,1.9,0.1),O("para_yagmuru",1360,420,1.4,0.6,dg=None),Y("TEK ŞEYLE OYNAMAZ",960,690,90,GOLD,0.9)),"basim"),
  S2("Birincisi faiz",C(O("banka",960,400,1.9,0.1),T("1 · FAİZ",960,640,BLU,0.4,1.6)),"basim"),
  S2("İkincisi enflasyon",C(O("market",960,400,1.9,0.1),T("2 · ENFLASYON",960,640,RED,0.4,1.6)),"basim"),
  S2("Üçüncüsü piyasanın beklentisi",C(O("buyutec",960,400,1.9,0.1),T("3 · BEKLENTİ",960,640,GOLD,0.4,1.6)),"basim"),
  S2("Dördüncüsü senin kendi",C(O("kisi",960,440,1.9,0.1,duygu="mutlu"),T("4 · SENİN PLANIN",960,660,GRN,0.4,1.6)),"basim"),
  S2("Sırayla gidelim",C(O("hedef",960,400,1.7,0.1),Y("SIRAYLA",960,690,110,GOLD,0.6)),"kasa")]})
# ---- 6 FAIZ
sahneler.append({"etiket":"06 · FAİZ","satirlar":[
 "Merkez Bankası politika faizi şu an yüzde 36.",
 "Ekimde 100 puan indirdi, faiz 37'den 36'ya düştü.",
 "Enflasyon yüzde 29,8 olduğuna göre faiz, enflasyonun yaklaşık 6 puan üstünde.",
 "Bu, lirada tutanı ödüllendiriyor.",
 "Faiz düştükçe liranın cazibesi azalır. Kimi insan o zaman dolara yönelir.",
 "Bu yüzden faiz kararlarını izlemek önemli."],
 "plan":[
  S2(None,C(O("banka",560,400,1.9,0.1),T("POLİTİKA FAİZİ",1330,320,BLU,0.5,1.5),N(0,36,1330,520,230,"%",0.9,1.3,BLU)),"kasa",HV_BANKA),
  S2("Ekimde 100 puan",C(O("takvim",420,400,1.3,0.1),T("EKİM",420,610,W_,0.3,1.2),N(0,37,960,400,230,"%",0.4,1.0,W_),A(1130,400,1380,400,0.9,18,RED),N(0,36,1640,400,230,"%",1.2,1.0,GOLD)),"kasa"),
  S2("Enflasyon yüzde 29,8",C(T("FAİZ 36",520,330,BLU,0.1,1.6,"sol"),O("terazi",960,430,1.6,0.5),T("ENFLASYON 29,8",1400,330,RED,0.8,1.6,"sag")),"basim"),
  S2("faiz, enflasyonun yaklaşık",C(Y("FARK ≈ 6 PUAN",960,400,170,GOLD,0.1,"pop"),O("grafik_yukari",960,620,0.8,0.7,dg=None)),"yukselis"),
  S2("Bu, lirada tutanı",C(O("kasa",560,420,1.7,0.1),O("kisi",1360,440,1.4,0.6,duygu="mutlu"),O("para_yagmuru",960,560,1.0,1.0,dg=None),Y("LİRADA TUTANA ÖDÜL",960,700,80,GRN,1.2)),"kasa"),
  S2("Faiz düştükçe liranın",C(O("grafik_asagi",460,420,1.6,0.1,dg=None),Y("FAİZ ↓",460,660,90,BLU,0.5),A(680,420,1000,420,0.9,18,GOLD),O("kisi",1240,440,1.4,1.3,duygu="dusunceli"),O("konusma",1640,330,1.2,1.9,metin="DOLAR?")),"dusus"),
  S2("Bu yüzden faiz",C(O("takvim",560,420,1.6,0.1),O("banka",1360,420,1.6,0.6),Y("FAİZ KARARLARINI İZLE",960,700,80,GOLD,1.0)),"kasa")]})
# ---- 7 ENFLASYON
sahneler.append({"etiket":"07 · ENFLASYON","satirlar":[
 "Merkez Bankası yıl sonu enflasyon tahminini yüzde 29,5 olarak açıkladı.",
 "2027 için tahmini yüzde 21. Ara hedef ise yüzde 24'tü.",
 "Yani hedefin biraz uzağındayız.",
 "Enflasyon yüksek kaldıkça lira değer kaybetmeye devam eder. Bu, dolara talebi artırır."],
 "plan":[
  S2(None,C(O("banka",460,400,1.6,0.1),T("YIL SONU TAHMİNİ",1300,320,RED,0.6,1.4),N(0,29.5,1300,520,240,"%",1.0,1.5,RED,1)),"basim"),
  S2("2027 için tahmini",C(T("2027 TAHMİNİ",520,320,GRN,0.1,1.5,"sol"),N(0,21,520,520,230,"%",0.4,1.3,GRN),O("takvim",520,680,0.7,0.8)),"basim"),
  S2("Ara hedef ise",C(T("ARA HEDEF",1400,320,BLU,0.1,1.5,"sag"),N(0,24,1400,520,230,"%",0.4,1.3,BLU),O("hedef",1400,690,0.7,0.9)),"basim"),
  S2("Yani hedefin biraz",C(O("hedef",760,400,1.8,0.1),O("ok_yok",0,0,0,0) if False else A(960,400,1300,400,0.7,18,RED),O("kisi",1560,440,1.4,1.0,duygu="dusunceli"),Y("BİRAZ UZAKTA",960,690,80,GOLD,1.4)),"basim"),
  S2("lira değer kaybetmeye",C(O("para",460,420,1.5,0.1),A(660,420,980,420,0.6,20,RED),O("grafik_asagi",1260,420,1.5,1.0,dg=None),Y("LİRA ZAYIFLAR",960,690,80,RED,1.1)),"dusus"),
  S2("Bu, dolara talebi",C(O("kalabalik" if False else "kullanici_kalabalik",560,420,1.5,0.1),A(800,420,1100,420,0.6,18,GOLD),O("atm",1380,420,1.6,1.0),Y("DOLARA TALEP ↑",960,700,80,GOLD,1.4)),"yukselis")]})
# ---- 8 ANKET
sahneler.append({"etiket":"08 · MERCEK NOTU: PİYASA NE BEKLİYOR?","satirlar":[
 "Merkez Bankası her ay iş dünyasından ve bankalardan beklenti topluyor.",
 "Kasım anketine göre yıl sonu dolar beklentisi 51 lira 61 kuruş.",
 "12 ay sonrası için beklenti ise 60 lira 77 kuruş. Bugünkü seviyeye göre yaklaşık yüzde 21 fazlası.",
 "Bir ay önce 12 ay sonrası beklentisi 59 lira 26 kuruştu.",
 "Yani beklenti her ay yukarı doğru güncellendi."],
 "plan":[
  S2(None,C(O("buyutec",460,420,1.7,0.1),Y("MERCEK NOTU",1260,330,110,GOLD,0.6),Y("TCMB PİYASA ANKETİ",1260,490,70,W_,1.1)),"yukselis"),
  S2("iş dünyasından ve bankalardan",C(O("banka",560,420,1.5,0.1),O("fabrika",960,420,1.4,0.6),O("kullanici_kalabalik",1400,420,1.3,1.1),Y("BEKLENTİ TOPLUYOR",960,690,80,W_,1.5)),"yukselis"),
  S2("Kasım anketine göre",C(T("YIL SONU BEKLENTİSİ",960,300,BLU,0.1,1.4),N(0,51.61,960,520,240," TL",0.5,1.7,W_,2),O("takvim",360,520,0.9,0.4)),"yukselis"),
  S2("12 ay sonrası için",C(T("12 AY SONRASI",960,300,GOLD,0.1,1.4),N(0,60.77,960,520,240," TL",0.5,1.8,GOLD,2),O("grafik_yukari",1600,500,1.0,1.0,dg=None)),"yukselis"),
  S2("Bugünkü seviyeye göre",C(N(0,21,960,400,300,"%",0.1,1.4,GRN),Y("BUGÜNE GÖRE FAZLA",960,690,80,W_,0.8)),"yukselis"),
  S2("Bir ay önce 12",C(T("GEÇEN AY",560,320,W_,0.1,1.4,"sol"),N(0,59.26,560,520,170," TL",0.4,1.3,W_,2),T("BU AY",1360,320,GOLD,1.0,1.4,"sag"),N(0,60.77,1360,520,170," TL",1.2,1.3,GOLD,2)),"yukselis"),
  S2("Yani beklenti her ay",C(O("grafik_yukari",960,400,2.0,0.1,dg=None),Y("HER AY YUKARI GÜNCELLENDİ",960,690,70,GOLD,0.7)),"yukselis")]})
# ---- 9 TAHMIN
sahneler.append({"etiket":"09 · AMA DİKKAT: BU BİR TAHMİN","satirlar":[
 "Ama dikkat: bu bir tahmin.",
 "Anket garanti değildir. Beklentiler her ay değişiyor. Geçen ay 59 diyenler bu ay 60 diyor.",
 "Tahminler çoğu zaman yanılır.",
 "O yüzden rakamı bilmek önemli, ama ona kilitlenmek tehlikeli."],
 "plan":[
  S2(None,C(O("uyari",960,400,2.0,0.1),Y("BU BİR TAHMİN",960,690,110,RED,0.7)),"dusus"),
  S2("Anket garanti değildir",C(O("belge",560,420,1.6,0.1),O("carpi",560,420,0.9,0.7),Y("GARANTİ DEĞİL",560,660,80,RED,0.6)),"dusus"),
  S2("Beklentiler her ay",C(O("takvim",460,420,1.4,0.1),A(660,420,960,420,0.5,16,GOLD),O("takvim",1160,420,1.4,0.9),Y("HER AY DEĞİŞİYOR",810,660,80,W_,1.3)),"dusus"),
  S2("Geçen ay 59",C(O("kisi",560,440,1.5,0.1,duygu="normal"),O("konusma",1000,330,1.3,0.5,metin="59"),O("kisi",1400,440,1.5,1.2,duygu="normal",ters=True),O("konusma",1740,330,1.3,1.6,metin="60")),"dusus"),
  S2("Tahminler çoğu zaman",C(O("hedef",760,400,1.8,0.1),O("carpi",760,400,1.0,0.6),Y("ÇOĞU ZAMAN ŞAŞAR",960,690,90,RED,1.0),O("kisi",1480,440,1.5,1.4,duygu="sasirmis")),"dusus"),
  S2("O yüzden rakamı",C(O("kilit",960,400,1.9,0.1,dg=None),Y("RAKAMA KİLİTLENME",960,690,90,GOLD,0.7)),"dusus")]})
# ---- 10 DOLAR MI ENFLASYON MU
sahneler.append({"etiket":"10 · MERCEK NOTU: DOLAR MI, ENFLASYON MU?","satirlar":[
 "Yıl başından beri dolar yüzde 17 arttı. Yıllık enflasyon yüzde 29,8.",
 "Bu iki rakam bize şunu gösteriyor: dolar tutmak, bu dönemde fiyat artışını tam karşılamamış görünüyor.",
 "Dolar yükselince herkes kazanıyor gibi hissediyor. Rakam ise biraz daha sert bir gerçek anlatıyor."],
 "plan":[
  S2(None,C(O("buyutec",460,420,1.7,0.1),Y("MERCEK NOTU",1260,330,110,GOLD,0.6),Y("DOLAR MI, ENFLASYON MU?",1260,490,60,W_,1.1)),"doviz"),
  S2("Yıl başından beri dolar",C(T("DOLAR",560,320,GOLD,0.1,1.5,"sol"),N(0,17,560,520,230,"%",0.4,1.3,GOLD),O("para",560,690,0.8,0.8)),"doviz"),
  S2("Yıllık enflasyon yüzde",C(T("ENFLASYON",1360,320,RED,0.1,1.5,"sag"),N(0,29.8,1360,520,230,"%",0.4,1.4,RED,1),O("market",1360,690,0.8,0.8)),"doviz"),
  S2("Bu iki rakam",C(O("terazi",960,400,2.0,0.1),Y("DOLAR %17  ·  ENFLASYON %29,8",960,690,70,GOLD,0.8)),"doviz"),
  S2("dolar tutmak, bu dönemde",C(O("kasa",560,420,1.6,0.1),A(760,420,1060,420,0.5,18,RED),O("market",1300,420,1.6,0.9),Y("TAM KARŞILAMAMIŞ GÖRÜNÜYOR",960,690,65,RED,1.4)),"doviz"),
  S2("Dolar yükselince herkes",C(O("kisi",560,440,1.6,0.1,duygu="mutlu"),O("konusma",1280,330,1.4,0.6,metin="KAZANIYORUM"),O("para_yagmuru",1560,560,0.9,0.8,dg=None)),"yukselis"),
  S2("Rakam ise biraz",C(O("kisi",560,440,1.6,0.1,duygu="sasirmis"),O("unlem",1280,400,1.5,0.6,dg="pulse"),Y("RAKAM DAHA SERT",1280,660,80,RED,1.0)),"doviz")]})
# ---- 11 RISK
sahneler.append({"etiket":"11 · DOLARIN RİSKİ","satirlar":[
 "Dolar hep yükselir diye bir kural yok.",
 "Kur bazen yatay gider, bazen sıçrar.",
 "Faiz düşerse ya da dünyada bir şey olursa hareket değişebilir.",
 "Dolarda tutmanın bir faiz getirisi de yok. Para elinde dururken sadece kura bakıyorsun."],
 "plan":[
  S2(None,C(O("grafik_yukari",560,420,1.7,0.1,dg=None),O("carpi",560,420,0.9,0.8),Y("HEP YÜKSELİR DİYE KURAL YOK",960,690,70,RED,1.0),O("grafik_asagi",1360,420,1.7,1.5,dg=None)),"dusus"),
  S2("Kur bazen yatay",C(Y("YATAY",560,400,130,BLU,0.1,"sol"),A(400,520,720,520,0.4,16,BLU)),"dusus"),
  S2("bazen sıçrar",C(Y("SIÇRAR",1360,400,130,GOLD,0.1,"sag"),O("roket",1360,600,1.2,0.5)),"yukselis"),
  S2("Faiz düşerse ya da",C(O("banka",460,420,1.5,0.1),O("grafik_asagi",460,640,0.7,0.5,dg=None),A(660,420,1000,420,0.7,18,GOLD),O("dunya",1300,420,1.5,1.2),Y("YA DA DÜNYADA BİR ŞEY",960,700,65,W_,1.6)),"dusus"),
  S2("hareket değişebilir",C(O("grafik_yukari",660,420,1.6,0.1,dg=None),O("grafik_asagi",1260,420,1.6,0.6,dg=None),Y("YÖN DEĞİŞEBİLİR",960,690,80,GOLD,0.8)),"dusus"),
  S2("Dolarda tutmanın bir",C(O("kasa",560,420,1.7,0.1),O("carpi",1300,420,1.3,0.8),Y("FAİZ GETİRİSİ YOK",1300,660,80,RED,1.1)),"kasa"),
  S2("Para elinde dururken",C(O("kisi",560,440,1.5,0.1,duygu="dusunceli"),O("grafik",1300,420,1.5,0.7),Y("SADECE KURA BAKIYORSUN",960,700,70,GOLD,1.2)),"kasa")]})
# ---- 12 BES SORU
sahneler.append({"etiket":"12 · KENDİNE SORACAĞIN 5 SORU","satirlar":[
 "Sana al ya da sat demeyeceğim. Ama kendine şu 5 soruyu sor.",
 "Bir: Doları ne için tutuyorum? Korunmak için mi, kazanmak için mi?",
 "İki: Birikimimin ne kadarı dolarda? Hepsi tek yerde mi?",
 "Üç: Bu parayı ne zaman kullanacağım? Birkaç ay sonra mı, yıllar sonra mı?",
 "Dört: Alış ve satış arasındaki farkı hesapladım mı?",
 "Beş: Plan yaptım mı, yoksa sadece haberleri mi izliyorum?"],
 "plan":[
  S2(None,C(O("soru",960,380,2.0,0.1,dg="pulse"),Y("5 SORU",960,690,150,GOLD,0.6,"pop")),"kasa"),
  S2("Bir: Doları ne",C(T("1",360,420,GRN,0.1,1.6),Y("NE İÇİN TUTUYORUM?",1000,330,80,W_,0.5),O("kalkan",760,600,1.1,1.0),O("grafik_yukari",1240,600,1.0,1.6,dg=None)),"kasa"),
  S2("İki: Birikimimin ne",C(T("2",360,420,BLU,0.1,1.6),Y("NE KADARI DOLARDA?",1000,330,80,W_,0.5),O("pasta",1000,600,1.2,1.0)),"telefon"),
  S2("Hepsi tek yerde",C(O("kasa",760,420,1.5,0.1),O("uyari",1260,420,1.3,0.6),Y("HEPSİ TEK YERDE Mİ?",1000,690,80,RED,1.0)),"kasa"),
  S2("Üç: Bu parayı ne",C(T("3",360,420,GOLD,0.1,1.6),Y("NE ZAMAN KULLANACAĞIM?",1000,330,80,W_,0.5),O("takvim",800,600,1.2,1.0),O("saat",1200,600,1.2,1.6)),"yukselis"),
  S2("Dört: Alış ve satış",C(T("4",360,420,RED,0.1,1.6),Y("ALIŞ-SATIŞ FARKI",1000,330,80,W_,0.5),O("terazi",1000,580,1.3,1.0)),"doviz",HV_PARA),
  S2("Beş: Plan yaptım",C(T("5",360,420,GRN,0.1,1.6),Y("PLANIM VAR MI?",1000,330,80,W_,0.5),O("belge",800,600,1.2,1.0),O("tik",1200,600,1.0,1.6)),"basim"),
  S2("yoksa sadece haberleri",C(O("kisi",560,440,1.5,0.1,duygu="dusunceli"),O("telefon",1280,420,1.6,0.6),Y("SADECE HABER Mİ?",960,700,80,GOLD,1.0)),"telefon")]})
# ---- 13 TOPARLAYALIM
sahneler.append({"etiket":"13 · TOPARLAYALIM","satirlar":[
 "Toparlayalım.",
 "Ocak'ta 43 olan dolar 50'yi geçti. Yüzde 17 arttı ama enflasyon yüzde 29,8.",
 "Piyasa 12 ay sonrası için 60 lira civarı bekliyor, ama tahminler değişiyor.",
 "Faize, enflasyona ve kendi planına bak."],
 "plan":[
  S2(None,C(O("kasa",960,400,1.9,0.1),Y("TOPARLAYALIM",960,690,110,GOLD,0.7)),"kasa"),
  S2("Ocak'ta 43 olan",C(N(0,43,420,400,200,"",0.1,1.0,W_),A(560,400,820,400,0.6,18,GOLD),N(43,50,960,400,200," TL",0.9,1.0,GOLD),O("para_yagmuru",1560,460,1.2,1.0,dg=None)),"yukselis"),
  S2("Yüzde 17 arttı ama",C(T("DOLAR %17",560,330,GOLD,0.1,1.6,"sol"),T("ENFLASYON %29,8",1360,330,RED,0.8,1.6,"sag"),O("terazi",960,560,1.3,1.3)),"doviz"),
  S2("Piyasa 12 ay",C(N(0,60.77,960,400,240," TL",0.1,1.8,GOLD,2),Y("12 AY SONRASI BEKLENTİ",960,690,70,W_,1.0)),"yukselis"),
  S2("ama tahminler değişiyor",C(O("takvim",960,400,1.8,0.1),Y("TAHMİNLER DEĞİŞİYOR",960,690,80,RED,0.7)),"dusus"),
  S2("Faize, enflasyona ve",C(O("banka",420,420,1.5,0.1),T("FAİZ",420,650,BLU,0.4,1.3),O("market",960,420,1.5,0.7),T("ENFLASYON",960,650,RED,1.0,1.3),O("kisi",1500,440,1.5,1.3,duygu="mutlu"),T("PLANIN",1500,670,GRN,1.6,1.3)),"kasa")]})
# ---- 14 KAPANIS
sahneler.append({"etiket":"14 · SON","satirlar":[
 "Senin dolarla hikâyen ne?",
 "Ne zaman aldın, hâlâ tutuyor musun?",
 "Yorumlarda yaz. Görüşmek üzere."],
 "plan":[
  S2(None,C(O("kisi",620,440,1.7,0.1,duygu="dusunceli"),O("konusma",1280,330,1.6,0.7,metin="DOLAR?"),Y("SENİN DOLARLA HİKÂYEN NE?",960,700,70,GOLD,1.0)),"telefon"),
  S2("Ne zaman aldın",C(O("takvim",560,420,1.6,0.1),O("kasa",1360,420,1.6,0.7),Y("NE ZAMAN ALDIN? HÂLÂ TUTUYOR MUSUN?",960,700,60,W_,1.0)),"kasa"),
  S2("Yorumlarda yaz",C(O("telefon",960,400,1.9,0.1),Y("YORUMLARDA YAZ",960,690,110,GOLD,0.6)),"yukselis")]})

plan={"id":"dolar","kanal":"finans","foto_on":"dolar_",
 "baslik":"Dolarını Bozdurmayanlar İzlesin! 2027'de Kur Ne Olacak?",
 "aciklama":"Dolar Ocak'ta 43 liraydı, Kasım'da 50 lirayı geçti. Peki dolar tutmak enflasyonu yendi mi? Merkez Bankası anketine göre piyasa 12 ay sonrası için ne bekliyor? Faiz, enflasyon ve beklentiler tek videoda, kendine sorman gereken 5 soruyla.\n\nBu video yatırım tavsiyesi değildir. Rakamlar belirtilen tarihlere aittir; tahminler garanti değildir. Mehmet Bey örneği kurgusaldır. Videodaki görsellerin bir kısmı yapay zekâ ile üretilmiştir.\n\nKaynaklar:\n- TCMB Piyasa Katılımcıları Anketi, 13 Kasım 2026\n- Dolar/TL kuru, Bloomberg HT, 13 Kasım 2026 (yıl başı 43,03; 50,37)\n- TCMB enflasyon tahmini ve politika faizi, Kasım 2026",
 "etiketler":["dolar","dolar kuru","dolar tl","2027 dolar tahmini","enflasyon","faiz","döviz","dolar yorum","tcmb","piyasa beklentisi"],
 "muzik":"merak","sahne_bosluk":0.3,"cumle_bosluk":0.16,"soru_bosluk":0.08,"whoosh":0.0,"etiket_goster":False,"ilerleme_cubugu":False,"ses_kilit":True,"outro_sn":8,"abone":False,"kapak":"kapak_aday/uzun_dolar_kapak.jpg","sahneler":sahneler}
_AD=["Açılış","Bugün kaç?","Kimse bunu söylemiyor","Mehmet Bey örneği","Doları etkileyen güçler","Faiz","Enflasyon","Piyasa ne bekliyor?","Bu bir tahmin","Dolar mı, enflasyon mu?","Doların riski","Kendine soracağın 5 soru","Toparlayalım","Son"]
for _s,_a in zip(sahneler,_AD): _s["bolum"]=_a
plan["yorum"]="Senin dolarla hikâyen ne? Ne zaman aldın, hâlâ tutuyor musun? Yaz, birlikte bakalım."
json.dump(plan,open("/home/claude/mgo-robot/uzun_dolar.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(sahneler),sum(len(s["plan"]) for s in sahneler),sum(len(" ".join(s["satirlar"])) for s in sahneler))
