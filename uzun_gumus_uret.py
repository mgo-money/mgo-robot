import json, datetime as dt
import gumus_grafik as GG
GOLD=[255,196,46]; GRN=[64,160,100]; RED=[226,72,61]; BLU=[96,140,230]; W_=[244,241,232]; SLV=[200,214,234]
exec(open("uzun_altin_uret.py").read().split("# ---- grafik sahnesi")[0].split("GOLDV=")[0].replace("import altin_grafik as AG",""))

def IMG(an,cizim,g,kr=0.45,h="zi",**k): return S(an,cizim,None,g=g,karart=kr,h=h,**k)
COIN=["silver coins","silver coin"]
def VID(an,cizim,hv,g,kr=0.5): return S(an,cizim,hv,g=g,karart=kr)
def H(an,kutu,vurgu="sari"): return {"an":an,"kutu":kutu,"vurgu":vurgu}
def Z(an,g,hedefler,ad=None,cizim=None,**k):
    d={"zoom":{"g":g,"hedefler":hedefler},"an":an}
    if ad: d["ad_etiket"]=ad
    if cizim: d["cizim"]=cizim
    d.update(k); return d

_s=GG.veri(); _n=len(_s)
def fr(d):
    i=min(range(_n),key=lambda q:abs((_s[q][0]-d).days)); return i/(_n-1)
F_ZIRVE=fr(dt.date(2026,1,26)); F_SUB=fr(dt.date(2026,2,3)); F_KAS=fr(dt.date(2026,11,25)); F_OCA=fr(dt.date(2026,1,1)); F_ARA25=fr(dt.date(2025,12,31))
def GR(an,ciz,goster=(),yeni=(),cizim=None,arka="kulce1"):
    sp={"arka":arka,"ciz":list(ciz),"goster":list(goster),"yeni":[list(x) for x in yeni]}
    return S(an,cizim,fgraf=sp)

sahneler=[]
def SEC(etiket,satirlar,plan_,bolum):
    sahneler.append({"etiket":etiket,"satirlar":satirlar,"plan":plan_,"bolum":bolum})

KUCUK=["kulce1","sikke1","kulce2","taki","kulce3","sikke2"]

# 1 ACILIS
SEC("01 · AÇILIŞ",[
 "Gümüşü olan mutlaka izlesin.",
 "Gümüş Ocak'ta tarihi rekor kırdı. Bugün ise o zirvenin yarısının bile altında.",
 "Bu videoda üç şeyi net olarak öğreneceksin.",
 "Bir: Gümüş neden bu kadar sert düştü. İki: 2027'de büyük bankalar gümüş için ne bekliyor, hem dolar hem de TL olarak. Üç: Gümüşü olan biri hangi soruları kendine sormalı.",
 "Ve videonun sonunda, kendi hazırladığımız grafikle gümüşün teknik analizini yapacağız. Destek nerede, direnç nerede, grafik hangi yolları gösteriyor, hepsini sade ve net göreceksin.",
 "O yüzden videonun sonuna kadar kal. Çünkü en önemli kısım sonda."],[
 VID(None,C(Y("GÜMÜŞÜ OLAN",960,250,150,W_,0.1,"pop"),Y("MUTLAKA İZLESİN!",960,450,150,SLV,0.5,"pop")),COIN,"kulce1",0.45),
 IMG("Gümüş Ocak'ta tarihi",C(O("takvim",470,400,1.4,0.1),T("OCAK",470,610,BLU,0.3,1.3),O("grafik_yukari",1000,400,1.8,0.6,dg=None),Y("TARİHİ REKOR",1450,420,80,SLV,1.2)),"sikke1"),
 IMG("Bugün ise o zirvenin",C(O("grafik_asagi",620,420,1.8,0.1,dg=None),Y("ZİRVENİN YARISINDAN AZ",1250,420,70,RED,0.8)),"kulce2"),
 IMG("Bu videoda üç şeyi",C(Y("3 ŞEY ÖĞRENECEKSİN",960,420,120,SLV,0.2,"pop")),"kulce3"),
 IMG("Bir: Gümüş neden",C(O("tik",460,330,1.0,0.1),Y("NEDEN DÜŞTÜ?",1000,330,90,W_,0.5),O("grafik_asagi",1450,360,1.2,0.9,dg=None)),"kulce1"),
 IMG("İki: 2027'de büyük",C(O("tik",460,330,1.0,0.1),Y("2027 TAHMİNLERİ",1000,330,90,W_,0.5),O("banka",1450,360,1.2,0.9)),"sikke2"),
 IMG("Üç: Gümüşü olan biri",C(O("tik",460,330,1.0,0.1),Y("KENDİNE SORACAĞIN SORULAR",1060,330,80,W_,0.5),O("soru",1500,380,1.2,0.9,dg="pulse")),"taki"),
 GR("Ve videonun sonunda",(0,F_ARA25),(),[("destek",1.2),("direnc",2.4)],C(Y("TEKNİK ANALİZ",960,215,70,SLV,0.2,"pop"))),
 IMG("O yüzden videonun sonuna",C(O("uyari",960,380,1.6,0.1,dg="pulse"),Y("EN ÖNEMLİ KISIM SONDA",960,650,90,GOLD,0.6,"pop")),"kulce3")],
 "Açılış")

