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

sahneler=[]
W_=[244,241,232]
# ---- 1 ACILIS
sahneler.append({"etiket":"01 · AÇILIŞ","satirlar":[
 "Dolarını bozdurmadıysan bu video senin için.",
 "Ocak ayında dolar 43 liraydı. Bugün 50 lirayı geçti.",
 "Peki bu iyi bir haber mi? Cevap, sandığından karışık.",
 "Bu videoda doların nereye gittiğini, bankaların ve piyasanın ne beklediğini ve kendine sorman gereken 5 soruyu anlatacağım.",
 "Baştan söyleyeyim: bu video yatırım tavsiyesi değil."],
 "plan":[
  S(None,C(Y("DOLARI OLAN",960,250,140,W_,0.1,"pop"),Y("İZLESİN!",960,430,170,GOLD,0.5,"pop"),O("para",960,620,1.0,0.9))),
  S("Ocak ayında dolar",C(T("OCAK",560,330,BLU,0.1,1.6,"sol"),N(0,43,560,520,170," TL",0.3,1.2,W_),T("BUGÜN",1360,330,GOLD,0.9,1.6,"sag"),N(0,50,1360,520,170," TL",1.1,1.2,GOLD))),
  S("Peki bu iyi",C(O("soru",960,400,1.8,0.1,dg="pulse"),Y("İYİ Mİ?",960,680,110,GOLD,0.6))),
  S("Bu videoda doların",C(T("1",420,400,GRN,0.1,1.5),T("2",960,400,BLU,0.7,1.5),T("3",1500,400,GOLD,1.3,1.5),Y("DOLAR · BEKLENTİ · 5 SORU",960,650,70,W_,1.8))),
  S("Baştan söyleyeyim",C(O("uyari",960,400,1.7,0.1),Y("YATIRIM TAVSİYESİ DEĞİL",960,690,80,RED,0.7)))]})
# ---- 2 BUGUN KAC
sahneler.append({"etiket":"02 · BUGÜN KAÇ?","satirlar":[
 "13 Kasım'da dolar 50 lira 37 kuruştu. Yıl başında 43 lira 3 kuruş.",
 "Yani yaklaşık 7 lira 34 kuruş artış. Yüzde olarak yüzde 17.",
 "Dolarını Ocak'ta alıp tutan biri, liraya çevirince yüzde 17 kazanmış görünüyor."],
 "plan":[
  S(None,C(Y("13 KASIM",960,230,90,W_,0.1),N(0,50.37,960,470,230," TL",0.4,1.6,GOLD,2),Y("YIL BAŞI: 43,03 TL",960,690,80,BLU,1.5))),
  S("Yani yaklaşık 7 lira",C(O("grafik_yukari",560,420,1.7,0.1,dg=None),N(0,17,1360,420,260,"%",0.6,1.4,GRN),Y("YIL BAŞINDAN BERİ",960,700,70,W_,1.2))),
  S("Dolarını Ocak'ta",C(O("kisi",560,440,1.4,0.1,duygu="mutlu"),O("tik",1300,420,1.2,0.7),Y("%17 KAZANÇ GİBİ",1300,640,80,GRN,1.1)))]})
# ---- 3 ENFLASYON
sahneler.append({"etiket":"03 · KİMSE BUNU SÖYLEMİYOR","satirlar":[
 "Ama aynı dönemde fiyatlar da arttı.",
 "Ekim ayında yıllık enflasyon yüzde 29,8 oldu. Dolar yüzde 17 arttı.",
 "Yani kazanç var gibi görünüyor ama market, kira ve fatura daha hızlı arttı.",
 "Bu, işin ilk sürprizi."],
 "plan":[
  S(None,C(O("market",560,420,1.5,0.1),O("ev",1000,420,1.3,0.6),O("kart",1400,420,1.2,1.1),Y("FİYATLAR DA ARTTI",960,690,90,RED,1.3))),
  S("Ekim ayında yıllık",C(T("ENFLASYON",560,330,RED,0.1,1.5,"sol"),N(0,29.8,560,540,200,"%",0.4,1.4,RED,1),T("DOLAR",1360,330,GOLD,1.0,1.5,"sag"),N(0,17,1360,540,200,"%",1.2,1.4,GOLD))),
  S("Yani kazanç var gibi",C(O("terazi",960,400,1.8,0.1),Y("MARKET · KİRA · FATURA",960,690,80,W_,0.8))),
  S("Bu, işin ilk",C(O("unlem",960,400,1.7,0.1,dg="pulse"),Y("İLK SÜRPRİZ",960,690,110,GOLD,0.7)))]})
