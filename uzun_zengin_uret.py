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
# ------------------------------------------------ 1 ACILIS
sahneler.append({"etiket":"01 · AÇILIŞ","satirlar":[
 "Zengin olmak, sandığından çok daha basit bir oyun. Ama kolay bir oyun değil. Bu ikisi arasında büyük bir fark var.",
 "Bugün sana üç kural göstereceğim. Hiçbiri sır değil. Hiçbiri şans işi değil. Ama çoğumuz hayatımız boyunca bunlardan en az ikisini yanlış oynuyoruz.",
 "Üç kuralı da öğrendiğinde iki şey olabilir. Ya şaşıracaksın, çünkü bunları hiç böyle duymadın. Ya da zengin olmanın aslında düşündüğün kadar zor olmadığını fark edeceksin.",
 "Ve en önemlisi: videonun sonunda, bugün atabileceğin ilk adımı birlikte seçeceğiz."],
 "plan":[
  S(None,C(Y("ZENGİN OLMAK",960,250,150,[244,241,232],0.1,"pop"),Y("ZOR MU?",960,420,170,GOLD,0.5,"pop"),O("para_yigini",960,610,0.9,0.8,b2=1.5,buyu=3.0))),
  S("Ama kolay bir oyun değil",C(T("BASİT",560,330,GRN,0.1,1.7,"sol"),O("tik",560,560,1.0,0.5),T("KOLAY DEĞİL",1360,330,RED,0.9,1.7,"sag"),O("carpi",1360,560,1.0,1.2))),
  S("Bugün sana üç kural",C(T("KURAL 1",420,420,GRN,0.1,1.5,"sol"),T("KURAL 2",960,420,BLU,0.7,1.5,"yukari"),T("KURAL 3",1500,420,GOLD,1.3,1.5,"sag"))),
  S("Hiçbiri sır değil",C(O("kilit",560,420,1.2,0.1,dg=None),O("carpi",560,420,0.7,0.6),Y("SIR DEĞİL",560,650,80,[244,241,232],0.5),O("yildiz",1360,420,1.2,1.4,dg="don"),O("carpi",1360,420,0.7,1.8),Y("ŞANS İŞİ DEĞİL",1360,650,80,[244,241,232],1.8))),
  S("Ya şaşıracaksın",C(O("kisi",560,440,1.4,0.1,duygu="sasirmis"),O("unlem",800,260,0.9,0.7,dg="pulse"),Y("ŞAŞIRACAKSIN",1300,420,120,GOLD,1.1))),
  S("Ya da zengin olmanın",C(O("kisi",560,440,1.4,0.1,duygu="mutlu"),O("tik",1300,420,1.3,0.7),Y("ZOR DEĞİL",1300,640,100,GRN,1.0))),
  S("Ve en önemlisi",C(O("hedef",960,400,1.7,0.1),Y("İLK ADIM",960,690,110,GOLD,0.9)))]})