# 2 30 OCAK
SEC("02 · 30 OCAK ÇÖKÜŞÜ",[
 "Önce rekordan başlayalım.",
 "29 Ocak'ta gümüş, ons başına yaklaşık 121 dolara kadar çıktı. Gram gümüş de yaklaşık 164 liraya ulaştı. Ve ertesi gün her şey değişti.",
 "30 Ocak'ta Donald Trump, Kevin Warsh'ı Fed başkanı adayı olarak açıkladı. Açıklamasında şöyle dedi: Kevin Warsh'ı Federal Rezerv Sistemi Yönetim Kurulu başkanı olarak aday göstermekten memnuniyet duyuyorum.",
 "Piyasa bunu şöyle okudu: Warsh faiz konusunda daha sert olabilir, dolar güçlenebilir. Dolar güçlenince gümüş gibi madenler satılır.",
 "Üstüne borsa tarafı da müdahale etti: Gümüşte işlem yapmanın teminat şartları artırıldı. Bu da kaldıraçlı işlem yapanları zorla satışa itti.",
 "Sonuç: gümüş tek günde yaklaşık yüzde 30 düştü. Haberlere göre bu, 1980'den beri görülen en sert tek günlük düşüştü.",
 "Peki 1980'de ne olmuştu?"],[
 GR(None,(F_ZIRVE-0.15,F_ZIRVE),(),[("zirve",1.0)]),
 GR("29 Ocak'ta gümüş, ons",(F_ZIRVE-0.15,F_ZIRVE),("zirve",),(),C(N(0,121,1250,330,150," $",0.5,1.6,SLV),Y("ONS BAŞINA",1250,445,50,W_,1.0),N(0,164,1250,540,110," TL",2.0,1.6,GOLD),Y("GRAM GÜMÜŞ",1250,640,46,W_,2.6))),
 Z("30 Ocak'ta Donald Trump","warsh_kart",[H("Kevin Warsh'ı Federal",[0.02,0.674,0.84,0.72]),H("başkanı olarak aday",[0.35,0.739,0.81,0.795]),H("memnuniyet duyuyorum",[0.32,0.804,0.89,0.86])],ad="Kevin Warsh · Fed Başkan Adayı"),
 IMG("Piyasa bunu şöyle",C(O("kisi",520,430,1.5,0.1),O("konusma",1250,340,1.4,0.6,metin="DOLAR GÜÇLENİR"),O("para",1500,590,1.0,1.3)),"fed",0.5),
 IMG("Üstüne borsa tarafı",C(O("terazi",520,420,1.4,0.1),Y("TEMİNAT ARTTI",1100,330,80,RED,0.6),O("uyari",1500,460,1.2,1.4,dg="pulse"),Y("KALDIRAÇLILAR SATIŞA ZORLANDI",1000,650,56,W_,2.0)),"veri1",0.55),
 GR("Sonuç: gümüş tek günde",(F_ZIRVE,F_SUB),("zirve",),[("cokus",0.8)],C(Y("-%30",1500,360,190,RED,1.6,"pop"),Y("1980'DEN BERİ EN SERT GÜN",1300,560,56,W_,2.4))),
 IMG("Peki 1980'de ne",C(Y("1980'DE NE OLMUŞTU?",960,640,100,SLV,0.4,"pop")),"1980",0.3)],
 "30 Ocak")