# ---- 4 MEHMET BEY
sahneler.append({"etiket":"04 · MEHMET BEY ÖRNEĞİ","satirlar":[
 "Mehmet Bey, 45 yaşında bir memur olsun. Bu bir örnektir.",
 "Ocak'ta 100 bin lirasını dolara çevirdi. Yaklaşık 2 bin 320 dolar etti.",
 "Bugün o dolar yaklaşık 117 bin lira. Yüzde 17 kazanç.",
 "Ama ev sahibi kirayı artırdı, market fişi büyüdü.",
 "Mehmet Bey'in sorusu şu: Kazandım mı, yoksa sadece yerimde mi saydım?"],
 "plan":[
  S(None,C(O("kisi",620,440,1.5,0.1,duygu="normal"),Y("MEHMET BEY",1300,380,110,GOLD,0.6),Y("45 YAŞ · MEMUR · ÖRNEK",1300,540,60,W_,1.2))),
  S("Ocak'ta 100 bin",C(N(0,100000,560,420,170," TL",0.1,1.4,W_),A(760,420,1060,420,0.8),N(0,2320,1360,420,170," $",1.3,1.4,GRN))),
  S("Bugün o dolar",C(N(0,117000,960,430,230," TL",0.1,1.6,GRN),Y("YÜZDE 17 KAZANÇ",960,690,90,GOLD,1.2))),
  S("Ama ev sahibi",C(O("ev",620,430,1.5,0.1),O("market",1300,430,1.5,0.7),Y("KİRA ↑  MARKET ↑",960,690,80,RED,1.2))),
  S("Mehmet Bey'in sorusu",C(O("kisi",620,440,1.4,0.1,duygu="dusunceli"),O("soru",1300,420,1.7,0.7,dg="pulse"),Y("KAZANDIM MI?",960,700,90,GOLD,1.2)))]})
# ---- 5 DORT GUC
sahneler.append({"etiket":"05 · DOLARI ETKİLEYEN GÜÇLER","satirlar":[
 "Dolar kuru tek bir şeyle oynamaz.",
 "Ben dört şeye bakıyorum. Birincisi faiz. İkincisi enflasyon. Üçüncüsü piyasanın beklentisi. Dördüncüsü senin kendi planın.",
 "Sırayla gidelim."],
 "plan":[
  S(None,C(O("dunya",960,380,1.8,0.1),Y("TEK ŞEYLE OYNAMAZ",960,690,90,GOLD,0.7))),
  S("Ben dört şeye",C(T("FAİZ",420,330,BLU,0.1,1.5,"sol"),T("ENFLASYON",780,330,RED,0.6,1.5,"yukari"),T("BEKLENTİ",1140,330,GOLD,1.1,1.5,"yukari"),T("PLANIN",1500,330,GRN,1.6,1.5,"sag"),Y("4 ŞEY",960,620,140,W_,2.2))),
  S("Sırayla gidelim",C(O("hedef",960,400,1.6,0.1),Y("SIRAYLA",960,690,100,GOLD,0.6)))]})