# ------------------------------------------------ 2 NEDEN ZOR
sahneler.append({"etiket":"02 · NEDEN ZOR SANIYORUZ?","satirlar":[
 "Önce şu soruyu soralım: Zengin olmak neden bu kadar zor geliyor?",
 "Çünkü hepimiz aynı filmi izledik. Birisi bir fikir buluyor, bir gecede milyoner oluyor. Ya da zengin bir ailede doğuyor ve hayatı hazır başlıyor.",
 "Bu hikâyeler gerçek, ama istisna. Çoğu insanın zenginliği hiç filmlik değil. Sıkıcı bir sistemin, yıllarca çalışmasıyla başlıyor.",
 "Bir de şunu karıştırıyoruz: zengin görünmekle zengin olmak aynı şey değil. Lüks araba, pahalı saat, büyük ev... Bunların çoğu paranın biriktiği yer değil, paranın gittiği yer.",
 "Dışarıdan zengin görünen birçok insan, aslında maaşı yattığı gün borcunu kapatıyor.",
 "Gerçek zenginlik şu: Çalışmasan bile hayatını bir süre döndürebilecek kadar paran olması. Yani para, senin için çalışıyor.",
 "Bunu sağlayan üç şey var. Sırayla bakalım. Ve dikkat et: bunlardan en şaşırtıcı olanı üçüncüsü."],
 "plan":[
  S(None,C(O("soru",960,330,1.9,0.1,dg="pulse"),Y("NEDEN ZOR GELİYOR?",960,640,100,GOLD,0.6))),
  S("Çünkü hepimiz aynı filmi",C(O("takvim",540,380,1.2,0.1,dg=None),Y("BİR GECEDE",1320,330,90,[244,241,232],0.5),Y("MİLYONER",1320,470,120,GOLD,0.8),O("yildiz",1320,640,0.8,1.2,dg="don")),hv=["movie theater","cinema screen"]),
  S("Ya da zengin bir ailede",C(O("ev",700,420,1.5,0.1),O("elmas",1250,420,1.2,0.6)),hv=["luxury mansion","villa"]),
  S("Bu hikâyeler gerçek",C(T("İSTİSNA",960,380,RED,0.1,2.0),O("carpi",960,620,0.9,0.7))),
  S("Sıkıcı bir sistemin",C(O("saat",560,420,1.3,0.1),A(720,420,1000,420,0.6),O("takvim",1260,420,1.3,0.9),Y("YILLAR",1260,650,80,GOLD,1.3))),
  S("zengin görünmekle zengin olmak",C(Y("GÖRÜNMEK",560,300,100,RED,0.1),O("elmas",560,520,1.1,0.4),Y("OLMAK",1360,300,100,GRN,0.9),O("kasa",1360,520,1.1,1.2),Y("≠",960,410,170,[244,241,232],1.6,"pop"))),
  S("Lüks araba",C(O("elmas",960,400,1.6,0.1),Y("LÜKS",960,650,100,GOLD,0.6)),hv=["luxury car","sports car driving"]),
  S("paranın gittiği yer",C(O("para",500,420,1.3,0.1),A(700,420,1180,420,0.6,20,RED),O("elmas",1380,420,1.2,1.1),Y("PARA GİDİYOR",960,650,90,RED,1.2))),
  S("Dışarıdan zengin görünen",C(O("kisi",560,440,1.4,0.1,duygu="mutlu"),O("kart",1180,400,1.3,0.7),Y("MAAŞ GÜNÜ → BORÇ",1180,640,70,RED,1.2))),
  S("Gerçek zenginlik şu",C(O("bitki",620,450,1.7,0.1),O("para_yigini",1280,450,1.3,0.7,b2=1.8,buyu=4.0),Y("PARA SENİN İÇİN ÇALIŞIYOR",960,700,80,GOLD,2.5))),
  S("Bunu sağlayan üç şey",C(T("1",560,400,GRN,0.1,1.6),T("2",960,400,BLU,0.7,1.6),T("3",1360,400,GOLD,1.3,1.6),Y("EN ŞAŞIRTICISI",1360,620,60,GOLD,3.0)))]})