# 3 HUNT
SEC("03 · 1980 GÜMÜŞ KRİZİ",[
 "1970'lerin sonunda Texas'lı iki milyarder kardeş vardı: Nelson Bunker Hunt ve William Herbert Hunt.",
 "Hunt kardeşler gümüşün çok değer kazanacağına inanıyordu. Dev miktarda gümüş ve gümüş sözleşmesi topladılar. Fiyat, 1979'dan 1980'in başına kadar ons başına yaklaşık 6 dolardan yaklaşık 50 dolara fırladı.",
 "Sonra borsa kuralları sertleşti, yeni alımlar zorlaştı ve kaldıraç tersine döndü.",
 "27 Mart 1980'de fiyat çöktü. Tarihe Gümüş Perşembesi diye geçti. Hunt kardeşler büyük borçlara battı, yıllar sonra iflas ettiler.",
 "Bu hikâyenin finanstaki adı: kaldıraç ve kalabalık davranışı. Herkes aynı yöne koşarken, bir tek kapı var çıkış.",
 "2026'daki çöküş de benzer bir mantıkla çalıştı: Yükselen fiyat, kaldıraç, sonra tek bir haber."],[
 IMG("1970'lerin sonunda Texas'lı",C(Y("TEXAS'LI İKİ KARDEŞ",960,650,90,SLV,0.5,"pop")),"hunt",0.35,ad_etiket="Hunt kardeşler"),
 Z("Hunt kardeşler gümüşün","hunt",[H("Hunt",[0.10,0.0,0.9,0.42])],ad="Nelson Bunker Hunt · William Herbert Hunt",cizim=None) if False else IMG("Hunt kardeşler gümüşün",C(O("kisi",520,430,1.5,0.1),O("konusma",1250,340,1.4,0.6,metin="GÜMÜŞ UÇACAK!"),N(6,50,1450,590,130," $",1.2,2.0,SLV)),"hunt",0.55),
 IMG("Sonra borsa kuralları",C(O("terazi",520,420,1.4,0.1),Y("KURALLAR SERTLEŞTİ",1100,330,80,RED,0.6),O("grafik_asagi",1500,500,1.2,1.4,dg=None)),"hunt",0.6),
 IMG("27 Mart 1980'de fiyat",C(Y("27 MART 1980",960,300,120,W_,0.1,"pop"),Y("GÜMÜŞ PERŞEMBESİ",960,470,120,RED,0.9,"pop")),"1980",0.5),
 IMG("Bu hikâyenin finanstaki",C(O("tik",440,350,0.9,0.1),Y("KALDIRAÇ",1000,350,100,GOLD,0.5),O("tik",440,540,0.9,1.0),Y("KALABALIK DAVRANIŞI",1100,540,100,GOLD,1.2)),"kulce3",0.6),
 IMG("2026'daki çöküş de",C(O("grafik_yukari",470,420,1.4,0.1,dg=None),A(620,420,820,420,0.8,16,SLV),O("para_yigini",960,430,1.3,1.1),A(1100,420,1300,420,1.7,16,RED),O("grafik_asagi",1480,420,1.4,2.2,dg=None)),"kulce1",0.55)],
 "1980")