# ---- 6 FAIZ
sahneler.append({"etiket":"06 · FAİZ","satirlar":[
 "Merkez Bankası politika faizi şu an yüzde 36.",
 "Ekimde 100 puan indirdi, faiz 37'den 36'ya düştü.",
 "Enflasyon yüzde 29,8 olduğuna göre faiz, enflasyonun yaklaşık 6 puan üstünde.",
 "Bu, lirada tutanı ödüllendiriyor.",
 "Faiz düştükçe liranın cazibesi azalır. Kimi insan o zaman dolara yönelir.",
 "Bu yüzden faiz kararlarını izlemek önemli."],
 "plan":[
  S(None,C(O("banka",560,420,1.6,0.1),T("POLİTİKA FAİZİ",1300,360,BLU,0.5,1.4),N(0,36,1300,560,200,"%",0.9,1.2,BLU))),
  S("Ekimde 100 puan",C(N(0,37,560,430,220,"%",0.1,1.0,W_),A(760,430,1060,430,0.6),N(0,36,1360,430,220,"%",1.0,1.0,GOLD),Y("EKİMDE İNDİRİM",960,690,80,W_,1.4))),
  S("Enflasyon yüzde 29,8",C(T("FAİZ 36",560,380,BLU,0.1,1.5,"sol"),T("ENFLASYON 29,8",1360,380,RED,0.8,1.5,"sag"),Y("FARK ≈ 6 PUAN",960,650,100,GOLD,1.6))),
  S("Bu, lirada tutanı",C(O("kasa",960,400,1.6,0.1),Y("LİRADA TUTANA ÖDÜL",960,690,80,GRN,0.7))),
  S("Faiz düştükçe",C(O("grafik_asagi",560,420,1.5,0.1,dg=None),Y("FAİZ ↓",560,660,90,BLU,0.5),A(760,420,1060,420,0.9),O("para",1360,420,1.4,1.3),Y("DOLARA YÖNELİM",1360,660,70,GOLD,1.6))),
  S("Bu yüzden faiz",C(O("takvim",960,400,1.6,0.1),Y("FAİZ KARARLARINI İZLE",960,690,80,GOLD,0.7)))]})
# ---- 7 ENFLASYON
sahneler.append({"etiket":"07 · ENFLASYON","satirlar":[
 "Merkez Bankası yıl sonu enflasyon tahminini yüzde 29,5 olarak açıkladı.",
 "2027 için tahmini yüzde 21. Ara hedef ise yüzde 24'tü.",
 "Yani hedefin biraz uzağındayız.",
 "Enflasyon yüksek kaldıkça lira değer kaybetmeye devam eder. Bu, dolara talebi artırır."],
 "plan":[
  S(None,C(T("YIL SONU TAHMİNİ",960,300,RED,0.1,1.4),N(0,29.5,960,520,240,"%",0.5,1.6,RED,1))),
  S("2027 için tahmini",C(T("2027 TAHMİNİ",560,330,GRN,0.1,1.4,"sol"),N(0,21,560,540,220,"%",0.4,1.3,GRN),T("ARA HEDEF",1360,330,BLU,1.0,1.4,"sag"),N(0,24,1360,540,220,"%",1.2,1.3,BLU))),
  S("Yani hedefin biraz",C(O("hedef",960,400,1.6,0.1),Y("HEDEFİN BİRAZ UZAĞINDA",960,690,80,GOLD,0.7))),
  S("Enflasyon yüksek kaldıkça",C(O("para",560,420,1.4,0.1),A(740,420,1060,420,0.6,18,RED),O("grafik_yukari",1360,420,1.4,1.0,dg=None),Y("LİRA ZAYIFLAR → DOLAR TALEBİ ↑",960,690,70,GOLD,1.5)))]})