# ------------------------------------------------ 3 KURAL 1
sahneler.append({"etiket":"03 · KURAL 1: KAZANDIĞINDAN AZ HARCA","satirlar":[
 "Birinci kural çok basit görünüyor, ama en çok bozulan kural bu: Kazandığından az harca.",
 "İki kişi düşün. Aynı işte çalışıyorlar, aynı maaşı alıyorlar. Diyelim ki ikisi de ayda 40 bin lira kazanıyor.",
 "Birincisi 40 bin lirayla yaşıyor. Hatta ay sonunu zor getiriyor. İkincisi ise 36 bin lirayla yaşıyor ve her ay 4 bin lirayı kenara atıyor.",
 "Bir süre sonra aralarında o kadar büyük bir fark oluşuyor ki, maaşlarının aynı olduğunu kimse hatırlamıyor.",
 "Peki neden herkes bunu yapamıyor? Çünkü sorun büyük harcamalar değil. Sorun fark etmediğimiz küçük harcamalar.",
 "Örnek verelim. Haftada sadece bin liralık ihtiyacın olmayan market alışverişi yaptığını düşün. Yılda 52 bin lira.",
 "Günde 250 liralık fazladan yemek ve kahve. Yılda 91 bin 250 lira.",
 "Ayda 5 bin liralık gereksiz internet alışverişi. Yılda 60 bin lira.",
 "Hepsini topla: 203 bin 250 lira. Hiç birini fark etmeden.",
 "Bir de şu var: maaşın arttıkça harcaman da otomatik artıyor. Buna yaşam tarzı şişmesi diyorlar. Zam geliyor, daha iyi bir telefon, daha pahalı restoran, daha büyük bir ev... ve ay sonunda yine aynı boş cüzdan.",
 "Çözümü çok basit: Parayı harcadıktan sonra kalanı biriktirmeye çalışma. Maaşın yattığı gün, önce kendine öde. Diyelim ki maaşının yüzde 10'unu hemen ayrı bir yere at. Geri kalanıyla yaşamayı öğren. Kalan para değil, önce ayrılan para birikir.",
 "Kural 1: Para önce ayrılır, sonra harcanır."],
 "plan":[
  S(None,C(Y("KURAL 1",960,260,170,GRN,0.1,"pop"),Y("KAZANDIĞINDAN",960,470,110,[244,241,232],0.5),Y("AZ HARCA",960,630,150,GOLD,0.9,"pop"))),
  S("İki kişi düşün",C(O("kisi",620,430,1.4,0.1,duygu="normal"),O("kisi",1300,430,1.4,0.5,duygu="normal",ters=True),Y("AYNI İŞ · AYNI MAAŞ",960,700,80,GOLD,1.2))),
  S("Diyelim ki ikisi de",C(O("kisi",560,440,1.3,0.1,duygu="normal"),O("kisi",1360,440,1.3,0.1,duygu="normal",ters=True),T("40.000 TL",560,690,GRN,0.4,1.4,"yukari"),T("40.000 TL",1360,690,GRN,0.8,1.4,"yukari"))),
  S("Birincisi 40 bin lirayla",C(O("kisi",960,430,1.5,0.1,duygu="uzgun"),T("HARCADI: 40.000",960,690,RED,0.5,1.4),O("kart",460,380,1.0,0.9),O("kart",1460,380,1.0,1.1))),
  S("İkincisi ise 36 bin",C(O("kisi",620,430,1.4,0.1,duygu="mutlu"),T("HARCADI: 36.000",620,690,BLU,0.5,1.2),O("kasa",1300,430,1.3,0.9),T("KENARA: 4.000",1300,690,GRN,1.3,1.2))),
  S("Bir süre sonra",C(O("kasa",960,430,1.3,0.1,b2=2.0,buyu=4.0),Y("FARK BÜYÜYOR",960,720,100,GOLD,1.0)),hv=["savings","piggy bank"]),
  S("Peki neden herkes",C(O("soru",960,420,1.8,0.1,dg="pulse"))),
  S("Sorun fark etmediğimiz",C(O("buyutec",760,420,1.6,0.1),Y("KÜÇÜK HARCAMALAR",1260,420,90,RED,0.8))),
  S("Örnek verelim",C(O("sepet",600,430,1.5,0.1),T("HAFTADA 1.000 TL",1300,430,GOLD,0.7,1.4,"sag")),hv=["supermarket shopping","grocery cart"]),
  S("Yılda 52 bin lira",C(O("sepet",560,430,1.3,0.1,dg=None),N(0,52000,1320,430,130," TL",0.2,1.4,RED),Y("YILDA",1320,290,60,GOLD,0.3))),
  S("Günde 250 liralık",C(O("kart",560,430,1.4,0.1),T("GÜNDE 250 TL",1300,330,GOLD,0.4,1.3,"sag")),hv=["coffee shop","food delivery"]),
  S("Yılda 91 bin 250",C(O("kart",560,430,1.2,0.1,dg=None),N(0,91250,1320,430,130," TL",0.2,1.4,RED),Y("YILDA",1320,290,60,GOLD,0.3))),
  S("Ayda 5 bin liralık",C(O("laptop",560,430,1.5,0.1),T("AYDA 5.000 TL",1300,330,GOLD,0.4,1.3,"sag")),hv=["online shopping","laptop shopping"]),
  S("Yılda 60 bin lira",C(O("laptop",560,430,1.3,0.1,dg=None),N(0,60000,1320,430,130," TL",0.2,1.4,RED),Y("YILDA",1320,290,60,GOLD,0.3))),
  S("Hepsini topla",C(Y("52.000 + 91.250 + 60.000",960,230,80,[244,241,232],0.1),N(0,203250,960,470,230," TL",0.9,1.8,RED),O("unlem",1560,360,1.0,1.9,dg="pulse"))),
  S("Hiç birini fark etmeden",C(O("buyutec",960,420,2.0,0.1),Y("FARK ETMEDEN",960,680,100,GOLD,0.8))),
  S("Bir de şu var",C(Y("MAAŞ",620,400,120,GRN,0.1,"sol"),A(780,400,1140,400,0.6),Y("HARCAMA",1380,400,120,RED,0.9,"sag"))),
  S("Buna yaşam tarzı şişmesi",C(Y("YAŞAM TARZI",960,300,120,GOLD,0.1),Y("ŞİŞMESİ",960,470,150,RED,0.6,"pop"),O("grafik_yukari",960,650,0.9,1.0,dg=None))),
  S("Zam geliyor",C(O("telefon",460,420,1.2,0.1),O("ev",960,420,1.2,0.9),O("kart",1460,420,1.1,1.7)),hv=["luxury restaurant","new phone"]),
  S("ve ay sonunda",C(O("kisi",960,430,1.5,0.1,duygu="uzgun"),Y("BOŞ CÜZDAN",960,700,100,RED,0.8))),
  S("Çözümü çok basit",C(O("ampul",960,400,1.7,0.1),Y("ÇÖZÜM",960,690,100,GOLD,0.6))),
  S("Maaşın yattığı gün",C(O("takvim",560,420,1.4,0.1),A(740,420,1050,420,0.6),O("kasa",1300,420,1.4,0.9),Y("ÖNCE KENDİNE ÖDE",960,690,90,GOLD,1.3))),
  S("Diyelim ki maaşının",C(O("pasta",560,420,1.5,0.1),Y("%10",1330,420,230,GRN,0.7,"pop"),Y("AYIR",1330,640,90,[244,241,232],1.2))),
  S("Kalan para değil",C(Y("KALAN PARA",560,300,90,RED,0.1,"sol"),O("carpi",560,500,0.9,0.6),Y("AYRILAN PARA",1360,300,90,GRN,1.0,"sag"),O("tik",1360,500,1.0,1.5))),
  S("Kural 1: Para önce",C(Y("KURAL 1",960,280,130,GRN,0.1,"pop"),Y("PARA ÖNCE AYRILIR,",960,480,90,[244,241,232],0.7),Y("SONRA HARCANIR",960,620,110,GOLD,1.4)))]})