# 4 4 SEBEP
SEC("04 · 4 SORU",[
 "Peki bundan sonra gümüşü ne belirler? Dört soruya bakmak yeterli.",
 "Birinci soru: Faiz ve dolar ne yapacak? Faiz yüksek kalır ve dolar güçlenirse, gümüş baskı altında kalır. Faiz düşerse ve dolar zayıflarsa, gümüşe nefes aldırır.",
 "İkinci soru: Altın ne yapacak? Gümüş çoğu zaman altının peşinden gider, ama daha sert hareket eder. Altın bu yıl zirveden yaklaşık yüzde 35 düştü. Gümüş yaklaşık yüzde 65.",
 "Bu yüzden şöyle diyorum: Altın yürür, gümüş koşar. İkisi de aynı yöne gider, ama gümüşün adımı iki kat uzundur. Yukarı giderken de aşağı inerken de.",
 "Üçüncü soru: Fabrikalar gümüş istiyor mu? Gümüşün yarısından fazlası sanayide kullanılıyor: güneş panelleri, elektronik, veri merkezleri. Silver Institute'e göre 2026'da toplam talep yaklaşık yüzde 5 azaldı. Sanayi yavaşlarsa gümüş de yavaşlar.",
 "Dördüncü soru: Arz yetiyor mu? Aynı kuruma göre gümüş piyasası 2026'da altıncı yıl üst üste arz açığı verecek. Yani üretim, talebi karşılamıyor. Bu, düşüşü durdurabilecek en güçlü argüman.",
 "Dört soru, dört değişken: faiz, altın, fabrikalar, arz."],[
 IMG("Peki bundan sonra gümüşü",C(Y("4 SORU",960,330,200,SLV,0.2,"pop"),Y("GÜMÜŞÜ NE BELİRLER?",960,600,80,W_,0.7)),"kulce2",0.5),
 IMG("Birinci soru: Faiz",C(T("1. SORU",460,260,BLU,0.1,1.4),O("banka",470,430,1.3,0.3),Y("FAİZ · DOLAR",1150,340,100,GOLD,0.7),O("grafik_asagi",1500,560,1.0,1.8,dg=None)),"fed",0.5),
 IMG("Faiz yüksek kalır ve",C(O("grafik_yukari",600,430,1.5,0.1,dg=None),Y("FAİZ ↑ DOLAR ↑",600,640,60,RED,0.5),O("grafik_asagi",1300,430,1.5,1.2,dg=None),Y("GÜMÜŞ BASKI ALTINDA",1300,640,52,RED,1.6)),"fed",0.6),
 IMG("Faiz düşerse ve dolar",C(O("grafik_asagi",600,430,1.5,0.1,dg=None),Y("FAİZ ↓ DOLAR ↓",600,640,60,GRN,0.5),O("grafik_yukari",1300,430,1.5,1.2,dg=None),Y("GÜMÜŞE NEFES",1300,640,52,GRN,1.6)),"kulce1",0.6),
 IMG("İkinci soru: Altın",C(T("2. SORU",460,260,BLU,0.1,1.4),O("altin",520,430,1.4,0.3),Y("ALTIN NE YAPACAK?",1150,360,90,GOLD,0.7)),"kulce3",0.5),
 IMG("Altın bu yıl zirveden",C(O("altin",560,420,1.4,0.1),N(0,35,560,610,170,"%",0.5,1.6,GOLD),Y("-",440,610,150,RED,0.3),O("para_yigini",1360,420,1.4,1.3),N(0,65,1360,610,170,"%",1.8,1.6,SLV),Y("-",1240,610,150,RED,1.7)),"kulce2",0.6),
 IMG("Bu yüzden şöyle diyorum",C(Y("ALTIN YÜRÜR",960,300,130,GOLD,0.2,"pop"),Y("GÜMÜŞ KOŞAR",960,500,130,SLV,1.4,"pop")),"sikke2",0.6),
 IMG("Üçüncü soru: Fabrikalar",C(T("3. SORU",460,260,BLU,0.1,1.4),O("fabrika",520,430,1.4,0.3),Y("FABRİKALAR İSTİYOR MU?",1150,360,80,W_,0.7)),"panel_fabrika",0.55),
 IMG("Gümüşün yarısından fazlası",C(Y("YARISINDAN FAZLASI SANAYİDE",960,300,70,W_,0.2),O("fabrika",520,500,1.0,0.8),O("laptop",960,500,1.0,1.3),O("telefon",1400,500,1.0,1.8)),"panel_cati",0.6),
 IMG("Silver Institute'e göre 2026'da",C(Y("TOPLAM TALEP 2026",960,300,70,W_,0.2),N(0,5,960,500,200,"%",0.5,1.4,RED),Y("AZALDI",960,650,80,RED,1.4,"pop")),"veri1",0.6,ad_etiket="Silver Institute"),
 IMG("Dördüncü soru: Arz",C(T("4. SORU",460,260,BLU,0.1,1.4),O("terazi",520,430,1.4,0.3),Y("ARZ YETİYOR MU?",1150,360,90,W_,0.7)),"veri2",0.55),
 IMG("Aynı kuruma göre gümüş",C(N(0,6,960,420,250,". YIL",0.4,1.6,GRN),Y("ÜST ÜSTE ARZ AÇIĞI",960,640,80,W_,1.4,"pop")),"kulce1",0.6,ad_etiket="Silver Institute"),
 IMG("Dört soru, dört değişken",C(Y("FAİZ · ALTIN · FABRİKA · ARZ",960,420,76,SLV,0.2,"pop")),"taki",0.6)],
 "4 soru")