# ---- 8 ANKET
sahneler.append({"etiket":"08 · MERCEK NOTU: PİYASA NE BEKLİYOR?","satirlar":[
 "Merkez Bankası her ay iş dünyasından ve bankalardan beklenti topluyor.",
 "Kasım anketine göre yıl sonu dolar beklentisi 51 lira 61 kuruş.",
 "12 ay sonrası için beklenti ise 60 lira 77 kuruş. Bugünkü seviyeye göre yaklaşık yüzde 21 fazlası.",
 "Bir ay önce 12 ay sonrası beklentisi 59 lira 26 kuruştu.",
 "Yani beklenti her ay yukarı doğru güncellendi."],
 "plan":[
  S(None,C(O("buyutec",560,420,1.6,0.1),Y("MERCEK NOTU",1300,380,110,GOLD,0.6),Y("TCMB PİYASA ANKETİ",1300,540,70,W_,1.1))),
  S("Kasım anketine göre",C(T("YIL SONU BEKLENTİSİ",960,300,BLU,0.1,1.4),N(0,51.61,960,520,230," TL",0.5,1.6,W_,2))),
  S("12 ay sonrası için",C(T("12 AY SONRASI",960,300,GOLD,0.1,1.4),N(0,60.77,960,520,230," TL",0.5,1.6,GOLD,2),Y("BUGÜNE GÖRE ≈ %21 FAZLA",960,700,70,W_,1.8))),
  S("Bir ay önce 12 ay",C(T("GEÇEN AY",560,380,W_,0.1,1.3,"sol"),N(0,59.26,560,560,160," TL",0.4,1.2,W_,2),T("BU AY",1360,380,GOLD,1.0,1.3,"sag"),N(0,60.77,1360,560,160," TL",1.2,1.2,GOLD,2))),
  S("Yani beklenti her ay",C(O("grafik_yukari",960,400,1.8,0.1,dg=None),Y("BEKLENTİ YUKARI GÜNCELLENDİ",960,690,70,GOLD,0.7)))]})
# ---- 9 TAHMIN
sahneler.append({"etiket":"09 · AMA DİKKAT: BU BİR TAHMİN","satirlar":[
 "Ama dikkat: bu bir tahmin.",
 "Anket garanti değildir. Beklentiler her ay değişiyor. Geçen ay 59 diyenler bu ay 60 diyor.",
 "Tahminler çoğu zaman yanılır.",
 "O yüzden rakamı bilmek önemli, ama ona kilitlenmek tehlikeli."],
 "plan":[
  S(None,C(O("uyari",960,400,1.8,0.1),Y("BU BİR TAHMİN",960,690,100,RED,0.7))),
  S("Anket garanti",C(O("carpi",560,420,1.3,0.1),Y("GARANTİ DEĞİL",560,650,80,RED,0.5),O("takvim",1360,420,1.3,0.9),Y("HER AY DEĞİŞİYOR",1360,650,80,W_,1.3))),
  S("Tahminler çoğu zaman",C(O("hedef",960,400,1.6,0.1),O("carpi",960,400,0.9,0.7),Y("ÇOĞU ZAMAN ŞAŞAR",960,690,80,RED,1.0))),
  S("O yüzden rakamı",C(O("kilit",960,400,1.6,0.1,dg=None),Y("RAKAMA KİLİTLENME",960,690,90,GOLD,0.7)))]})
# ---- 10 DOLAR MI ENFLASYON MU
sahneler.append({"etiket":"10 · MERCEK NOTU: DOLAR MI, ENFLASYON MU?","satirlar":[
 "Yıl başından beri dolar yüzde 17 arttı. Yıllık enflasyon yüzde 29,8.",
 "Bu iki rakam bize şunu gösteriyor: dolar tutmak, bu dönemde fiyat artışını tam karşılamamış görünüyor.",
 "Dolar yükselince herkes kazanıyor gibi hissediyor. Rakam ise biraz daha sert bir gerçek anlatıyor."],
 "plan":[
  S(None,C(O("buyutec",560,420,1.6,0.1),Y("MERCEK NOTU",1300,380,110,GOLD,0.6),Y("DOLAR MI, ENFLASYON MU?",1300,540,60,W_,1.1))),
  S("Bu iki rakam",C(O("terazi",960,380,1.9,0.1),Y("DOLAR %17  ·  ENFLASYON %29,8",960,690,70,GOLD,0.8))),
  S("Dolar yükselince",C(O("kisi",560,440,1.4,0.1,duygu="dusunceli"),Y("HİSSETTİĞİN ≠ RAKAM",1300,420,80,GOLD,0.7),O("unlem",1300,600,0.8,1.3,dg="pulse")))]})