# ------------------------------------------------ 4 KURAL 2
sahneler.append({"etiket":"04 · KURAL 2: PARAYI ÇALIŞTIR","satirlar":[
 "İkinci kural: Biriken parayı çalıştır.",
 "Çünkü yastık altında duran para yerinde saymıyor. Fiyatlar yükseldikçe, aynı para her yıl biraz daha az şey alıyor. Yani parayı sadece biriktirmek yetmez. Onu bir şekilde büyüten bir yere koymak gerekir.",
 "Burada büyülü bir kelime var: zaman.",
 "Kar topunu bilirsin. Tepeden aşağı yuvarlanırken küçük başlıyor, ama yuvarlandıkça her turda daha çok kar topluyor. Paranın büyümesi de böyle: Önce para kazanıyor, sonra kazandığı para da kazanmaya başlıyor. Buna bileşik getiri deniyor.",
 "Örneğe bakalım. Bu sadece bir örnek, garanti bir rakam değil. Diyelim ki her ay 5 bin lira ayırıyorsun ve bu parayı yılda ortalama yüzde 10 büyüten bir yerde değerlendiriyorsun.",
 "10 yıl sonra: Cebinden 600 bin lira koydun, önünde yaklaşık 1 milyon 24 bin lira var.",
 "20 yıl sonra: Cebinden 1 milyon 200 bin lira koydun, önünde yaklaşık 3 milyon 797 bin lira var.",
 "30 yıl sonra: Cebinden 1 milyon 800 bin lira koydun, önünde yaklaşık 11 milyon 302 bin lira var.",
 "Şaşırtıcı kısmı şu: İlk 20 yılda 3,8 milyon biriktin. Son 10 yılda ise tam 7,5 milyon eklendi. Yani paranın en büyük kısmı, en sona bıraktığın kısımda oluşuyor.",
 "Bu yüzden en değerli şey daha çok para değil, daha erken başlamak. Aynı aylık 5 bin lirayla 10 yıl geç başlarsan, 11 milyon yerine 3,8 milyon alırsın. Fark 7 milyondan fazla. Sadece 10 yıl geciktirdiğin için.",
 "Bir de bu kuralın dikkat edilmesi gereken kısmı var. Gerçek hayatta getiri her yıl aynı gelmez. Bazen kazanırsın, bazen kaybedersin. Enflasyon ve vergiler de var. O yüzden parayı tek bir yere koymak yerine, farklı yerlere dağıtmak ve acele etmemek önemli. Burada kimseye şunu al diye bir şey söylemiyorum. Sadece mantığını anlatıyorum.",
 "Kural 2: Zaman, paranın en büyük ortaklarından biridir. Erken başla."],
 "plan":[
  S(None,C(Y("KURAL 2",960,260,170,BLU,0.1,"pop"),Y("PARAYI ÇALIŞTIR",960,470,130,GOLD,0.6,"pop"),O("bitki",960,650,0.8,1.1))),
  S("Çünkü yastık altında",C(O("kasa",620,420,1.4,0.1,dg=None),Y("YERİNDE SAYMIYOR",1300,330,70,RED,0.6),O("grafik_asagi",1300,560,1.0,1.1))),
  S("Fiyatlar yükseldikçe",C(O("etiket",560,420,1.3,0.1,metin="FİYAT",renk=RED),O("grafik_yukari",1300,420,1.2,0.7),Y("AYNI PARA = DAHA AZ ŞEY",960,700,70,[244,241,232],1.2))),
  S("Onu bir şekilde büyüten",C(O("para",560,420,1.3,0.1),A(720,420,1100,420,0.5,20,GRN),O("bitki",1350,420,1.6,0.9))),
  S("Burada büyülü bir kelime",C(O("saat",960,380,1.9,0.1,dg="don"),Y("ZAMAN",960,690,130,GOLD,0.7,"pop"))),
  S("Kar topunu bilirsin",C(O("kartopu",420,250,0.45,0.1,dg=None,x2=1500,y2=560,hsure=6.0,b2=1.5,buyu=6.0),Y("KAR TOPU",960,130,70,[244,241,232],0.2)),hv=["snowball rolling","snow hill"]),
  S("Paranın büyümesi de böyle",C(O("para",460,420,0.8,0.1,b2=1.8,buyu=4.5),O("para",960,420,0.5,1.0,b2=1.2,buyu=4.0),O("para",1460,420,0.3,1.6,b2=0.9,buyu=3.5))),
  S("Buna bileşik getiri",C(Y("BİLEŞİK GETİRİ",960,330,140,GOLD,0.1,"pop"),O("kartopu",960,600,0.9,0.7,b2=1.4,buyu=3.0))),
  S("Örneğe bakalım",C(O("takvim",560,420,1.4,0.1),T("AYDA 5.000 TL",1330,330,GRN,0.5,1.4),T("YILLIK %10",1330,540,GOLD,1.0,1.4)),hv=["calculator","finance graph"]),
  S("Cebinden 600 bin",C(T("KOYDUĞUN",560,230,BLU,0.1,1.2),N(0,600000,560,430,110," TL",0.4,1.5),T("OLAN",1360,230,GRN,0.9,1.2),N(0,1024000,1360,430,110," TL",1.2,1.6),Y("10 YIL",960,690,120,GOLD,0.2))),
  S("Cebinden 1 milyon 200 bin",C(T("KOYDUĞUN",560,230,BLU,0.1,1.2),N(0,1200000,560,430,110," TL",0.4,1.5),T("OLAN",1360,230,GRN,0.9,1.2),N(0,3797000,1360,430,110," TL",1.2,1.8),Y("20 YIL",960,690,120,GOLD,0.2))),
  S("Cebinden 1 milyon 800 bin",C(T("KOYDUĞUN",560,230,BLU,0.1,1.2),N(0,1800000,560,430,110," TL",0.4,1.5),T("OLAN",1360,230,GRN,0.9,1.2),N(0,11302000,1360,430,110," TL",1.2,2.0),Y("30 YIL",960,690,120,GOLD,0.2))),
  S("Şaşırtıcı kısmı şu",C(O("unlem",960,360,1.9,0.1,dg="pulse"))),
  S("İlk 20 yılda 3,8 milyon",C(Y("İLK 20 YIL",600,300,90,BLU,0.1),N(0,3.8,600,470,150," MİLYON",0.4,1.4,None,1),Y("SON 10 YIL",1320,300,90,GRN,1.2),N(0,7.5,1320,470,150," MİLYON",1.5,1.6,GRN,1))),
  S("Yani paranın en büyük",C(O("para_yigini",960,470,1.0,0.1,b2=2.0,buyu=3.0),Y("EN BÜYÜK KISIM EN SONDA",960,720,80,GOLD,0.9))),
  S("Bu yüzden en değerli",C(Y("DAHA ÇOK PARA",560,330,90,RED,0.1),O("carpi",560,520,0.8,0.6),Y("DAHA ERKEN BAŞLA",1360,330,90,GRN,1.0),O("tik",1360,520,0.9,1.5))),
  S("Aynı aylık 5 bin lirayla",C(T("ERKEN: 11,3 MİLYON",560,420,GRN,0.2,1.3,"sol"),T("GEÇ: 3,8 MİLYON",1360,420,RED,1.0,1.3,"sag"),Y("10 YIL FARKI",960,690,100,GOLD,1.8))),
  S("Fark 7 milyondan",C(N(0,7,960,380,230," MİLYON+",0.1,1.4,RED),Y("SADECE 10 YIL GECİKTİĞİN İÇİN",960,650,70,[244,241,232],1.2))),
  S("Bir de bu kuralın",C(O("uyari",960,400,1.8,0.1),Y("DİKKAT",960,690,100,GOLD,0.6))),
  S("Gerçek hayatta getiri",C(O("grafik",960,430,1.8,0.1),Y("GETİRİ HER YIL AYNI DEĞİL",960,700,70,GOLD,1.0))),
  S("farklı yerlere dağıtmak",C(O("pasta",560,430,1.5,0.1),O("saat",1360,430,1.3,0.9),Y("DAĞIT · ACELE ETME",960,700,80,[244,241,232],1.4))),
  S("Kural 2: Zaman",C(Y("KURAL 2",960,280,130,BLU,0.1,"pop"),Y("ZAMAN, PARANIN ORTAĞI",960,480,90,[244,241,232],0.7),Y("ERKEN BAŞLA",960,640,120,GOLD,1.4)))]})