# 5 AHMET MEHMET AYSE
SEC("05 · ÜÇ YATIRIMCI",[
 "Şimdi gelelim asıl sorunun cevabına: Gümüşü olan şu an kârda mı, zararda mı? Bu, ne zaman aldığına bağlı.",
 "Diyelim ki Ahmet, bir yıl önce, gramını yaklaşık 33 liradan aldı. Bugün gram gümüş yaklaşık 71 lira. Ahmet hâlâ yaklaşık yüzde 115 kârda.",
 "Mehmet 2025'in sonunda, gramı yaklaşık 100 liradan aldı. Mehmet yaklaşık yüzde 29 zararda.",
 "Ayşe ise rekor günlerde, gramı 164 liradan aldı. Ayşe yaklaşık yüzde 57 zararda. Fiyatın yarısından fazlası gitti.",
 "Aynı gümüş, aynı gün, üç farklı hikâye. Yani bu piyasada asıl belirleyici olan, kaç liradan aldığın.",
 "Bir de şunu unutma: Kuyumcuda alış ve satış fiyatı arasında fark var. Bugün Harem'e göre gram gümüşte alış yaklaşık 69 lira, satış yaklaşık 76,6 lira. Aradaki fark yaklaşık yüzde 11."],[
 GR("Şimdi gelelim asıl",(F_ARA25-0.2,1.0),("destek",),[("bugun",1.2)],C(Y("KÂRDA MI? ZARARDA MI?",960,215,64,SLV,0.2,"pop"))),
 IMG("Diyelim ki Ahmet",C(O("kisi",520,430,1.6,0.1,duygu="mutlu"),T("AHMET",520,640,BLU,0.4,1.3),Y("33 TL",1100,330,120,SLV,0.9,"pop"),Y("ALIŞ",1100,230,50,W_,0.7)),"kulce1",0.55),
 IMG("Bugün gram gümüş yaklaşık",C(O("kisi",520,430,1.6,0.1,duygu="mutlu"),T("AHMET",520,640,BLU,0.2,1.3),Y("71 TL",1000,330,120,W_,0.3,"pop"),N(0,115,1450,500,170,"%",1.0,1.6,GRN),Y("+",1250,500,150,GRN,1.0)),"kulce1",0.6),
 IMG("Mehmet 2025'in sonunda",C(O("kisi",520,430,1.6,0.1,duygu="dusunceli"),T("MEHMET",520,640,BLU,0.4,1.3),Y("100 TL",1100,330,120,SLV,0.9,"pop"),Y("ALIŞ",1100,230,50,W_,0.7)),"kulce2",0.55),
 IMG("Mehmet yaklaşık yüzde 29",C(O("kisi",520,430,1.6,0.1,duygu="dusunceli"),T("MEHMET",520,640,BLU,0.2,1.3),N(0,29,1300,430,200,"%",0.5,1.6,RED),Y("-",1090,430,170,RED,0.4)),"kulce2",0.6),
 IMG("Ayşe ise rekor",C(O("kisi",520,430,1.6,0.1,duygu="korkmus"),T("AYŞE",520,640,BLU,0.4,1.3),Y("164 TL",1100,330,120,SLV,0.9,"pop"),Y("REKOR GÜNÜNDE ALIŞ",1100,230,44,W_,0.7)),"kulce3",0.55),
 IMG("Ayşe yaklaşık yüzde 57",C(O("kisi",520,430,1.6,0.1,duygu="uzgun"),T("AYŞE",520,640,BLU,0.2,1.3),N(0,57,1300,430,200,"%",0.5,1.6,RED),Y("-",1090,430,170,RED,0.4)),"kulce3",0.6),
 IMG("Aynı gümüş, aynı gün",C(O("kisi",420,430,1.0,0.1,duygu="mutlu"),O("kisi",960,430,1.0,0.7,duygu="dusunceli"),O("kisi",1500,430,1.0,1.3,duygu="uzgun"),Y("33",420,640,70,SLV,0.5),Y("100",960,640,70,SLV,1.0),Y("164",1500,640,70,SLV,1.6)),"sikke2",0.65),
 Z("Bir de şunu unutma","harem_gumus",[H("gram gümüşte alış",[0.0,0.40,1.0,0.49]),H("yaklaşık 69 lira",[0.45,0.40,0.68,0.49]),H("yaklaşık 76,6 lira",[0.74,0.40,0.99,0.49]),H("Aradaki fark",[0.0,0.40,1.0,0.49])],ad="Harem · 29 Aralık 11:25")],
 "Üç yatırımcı")

# 6 BANKALAR
SEC("06 · 2027 TAHMİNLERİ",[
 "Gelelim 2027'ye. Büyük kurumlar gümüş için ne diyor? Önce şunu söyleyeyim: Tahminler birbirinden çok farklı. Bu zaten belirsizliğin kanıtı.",
 "Rakamları TL'ye çevirdim. Kur olarak bugünkü yaklaşık 51,6 lirayı sabit aldım. Kur değişirse TL karşılığı da değişir.",
 "Temkinli tarafta ING var. ING'nin 2027 ortalama beklentisi ons başına yaklaşık 49 dolar. Bu, yaklaşık 81 lira demek.",
 "Orta tarafta JPMorgan var. 2027 ortalaması yaklaşık 64 dolar, yani yaklaşık 106 lira. Reuters'ın analist anketinde de ortalama beklenti yaklaşık 67 dolar, yani yaklaşık 111 lira.",
 "İyimser tarafta UBS var. UBS, 2027'nin sonlarına doğru 80 ile 90 dolar arası görüyor. Bu da yaklaşık 133 ile 150 lira.",
 "Gördüğün gibi aynı gümüş için yaklaşık 81 lira ile 150 lira arası tahmin var. Bu tahminler garanti değil, bankaların kendi senaryoları."],[
 IMG("Gelelim 2027'ye",C(Y("2027",960,330,230,SLV,0.2,"pop"),Y("BANKALAR NE DİYOR?",960,600,80,W_,0.8)),"fed",0.55),
 IMG("Rakamları TL'ye çevirdim",C(Y("1 $ ≈ 51,6 TL",960,420,130,SLV,0.3,"pop"),Y("KUR SABİT VARSAYILDI",960,620,60,W_,1.4)),"kulce1",0.6),
 IMG("Temkinli tarafta ING",C(T("TEMKİNLİ",470,250,BLU,0.1,1.4),O("kisi",470,440,1.3,0.2,duygu="dusunceli"),N(0,49,1100,330,180," $",0.8,1.4,SLV),Y("≈ 81 TL",1100,520,130,GOLD,1.8,"pop")),"kulce2",0.6,ad_etiket="ING"),
 IMG("Orta tarafta JPMorgan",C(T("ORTA",470,250,BLU,0.1,1.4),O("kisi",470,440,1.3,0.2),N(0,64,1100,330,180," $",0.8,1.4,SLV),Y("≈ 106 TL",1100,520,130,GOLD,1.8,"pop")),"kulce3",0.6,ad_etiket="JPMorgan"),
 IMG("Reuters'ın analist anketinde",C(T("ANKET",470,250,BLU,0.1,1.4),O("belge",470,440,1.3,0.2),N(0,67,1100,330,180," $",0.6,1.4,SLV),Y("≈ 111 TL",1100,520,130,GOLD,1.4,"pop")),"veri1",0.6,ad_etiket="Reuters anketi"),
 Z("İyimser tarafta UBS","ubs",[H("UBS",[0.0,0.0,1.0,1.0],"yok")],ad="UBS",cizim=C(T("İYİMSER",470,250,GRN,0.1,1.4),Y("80-90 $",1250,260,100,SLV,0.8),Y("≈ 133-150 TL",1250,400,100,GOLD,1.8))),
 GR("Gördüğün gibi aynı gümüş",(0.6,1.0),(),[("destek",0.3),("direnc",0.6),("direnc2",0.9)],C(Y("81 TL ↔ 150 TL",960,215,64,SLV,0.5,"pop")))],
 "2027")