# ---- 11 RISK
sahneler.append({"etiket":"11 · DOLARIN RİSKİ","satirlar":[
 "Dolar hep yükselir diye bir kural yok.",
 "Kur bazen yatay gider, bazen sıçrar.",
 "Faiz düşerse ya da dünyada bir şey olursa hareket değişebilir.",
 "Dolarda tutmanın bir faiz getirisi de yok. Para elinde dururken sadece kura bakıyorsun."],
 "plan":[
  S(None,C(O("grafik_yukari",560,420,1.5,0.1,dg=None),O("carpi",560,420,0.8,0.6),Y("HEP YÜKSELİR DİYE KURAL YOK",960,690,70,RED,1.0),O("grafik_asagi",1360,420,1.5,1.4,dg=None))),
  S("Kur bazen yatay",C(Y("YATAY",560,420,110,BLU,0.1,"sol"),Y("SIÇRAR",1360,420,110,GOLD,0.9,"sag"))),
  S("Faiz düşerse ya da",C(O("dunya",560,420,1.5,0.1),A(740,420,1060,420,0.6),O("grafik_yukari",1360,420,1.4,1.0,dg=None),Y("HAREKET DEĞİŞEBİLİR",960,690,70,W_,1.4))),
  S("Dolarda tutmanın",C(O("kasa",560,420,1.4,0.1),Y("FAİZ GETİRİSİ YOK",1300,420,80,RED,0.7)))]})
# ---- 12 BES SORU
sahneler.append({"etiket":"12 · KENDİNE SORACAĞIN 5 SORU","satirlar":[
 "Sana al ya da sat demeyeceğim. Ama kendine şu 5 soruyu sor.",
 "Bir: Doları ne için tutuyorum? Korunmak için mi, kazanmak için mi?",
 "İki: Birikimimin ne kadarı dolarda? Hepsi tek yerde mi?",
 "Üç: Bu parayı ne zaman kullanacağım? Birkaç ay sonra mı, yıllar sonra mı?",
 "Dört: Alış ve satış arasındaki farkı hesapladım mı?",
 "Beş: Plan yaptım mı, yoksa sadece haberleri mi izliyorum?"],
 "plan":[
  S(None,C(O("soru",960,380,1.8,0.1,dg="pulse"),Y("5 SORU",960,680,140,GOLD,0.6,"pop"))),
  S("Bir: Doları ne için",C(T("1",420,400,GRN,0.1,1.5),Y("NE İÇİN TUTUYORUM?",1130,400,80,W_,0.5),O("kalkan",1130,600,0.8,1.2))),
  S("İki: Birikimimin ne",C(T("2",420,400,BLU,0.1,1.5),Y("NE KADARI DOLARDA?",1130,400,80,W_,0.5),O("pasta",1130,600,0.8,1.2))),
  S("Üç: Bu parayı ne",C(T("3",420,400,GOLD,0.1,1.5),Y("NE ZAMAN KULLANACAĞIM?",1130,400,80,W_,0.5),O("takvim",1130,600,0.8,1.2))),
  S("Dört: Alış ve satış",C(T("4",420,400,RED,0.1,1.5),Y("ALIŞ-SATIŞ FARKI?",1130,400,80,W_,0.5),O("terazi",1130,600,0.8,1.2))),
  S("Beş: Plan yaptım",C(T("5",420,400,GRN,0.1,1.5),Y("PLANIM VAR MI?",1130,400,80,W_,0.5),O("hedef",1130,600,0.8,1.2)))]})