# ------------------------------------------------ 5 KURAL 3
sahneler.append({"etiket":"05 · KURAL 3: GELİRİNİ ARTIR","satirlar":[
 "İlk iki kural savunma gibiydi. Harcamayı kontrol et, birikeni çalıştır. Üçüncüsü hücum: Gelirini artır.",
 "Neden? Çünkü harcamanın bir tabanı var. Kira ödemek zorundasın, yemek yemek zorundasın, faturaları kapatmak zorundasın. Ne kadar akıllı olursan ol, bir yerden sonra daha fazla kesemezsin.",
 "Ama gelirinin bir tavanı yok. Bir yerden sonra zenginliği en çok hızlandıran şey, daha az harcamak değil daha çok kazanmak oluyor.",
 "Peki nasıl? Üç yol var.",
 "Birincisi: Beceri. Bir yabancı dil, satış, yazılım, tasarım, Excel, eğitmenlik... Beceri, gelirinin çarpanıdır. Aynı saati daha değerli hale getirir. Bugün öğrendiğin bir şey, 5 yıl sonra maaşını değiştirebilir.",
 "İkincisi: Ek gelir. Maaş tek yol değil. Hafta sonları yapabileceğin küçük bir iş, bir hizmet, serbest çalışma. Diyelim ki ayda sadece 5 bin lira ek gelir. Bunu Kural 2'ye bağlarsan, az önceki hesabın aynısı başlar: 30 yılda 11 milyon liralık bir birikim.",
 "Üçüncüsü: Kendi işin. Burada her şey büyük bir ofis, büyük sermaye demek değil. Çoğu iş küçük başlıyor: evde, telefonla, günde bir iki saatle. İşinin büyüdükçe değer kazanan bir şey olması var. Maaşının bir tavanı var, kendi işinin yok.",
 "Doğru söyleyeyim: Bu kural en zor olanı. İlk aylarda kazanç az olabilir, sabır ister, bazen hiç olmayabilir. Ama şunu unutma: İlk iki kuralı bir kere kurduktan sonra, bu kuralın her adımı sisteme çarpan olarak giriyor.",
 "Kural 3: Harcamanın tabanı var, gelirinin tavanı yok."],
 "plan":[
  S(None,C(Y("KURAL 3",960,260,170,GOLD,0.1,"pop"),Y("GELİRİNİ ARTIR",960,470,140,[244,241,232],0.6,"pop"),O("roket",960,650,0.8,1.1))),
  S("Üçüncüsü hücum",C(O("kalkan",560,420,1.5,0.1),Y("SAVUNMA",560,680,80,BLU,0.5),O("roket",1360,420,1.5,1.2),Y("HÜCUM",1360,680,80,GOLD,1.6))),
  S("Neden? Çünkü harcamanın",C(Y("HARCAMA",960,240,100,RED,0.1),A(300,560,1620,560,0.4,10,RED),Y("TABAN",960,640,90,RED,1.0))),
  S("Kira ödemek zorundasın",C(O("ev",560,430,1.3,0.1),O("market",960,430,1.3,0.6),O("belge",1360,430,1.3,1.1)),hv=["rent bills","paying bills"]),
  S("bir yerden sonra daha fazla",C(O("makas",960,400,1.2,0.1) if False else O("carpi",960,400,1.6,0.1),Y("DAHA FAZLA KESEMEZSİN",960,690,80,RED,0.6))),
  S("Ama gelirinin bir tavanı",C(Y("GELİR",960,240,100,GRN,0.1),A(500,680,1420,180,0.4,18,GRN),Y("TAVAN YOK",1300,560,100,GOLD,1.2,"pop"))),
  S("daha çok kazanmak oluyor",C(O("grafik_yukari",960,430,1.9,0.1,dg=None),Y("DAHA ÇOK KAZAN",960,700,100,GRN,0.8))),
  S("Peki nasıl",C(T("1",560,400,GRN,0.1,1.6),T("2",960,400,BLU,0.7,1.6),T("3",1360,400,GOLD,1.3,1.6))),
  S("Birincisi: Beceri",C(O("beyin",560,420,1.6,0.1),Y("BECERİ",1300,420,150,GRN,0.7,"pop"))),
  S("Bir yabancı dil",C(Y("YABANCI DİL",560,260,80,[244,241,232],0.1,"sol"),Y("SATIŞ",1360,260,80,[244,241,232],0.7,"sag"),Y("YAZILIM",560,470,80,[244,241,232],1.3,"sol"),Y("TASARIM",1360,470,80,[244,241,232],1.9,"sag"),Y("EXCEL",960,650,80,GOLD,2.5)),hv=["learning online","studying"]),
  S("Beceri, gelirinin çarpanıdır",C(Y("GELİR",560,430,110,[244,241,232],0.1),Y("×",960,430,200,GOLD,0.6,"pop"),Y("BECERİ",1360,430,110,GRN,1.0))),
  S("Bugün öğrendiğin bir şey",C(O("ampul",600,420,1.5,0.1),A(800,420,1100,420,0.6),O("grafik_yukari",1350,420,1.3,0.9),Y("5 YIL SONRA",960,690,80,GOLD,1.4))),
  S("İkincisi: Ek gelir",C(O("telefon",560,420,1.5,0.1),Y("EK GELİR",1300,420,150,BLU,0.7,"pop"))),
  S("Hafta sonları yapabileceğin",C(O("takvim",560,420,1.4,0.1),Y("HAFTA SONU",1300,330,80,[244,241,232],0.6),Y("KÜÇÜK İŞ",1300,480,110,GOLD,1.0)),hv=["freelance work","working from home"]),
  S("Diyelim ki ayda sadece",C(N(0,5000,960,360,200," TL / AY",0.2,1.4,GRN),Y("EK GELİR",960,570,80,[244,241,232],0.8))),
  S("Bunu Kural 2'ye",C(O("kasa",560,430,1.3,0.1),A(740,430,1050,430,0.5),O("bitki",1360,430,1.5,0.9))),
  S("30 yılda 11 milyon",C(N(0,11,960,400,260," MİLYON TL",0.1,1.6,GOLD),Y("30 YIL",960,680,100,[244,241,232],0.9))),
  S("Üçüncüsü: Kendi işin",C(O("dukkan",560,420,1.6,0.1),Y("KENDİ İŞİN",1300,420,130,GOLD,0.7,"pop"))),
  S("Çoğu iş küçük",C(O("laptop",560,430,1.5,0.1),O("telefon",960,430,1.2,0.7),O("ev",1360,430,1.2,1.3),Y("EVDE · TELEFONLA",960,690,80,GOLD,1.8)),hv=["small business","startup at home"]),
  S("Maaşının bir tavanı var",C(Y("MAAŞ: TAVAN VAR",560,330,70,RED,0.1,"sol"),O("carpi",560,520,0.8,0.6),Y("KENDİ İŞ: TAVAN YOK",1360,330,70,GRN,1.2,"sag"),O("tik",1360,520,0.9,1.7))),
  S("Doğru söyleyeyim",C(O("kisi",960,430,1.5,0.1,duygu="dusunceli"),Y("EN ZOR OLAN",960,700,90,RED,0.8))),
  S("İlk aylarda kazanç",C(O("saat",560,430,1.4,0.1),Y("SABIR",1300,430,150,GOLD,0.7))),
  S("Kural 3: Harcamanın",C(Y("KURAL 3",960,280,130,GOLD,0.1,"pop"),Y("HARCAMANIN TABANI VAR,",960,480,90,[244,241,232],0.7),Y("GELİRİN TAVANI YOK",960,620,110,GRN,1.4)))]})