# 7 NE YAPMALI
SEC("07 · GÜMÜŞÜ OLAN NE YAPMALI",[
 "Peki gümüşü olan ne yapmalı? Sana al, sat demeyeceğim. Ama kendine sorman gereken üç soru var.",
 "Birinci soru: Bu para ne için ayrıldı? Eğer bu para yakın zamanda lazım olacak bir paraysa, bir günde yüzde 30 düşebilen bir varlık o para için fazla oynak olabilir. Uzun vadeli bir paraysa, zaman senin lehine çalışabilir.",
 "İkinci soru: Bu, toplam birikiminin ne kadarı? Tek bir varlığa çok büyük pay ayırmak, o varlık sert düştüğünde sonuçları da büyütür. Dağıtmak riski azaltır.",
 "Üçüncü soru: Planın ne? Hep birlikte, tek seferde mi alıyorsun, yoksa parça parça mı? Ve hangi seviyede ne yapacağını önceden yazdın mı? Planı olmayan yatırımcı, haber geldiğinde duygusuyla karar verir.",
 "Bir de altın ve gümüş arasındaki orana bak. Bugün Harem'e göre bir ons altın, yaklaşık 85 ons gümüşe denk. Tarihsel olarak bu oran yüksek sayılıyor. Yani gümüş, altına göre ucuz kalmış olabilir. Ama ucuz olması, hemen yükselecek demek değil."],[
 IMG("Peki gümüşü olan ne",C(O("soru",960,380,1.8,0.1,dg="pulse"),Y("3 SORU",960,680,140,SLV,0.6,"pop")),"taki",0.55),
 IMG("Birinci soru: Bu para",C(T("1. SORU",460,260,BLU,0.1,1.4),O("takvim",520,430,1.3,0.3),Y("BU PARA NE İÇİN?",1150,350,90,W_,0.7)),"kulce1",0.55),
 IMG("Eğer bu para yakın",C(O("kisi",520,430,1.4,0.1,duygu="korkmus"),Y("YAKIN VADE",1200,300,80,RED,0.5),Y("-%30 BİR GÜNDE",1200,450,80,RED,1.4),Y("UZUN VADE: ZAMAN LEHİNE",1200,600,56,GRN,2.8)),"kulce2",0.6),
 IMG("İkinci soru: Bu, toplam",C(T("2. SORU",460,260,BLU,0.1,1.4),O("pasta",520,430,1.3,0.3),Y("TOPLAM BİRİKİMİN NE KADARI?",1150,350,70,W_,0.7)),"kulce3",0.55),
 IMG("Tek bir varlığa çok",C(O("pasta",520,430,1.4,0.1),Y("TEK VARLIK = BÜYÜK RİSK",1200,330,70,RED,0.7),Y("DAĞITMAK RİSKİ AZALTIR",1200,520,60,GRN,2.2)),"sikke1",0.6),
 IMG("Üçüncü soru: Planın",C(T("3. SORU",460,260,BLU,0.1,1.4),O("hedef",520,430,1.3,0.3),Y("PLANIN NE?",1150,350,100,W_,0.7)),"taki",0.55),
 IMG("Planı olmayan yatırımcı",C(O("kisi",520,430,1.5,0.1,duygu="korkmus"),O("konusma",1250,330,1.4,0.6,metin="SATAYIM MI?!"),Y("HABERE GÖRE DEĞİL, PLANA GÖRE",1100,650,56,GOLD,1.8)),"kulce2",0.6),
 Z("Bir de altın ve gümüş","harem_altin",[H("altın ve gümüş arasındaki",[0.0,0.67,1.0,0.76]),H("ons altın",[0.0,0.26,1.0,0.35],"sari")],ad="Harem · 29 Aralık 11:25",cizim=None),
 IMG("Tarihsel olarak bu oran",C(Y("ALTIN / GÜMÜŞ ≈ 85",960,330,100,SLV,0.2,"pop"),Y("UCUZ OLMASI = HEMEN YÜKSELİR DEMEK DEĞİL",960,600,50,GOLD,1.6)),"sikke2",0.6)],
 "Ne yapmalı")