# ---- 13 TOPARLAYALIM
sahneler.append({"etiket":"13 · TOPARLAYALIM","satirlar":[
 "Toparlayalım.",
 "Ocak'ta 43 olan dolar 50'yi geçti. Yüzde 17 arttı ama enflasyon yüzde 29,8.",
 "Piyasa 12 ay sonrası için 60 lira civarı bekliyor, ama tahminler değişiyor.",
 "Faize, enflasyona ve kendi planına bak."],
 "plan":[
  S(None,C(O("kasa",960,400,1.6,0.1),Y("TOPARLAYALIM",960,690,110,GOLD,0.7))),
  S("Ocak'ta 43 olan",C(N(0,43,420,420,170," → 50",0.1,1.2,W_),T("DOLAR %17",1400,360,GOLD,0.8,1.3),T("ENFLASYON %29,8",1400,540,RED,1.3,1.3))),
  S("Piyasa 12 ay",C(N(0,60.77,960,430,230," TL",0.1,1.6,GOLD,2),Y("12 AY SONRASI BEKLENTİ",960,690,70,W_,1.0))),
  S("Faize, enflasyona",C(T("FAİZ",420,420,BLU,0.1,1.5,"sol"),T("ENFLASYON",960,420,RED,0.7,1.5,"yukari"),T("PLANIN",1500,420,GRN,1.3,1.5,"sag")))]})
# ---- 14 KAPANIS
sahneler.append({"etiket":"14 · SON","satirlar":[
 "Senin dolarla hikâyen ne?",
 "Ne zaman aldın, hâlâ tutuyor musun?",
 "Yorumlarda yaz. Görüşmek üzere."],
 "plan":[
  S(None,C(O("kisi",620,440,1.5,0.1,duygu="dusunceli"),O("soru",1300,420,1.6,0.7,dg="pulse"),Y("SENİN DOLARLA HİKÂYEN NE?",960,700,70,GOLD,1.0))),
  S("Ne zaman aldın",C(O("takvim",960,400,1.6,0.1),Y("NE ZAMAN ALDIN?",960,690,90,W_,0.6))),
  S("Yorumlarda yaz",C(O("telefon",960,400,1.6,0.1),Y("YORUMLARDA YAZ",960,690,100,GOLD,0.6)))]})

plan={"id":"dolar","kanal":"finans","foto_on":"dolar_",
 "baslik":"Dolarını Bozdurmayanlar İzlesin! 2027'de Kur Ne Olacak?",
 "aciklama":"Dolar Ocak'ta 43 liraydı, Kasım'da 50 lirayı geçti. Peki dolar tutmak enflasyonu yendi mi? Merkez Bankası anketine göre piyasa 12 ay sonrası için ne bekliyor? Faiz, enflasyon ve beklentiler tek videoda, kendine sorman gereken 5 soruyla.\n\nBu video yatırım tavsiyesi değildir. Rakamlar belirtilen tarihlere aittir; tahminler garanti değildir. Mehmet Bey örneği kurgusaldır.\n\nKaynaklar:\n- TCMB Piyasa Katılımcıları Anketi, 13 Kasım 2026\n- Dolar/TL kuru, Bloomberg HT, 13 Kasım 2026 (yıl başı 43,03; 50,37)\n- TCMB enflasyon tahmini ve politika faizi, Kasım 2026",
 "etiketler":["dolar","dolar kuru","dolar tl","2027 dolar tahmini","enflasyon","faiz","döviz","dolar yorum","tcmb","piyasa beklentisi"],
 "muzik":"merak","outro_sn":8,"abone":False,"kapak":"kapak_aday/uzun_dolar_kapak.jpg","sahneler":sahneler}
_AD=["Açılış","Bugün kaç?","Kimse bunu söylemiyor","Mehmet Bey örneği","Doları etkileyen güçler","Faiz","Enflasyon","Piyasa ne bekliyor?","Bu bir tahmin","Dolar mı, enflasyon mu?","Doların riski","Kendine soracağın 5 soru","Toparlayalım","Son"]
for _s,_a in zip(sahneler,_AD): _s["bolum"]=_a
plan["yorum"]="Senin dolarla hikâyen ne? Ne zaman aldın, hâlâ tutuyor musun? Yaz, birlikte bakalım."
json.dump(plan,open("/home/claude/mgo-robot/uzun_dolar.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(sahneler),sum(len(s["plan"]) for s in sahneler),sum(len(" ".join(s["satirlar"])) for s in sahneler))