# ------------------------------------------------ 6 BIRLESTIR
sahneler.append({"etiket":"06 · ÜÇÜNÜ BİRLEŞTİR","satirlar":[
 "Şimdi üçünü birleştirelim.",
 "Bir sistem düşün: Önce kazanırsın. Sonra kazandığının bir kısmını hemen ayırırsın. Sonra ayırdığını zamana bırakıp çalıştırırsın. Gelirin artınca ayırdığın da artar, ayırdığın arttıkça çalışan paran büyür.",
 "Bu sistemde biri eksikse hepsi yavaşlar. Ayırmıyorsan çalıştıracak paran olmaz. Çalıştırmıyorsan para eriyip gider. Gelirini artırmıyorsan her şey çok yavaş ilerler.",
 "Peki bugün ne yapacaksın? Büyük bir değişim gerekmiyor. Üç küçük adım yeter:",
 "Bir: Bu ay maaşın yattığı gün, gelirinin yüzde 10'unu ayır. Hemen. Harcamadan önce.",
 "İki: Seni en çok eritenin ne olduğunu bul. Plansız market mi, dışarıdan yemek mi, internet alışverişi mi? Sadece birini seç ve yarıya indir.",
 "Üç: Öğrenmek istediğin tek bir beceri seç ve haftada 3 saat ayır.",
 "Bu kadar. Bir yıl sonra bakıp kendine teşekkür edeceksin."],
 "plan":[
  S(None,C(O("kasa",420,330,1.2,0.1),O("bitki",960,330,1.2,0.5),O("roket",1500,330,1.2,0.9),Y("ÜÇÜ BİR ARADA",960,650,110,GOLD,1.3))),
  S("Önce kazanırsın",C(T("KAZAN",420,400,GRN,0.1,1.5),A(600,400,780,400,0.5),T("AYIR",960,400,BLU,0.9,1.5),A(1140,400,1320,400,1.3),T("ÇALIŞTIR",1500,400,GOLD,1.7,1.5))),
  S("Gelirin artınca",C(O("grafik_yukari",560,420,1.5,0.1,dg=None),O("kasa",960,420,1.3,0.7),O("para_yigini",1360,420,1.2,1.3,b2=1.9,buyu=3.0),Y("HER ŞEY BİRBİRİNİ BÜYÜTÜR",960,700,70,GOLD,2.0))),
  S("Bu sistemde biri eksikse",C(O("uyari",960,400,1.8,0.1),Y("BİRİ EKSİKSE HEPSİ YAVAŞLAR",960,690,80,RED,0.7))),
  S("Ayırmıyorsan çalıştıracak",C(T("AYIRMIYORSAN: PARA YOK",960,250,RED,0.1,1.2),T("ÇALIŞTIRMIYORSAN: PARA ERİR",960,450,RED,1.2,1.2),T("KAZANMIYORSAN: YAVAŞ",960,650,RED,2.4,1.2))),
  S("Peki bugün ne yapacaksın",C(O("hedef",960,400,1.7,0.1),Y("3 KÜÇÜK ADIM",960,690,110,GOLD,0.7))),
  S("Bir: Bu ay",C(T("1",420,400,GRN,0.1,1.5),Y("MAAŞ GELİNCE %10 AYIR",1080,400,80,[244,241,232],0.5),O("tik",1700,400,0.8,1.2))),
  S("İki: Seni en çok",C(T("2",420,400,BLU,0.1,1.5),Y("EN ÇOK ERİTENİ BUL, YARIYA İNDİR",1130,400,70,[244,241,232],0.5),O("tik",1760,400,0.8,1.4))),
  S("Üç: Öğrenmek istediğin",C(T("3",420,400,GOLD,0.1,1.5),Y("BİR BECERİ SEÇ, HAFTADA 3 SAAT",1130,400,70,[244,241,232],0.5),O("tik",1760,400,0.8,1.4))),
  S("Bu kadar",C(O("yildiz",960,380,1.9,0.1,dg="don"),Y("BİR YIL SONRA TEŞEKKÜR EDECEKSİN",960,690,70,GOLD,0.8)),hv=["sunrise","sunset city"])]})