# 8 GRAFIK
SEC("08 · GRAFİKTE GÜMÜŞ",[
 "Şimdi söz verdiğimiz kısma geldik: grafikte gümüş.",
 "Bu, gram gümüşün TL cinsinden günlük kapanış grafiği. Sol başta Aralık 2025'in sonu, en sağda bugün.",
 "Önce hikâyeyi görelim. Aralık'tan Ocak'a gümüş çılgınca yükseldi. Dikey bir tırmanış.",
 "Sonra zirve. Ocak'ın son haftası, grafiğin en tepesi.",
 "Ve 30 Ocak. Grafikteki o dik düşüş çizgisi. Tek günde tüm kazançların bir kısmı gitti.",
 "Zirveden sonra grafik ne yaptı? Yükselen dip ve tepeler değil, düşen tepeler. Şubat'ta, Mayıs'ta, Eylül'de her yeni tepe bir öncekinden daha düşük kaldı. Buna düşen trend denir.",
 "Kasım sonunda gümüş yeni dibini yaptı. Burası grafikteki en kritik bölge. Çünkü fiyat bu bölgeye Aralık'ta bir kez daha geldi ve yine yukarı döndü. Teknik analizde buna destek denir.",
 "Destek, fiyatın düşerken tutunduğu zemin gibidir. Bu grafikte destek yaklaşık 66 ile 68 lira arasında.",
 "Yukarı bakalım. Fiyatın yükselirken zorlandığı yer ise direnç. Yaklaşık 82 ile 88 lira arası. Bu bölge daha önce destekti, kırılınca direnç olarak geri döndü.",
 "Daha yukarıda ise yuvarlak bir seviye var: 100 lira. Birçok yatırımcı için psikolojik bir eşik.",
 "Şimdi bugün: gram gümüş, destek ile direnç arasında, yani bir kanalın içinde.",
 "İki yol var. Birincisi: Fiyat güçlenir, direnç bölgesini yukarı kırar ve üstünde kalırsa, grafik bir sonraki durak olarak 100 lirayı gösterir.",
 "İkincisi: Fiyat desteği aşağı kırarsa, grafikte altında tutunabileceği net bir zemin görünmüyor. Bu da düşüşün hızlanabileceği anlamına gelir.",
 "Yani grafik bize bir tahmin vermiyor, bir harita veriyor: aşağıda 66-68, yukarıda 82-88 ve 100. Kırılım hangi yöne olursa, yol haritası o yönde bellidir."],[
 GR("Şimdi söz verdiğimiz",(0,0.0),(),(),C(Y("GRAFİKTE GÜMÜŞ",960,215,70,SLV,0.2,"pop"))),
 GR("Bu, gram gümüşün TL",(0,0.35),(),(),C(Y("GRAM GÜMÜŞ · TL",960,215,50,W_,0.2))),
 GR("Önce hikâyeyi görelim",(0.0,F_ZIRVE-0.02),(),[("yukselis",2.4)]),
 GR("Sonra zirve",(F_ZIRVE-0.02,F_ZIRVE+0.01),(),[("zirve",0.6)]),
 GR("Ve 30 Ocak",(F_ZIRVE+0.01,F_SUB),("zirve",),[("cokus",0.6)]),
 GR("Zirveden sonra grafik",(F_SUB,1.0),("zirve","cokus"),[("dusus",3.5)]),
 GR("Kasım sonunda gümüş",(1.0,1.0),("zirve","cokus"),[("dip",0.6)]),
 GR("Destek, fiyatın düşerken",(1.0,1.0),("dip",),[("destek",0.6)]),
 GR("Yukarı bakalım",(1.0,1.0),("dip","destek"),[("direnc",0.6)]),
 GR("Daha yukarıda ise",(1.0,1.0),("destek","direnc"),[("direnc2",0.6)]),
 GR("Şimdi bugün",(1.0,1.0),("destek","direnc","direnc2"),[("bugun",0.6)]),
 GR("İki yol var",(1.0,1.0),("destek","direnc","direnc2","bugun"),[("yol_yukari",2.6)]),
 GR("İkincisi: Fiyat desteği",(1.0,1.0),("destek","direnc","direnc2","bugun","yol_yukari"),[("yol_asagi",0.6)]),
 GR("Yani grafik bize",(1.0,1.0),("destek","direnc","direnc2","bugun","yol_yukari","yol_asagi"),(),C(Y("TAHMİN DEĞİL · HARİTA",960,215,56,SLV,0.5,"pop")))],
 "Grafik")

# 9 KAPANIS
SEC("09 · KAPANIŞ",[
 "Toparlayalım. Gümüş, Ocak'ta rekor kırdı ve bir günde yaklaşık yüzde 30 düştü. Bugün zirvenin yarısının altında.",
 "2027 için tahminler çok farklı: yaklaşık 81 liradan 150 liraya kadar. Garanti yok, yalnızca senaryolar var.",
 "Grafikte destek yaklaşık 66 ile 68 lira, direnç yaklaşık 82 ile 88 lira. Fiyatın hangi yöne kıracağı, sonraki yolu belirleyecek.",
 "Şimdi sana soruyorum: Sen gümüşü kaç liradan aldın? Yorumlara yaz, Ahmet, Mehmet ya da Ayşe'den hangisine benziyorsun görelim.",
 "Videoyu beğendiysen abone ol, bildirim zilini aç. Bir sonraki videoda görüşmek üzere."],[
 IMG("Toparlayalım. Gümüş, Ocak'ta",C(O("grafik_yukari",480,420,1.4,0.1,dg=None),A(620,420,820,420,0.7,16,SLV),O("grafik_asagi",1000,420,1.4,1.0,dg=None),Y("-%30",1450,430,150,RED,1.6,"pop")),"kulce1",0.6),
 IMG("2027 için tahminler çok",C(Y("81 TL ↔ 150 TL",960,380,130,SLV,0.2,"pop"),Y("GARANTİ YOK · SENARYO VAR",960,620,64,W_,1.2)),"fed",0.6),
 GR("Grafikte destek yaklaşık",(1.0,1.0),("destek","direnc","bugun"),()),
 IMG("Şimdi sana soruyorum",C(O("soru",960,330,1.7,0.1,dg="pulse"),Y("SEN GÜMÜŞÜ KAÇ LİRADAN ALDIN?",960,650,76,SLV,0.7,"pop")),"taki",0.55),
 {"kanal":True,"an":"Videoyu beğendiysen"}],
 "Kapanış")

plan={"id":"gumus","kanal":"finans","foto_on":"gumus_","foto_zoom":0.05,"grafik_modul":"gumus_grafik",
 "baslik":"Gümüş Yarıdan Fazla Çakıldı! 2027'de Gümüşte Ne Olacak? Gümüşü Olan Ne Yapmalı?",
 "aciklama":"Gümüş Ocak 2026'da tarihi rekor kırdı, ardından zirvesinin yarısından fazlasını kaybetti. Bu videoda gümüş neden düştü, 1980 Gümüş Perşembesi ile benzerliği, 2027 için ING, JPMorgan, UBS ve Reuters anketi tahminleri (dolar ve TL), gümüşü olanların kendine sorması gereken sorular ve gram gümüşün kendi hazırladığımız grafikte destek-direnç analizi var.\n\nBölümler:\n0:00 Giriş\n(bölüm zamanları video yayınlanırken eklenecek)\n\nBu içerik bilgilendirme amaçlıdır.",
 "etiketler":["gümüş","gram gümüş","ons gümüş","gümüş düştü mü","gümüş neden düştü","2027 gümüş tahmini","gümüş yorum","gümüş teknik analiz","altın gümüş oranı","gümüş destek direnç","gümüş ne olacak","gümüş alınır mı","1980 gümüş krizi"],
 "muzik":"merak","sahne_bosluk":0.3,"cumle_bosluk":0.16,"soru_bosluk":0.08,"whoosh":0.0,"klip_serbest":True,"flas":True,"flas_guc":0.7,
 "etiket_goster":False,"ilerleme_cubugu":False,"ses_kilit":False,"outro_sn":9,"abone":True,"abone_ifadesi":"xx yok xx","min_plan":1.0,
 "etiket_stil":"mavi","kapak":"kapak_aday/uzun_gumus_kapak.jpg","abone_ilk":True,"kose":KUCUK,
 "yorum":"Sen gümüşü kaç liradan aldın? Ahmet, Mehmet ya da Ayşe'den hangisine benziyorsun? Yorumlara yaz.",
 "sahneler":sahneler}
json.dump(plan,open("uzun_gumus.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("sahne",len(sahneler),"shot",sum(len(s["plan"]) for s in sahneler))