# ------------------------------------------------ 7 KAPANIS
sahneler.append({"etiket":"07 · SON","satirlar":[
 "Zengin olmak zor mu? Çoğu zaman zor olan kuralı bilmek değil, onu sıkıcı ve sabırlı bir şekilde yıllarca sürdürmek. Ama bunu başaranlar şansa değil, sisteme güvendi.",
 "Bugün ilk adımı attığında, zaman senin için çalışmaya başlar.",
 "Peki seni durduran şey para mı, yoksa başlamamak mı?"],
 "plan":[
  S(None,C(O("kasa",760,400,1.3,0.1),O("bitki",1160,400,1.6,0.6),Y("SIKICI AMA ÇALIŞIYOR",960,690,80,GOLD,1.2)),hv=["city sunset","calm city sunset"]),
  S("Bugün ilk adımı",C(O("saat",960,400,1.9,0.1,dg="don"),Y("ZAMAN SENİN İÇİN ÇALIŞIR",960,690,80,GOLD,0.8))),
  S("Peki seni durduran",C(O("kisi",620,440,1.5,0.1,duygu="dusunceli"),O("soru",1300,420,1.6,0.7,dg="pulse"),Y("PARA MI, BAŞLAMAMAK MI?",960,700,80,GOLD,1.2)))]})

plan={"id":"zengin","kanal":"finans","foto_on":"zengin_",
 "baslik":"Zengin Olmak Zor mu? Bu 3 Kuralı Bildiğinde Fikrin Değişecek",
 "aciklama":"Zengin olmak zor mu? Kazandığından az harca, biriken parayı çalıştır, gelirini artır: zenginliğin üç basit kuralı ve bugün atabileceğin üç küçük adım.\n\nBölümler:\n0:00 Açılış\n\nBu videodaki rakamlar örnek hesaplardır, garanti değildir.\nKaynaklar: örnek hesaplamalar (aylık 5.000 TL, yıllık %10 varsayımı; 1.000 TL x 52 hafta = 52.000; 250 TL x 365 gün = 91.250; 5.000 TL x 12 ay = 60.000).",
 "etiketler":["zengin olmak","para biriktirme","bileşik getiri","finansal özgürlük","tasarruf","gelir artırma"],
 "muzik":"merak","outro_sn":8,"abone_ifadesi":"MGO Finans’a abone","sahneler":sahneler}
_AD=["Açılış","Neden zor sanıyoruz?","Kural 1: Kazandığından az harca","Kural 2: Parayı çalıştır","Kural 3: Gelirini artır","Üçünü birleştir","Son"]
for _s,_a in zip(sahneler,_AD): _s["bolum"]=_a
plan["yorum"]="Seni zenginlik yolunda durduran şey para mı, yoksa başlamamak mı? Yaz, birlikte bakalım."
json.dump(plan,open("/home/claude/mgo-robot/uzun_zengin.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(sahneler),sum(len(s["plan"]) for s in sahneler),sum(len(" ".join(s["satirlar"]).split()) for s in sahneler))
