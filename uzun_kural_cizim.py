# Zengin anlatim cizimleri: konusulan her seyi cizimle anlat (exec ile uzun_kural_uret.py icinden calisir; Y,O,T,N,A,GOLD.. hazir)
def KISI(x, y, bas=0.2, b=1.2, duygu=None, **k):
    d = dict(k); 
    if duygu: d["duygu"] = duygu
    return O("kisi", x, y, b=b, bas=bas, **d)

def DROP(x, y, n=3, bas=0.6, ara=0.55, b=0.7, dx=22):
    return [O("coin", x + (i - (n - 1) / 2) * dx, y, b=b, bas=bas + i * ara, g="dus", dg=None) for i in range(n)]

def GIT(n, x, y, x2, y2, bas=0.5, b=0.9, hs=1.6, **k):
    return O(n, x, y, b=b, bas=bas, g="fade", dg=None, x2=x2, y2=y2, hsure=hs, **k)

def ETK(m, x, y, r=WH, bo=46, bas=0.3):
    return Y(m, x, y, bo=bo, r=r, bas=bas)

PARA_HV = ["counting money", "cash"]
BANKA_HV = ["bank", "atm"]

YENI = {}
def S(an, o, hv=None):
    YENI[an] = (o, hv)

# ---- GIRIS
S("İlk maaşını aldığın", [O("banka", 480, 430, b=1.4), GIT("para", 700, 430, 1130, 430, bas=0.9, b=1.0, hs=1.8), KISI(1380, 430, bas=0.5, b=1.3), Y("İLK MAAŞ", 960, 160, bo=110, r=GOLD, bas=0.3), O("tik", 1380, 700, b=0.8, bas=2.8)], ["bank", "atm"])
S("Bankadan çıkıyorsun", [O("banka", 360, 420, b=1.3), GIT("kisi", 480, 430, 1050, 430, bas=0.4, b=1.2, hs=3.0), O("coin", 1450, 430, b=1.5, bas=3.4), Y("İLK KEZ KENDİ PARAN", 960, 760, bo=84, r=WH, bas=1.2)], ["cash", "wallet"])
S("Bir yandan özgürlük", [KISI(560, 430, b=1.4, duygu="dusunceli"), O("kalp", 960, 300, b=1.0, bas=0.8), Y("ÖZGÜRLÜK", 960, 160, bo=96, r=GRN, bas=0.4), O("soru", 1350, 420, b=1.6, bas=1.6), Y("“NE YAPACAĞIM BU PARAYLA?”", 960, 800, bo=54, r=GOLD, bas=2.0)], None)
S("Garip olan şu", [O("bina", 480, 420, b=1.3), Y("10 YIL OKUL", 480, 700, bo=60, r=WH, bas=0.5), O("bina", 1140, 420, b=1.3, bas=0.9), Y("ÜNİVERSİTE", 1140, 700, bo=60, r=WH, bas=1.3), O("belge", 1600, 420, b=1.2, bas=2.2), O("carpi", 1600, 420, b=1.3, bas=3.0), Y("PARA DERSİ: YOK", 960, 880, bo=84, r=RED, bas=3.0)], None)
S("Hep çalış", [KISI(380, 430, b=1.2), A(520, 430, 800, 430, bas=0.6), O("laptop", 960, 430, b=1.2, bas=0.9), A(1120, 430, 1380, 430, bas=1.6), O("para_yigini", 1560, 430, b=1.2, bas=2.0), Y("ÇALIŞ", 380, 700, bo=60, r=WH, bas=0.6), Y("ÜRET", 960, 700, bo=60, r=WH, bas=1.0), Y("KAZAN", 1560, 700, bo=60, r=GOLD, bas=2.0)], ["cash", "money"])
S("Sonra bir bakıyorsun", [O("takvim", 400, 420, b=1.3), O("para_yigini", 960, 430, b=1.3, b2=0.15, buyu=4.0, bas=0.8), O("bos_kasa", 1500, 430, b=1.3, bas=3.8), Y("AY SONU", 400, 700, bo=60, r=RED, bas=0.4), Y("CÜZDAN BOŞ", 1500, 700, bo=60, r=RED, bas=3.8), O("soru", 960, 250, b=0.9, bas=4.6)], ["empty wallet", "wallet"])
S("İyi haber şu", [O("kasa", 480, 430, b=1.3), A(680, 430, 1000, 430, bas=0.9), O("bitki", 1200, 430, b=1.4, bas=1.4), *DROP(480, 150, 3, bas=0.6, b=0.7), T("İYİ HABER", 960, 150, GRN, b=1.5), Y("ÇOK KAZANMAKLA DEĞİL,", 960, 780, bo=60, r=WH, bas=1.0), Y("DOĞRU KURALLARLA BAŞLAR", 960, 880, bo=64, r=GOLD, bas=2.0)], ["coins", "money"])
S("Birkaç basit kuralla", [*[O("tik", 330 + i * 210, 430, b=0.9, bas=0.4 + i * 0.7) for i in range(7)], *[Y(str(i + 1), 330 + i * 210, 640, bo=60, r=GOLD, bas=0.4 + i * 0.7) for i in range(7)], Y("7 BASİT KURAL", 960, 200, bo=130, r=GOLD, bas=0.2)], None)
S("Hepsi sade", [O("tik", 560, 420, b=1.5), O("hedef", 1360, 420, b=1.4, bas=0.8), Y("SADE", 560, 700, bo=80, r=WH, bas=0.4), Y("UYGULANABİLİR", 1360, 700, bo=60, r=GRN, bas=1.0)], None)

# ---- KURAL 1
PASTA = dict(veri=[0.5, 0.3, 0.2])
S("Birinci kural: elli", [Y("1", 330, 300, bo=300, r=GOLD), O("pasta", 1250, 440, b=2.0, bas=0.4, **PASTA), T("50 / 30 / 20", 560, 720, GOLD, b=1.7, bas=0.8)], ["salary", "money budget"])
S("Eline geçen paranın", [O("pasta", 430, 430, b=1.7, **PASTA), O("ev", 1040, 360, b=1.0, bas=0.6), O("market", 1330, 360, b=1.0, bas=1.0), O("belge", 1620, 360, b=0.9, bas=1.4), Y("KİRA", 1040, 560, bo=44, r=WH, bas=0.6), Y("MARKET", 1330, 560, bo=44, r=WH, bas=1.0), Y("FATURA", 1620, 560, bo=44, r=WH, bas=1.4), Y("%50 İHTİYAÇ", 1330, 760, bo=80, r=GOLD, bas=0.4)], ["supermarket", "shopping"])
S("Yüzde otuzu isteklere", [O("pasta", 430, 430, b=1.7, **PASTA), O("sepet", 1040, 360, b=1.0, bas=0.6), O("etiket", 1330, 360, b=1.0, bas=1.0), O("telefon", 1620, 360, b=0.9, bas=1.4), Y("ALIŞVERİŞ", 1040, 560, bo=44, r=WH, bas=0.6), Y("YEMEK", 1330, 560, bo=44, r=WH, bas=1.0), Y("KEYİF", 1620, 560, bo=44, r=WH, bas=1.4), Y("%30 İSTEK", 1330, 760, bo=80, r=GOLD, bas=0.4)], ["shopping", "credit card"])
S("Kalan yüzde yirmisi", [O("pasta", 430, 430, b=1.7, **PASTA), O("kasa", 1130, 400, b=1.2, bas=0.6), *DROP(1130, 150, 4, bas=1.0, ara=0.5), O("carpi", 1560, 400, b=0.9, bas=3.2), Y("BORÇ", 1560, 560, bo=44, r=RED, bas=3.2), Y("%20 GELECEK", 1330, 760, bo=80, r=GRN, bas=0.4), Y("BİRİKİM + BORÇ KAPATMA", 1330, 860, bo=44, r=GRI, bas=1.4)], ["coins", "piggy bank"])
S("Bir örnek: aylık", [Y("MAAŞ: 40.000 TL", 960, 160, bo=96, r=GOLD, bas=0.2), O("ev", 440, 420, b=1.2, bas=0.8), N(20000, 440, 640, bo=80, son=" TL", bas=0.9, say=1.6, r=WH), O("sepet", 960, 420, b=1.2, bas=1.8), N(12000, 960, 640, bo=80, son=" TL", bas=1.9, say=1.6, r=WH), O("kasa", 1480, 420, b=1.2, bas=2.8), N(8000, 1480, 640, bo=80, son=" TL", bas=2.9, say=1.6, r=GRN), Y("İHTİYAÇ", 440, 780, bo=50, r=GRI, bas=0.9), Y("İSTEK", 960, 780, bo=50, r=GRI, bas=1.9), Y("GELECEK", 1480, 780, bo=50, r=GRI, bas=2.9)], ["salary", "cash"])
S("Mantık çok basit", [O("para_yigini", 330, 430, b=1.4), A(500, 380, 780, 280, bas=0.8), A(500, 430, 780, 430, bas=1.0), A(500, 480, 780, 580, bas=1.2), O("ev", 960, 280, b=0.8, bas=1.2), O("sepet", 960, 430, b=0.8, bas=1.4), O("kasa", 960, 580, b=0.8, bas=1.6), Y("HER LİRANIN", 1450, 330, bo=80, r=WH, bas=0.4), Y("BİR ADRESİ VAR", 1450, 450, bo=80, r=GOLD, bas=1.2)], ["calculator", "money"])
S("Bu kural seni", [KISI(480, 430, b=1.3), O("tik", 960, 430, b=1.3, bas=0.8), O("hedef", 1400, 430, b=1.3, bas=1.4), A(620, 430, 820, 430, bas=0.6), A(1100, 430, 1260, 430, bas=1.2), Y("OTOMATİK HİZA", 960, 760, bo=84, r=WH, bas=0.6)], None)
S("Bir not: bu oranlar", [O("ev", 480, 420, b=1.0, b2=1.6, buyu=3.0), Y("KİRA YÜKSELİRSE", 480, 700, bo=50, r=WH, bas=0.3), A(700, 420, 1000, 420, bas=1.6), O("sepet", 1180, 420, b=1.2, b2=0.6, buyu=3.0, bas=1.8), Y("İSTEKLERDEN KIS", 1180, 700, bo=50, r=GOLD, bas=1.8), O("kasa", 1620, 420, b=1.1, bas=3.4), Y("%20'Yİ SIFIRLAMA", 1620, 700, bo=44, r=GRN, bas=3.4)], ["apartment", "bank"])

# ---- KURAL 2
S("İkinci kural: önce", [Y("2", 330, 300, bo=300, r=GOLD), KISI(1000, 440, b=1.3), O("kasa", 1450, 440, b=1.3, bas=0.8), GIT("para", 1150, 440, 1330, 440, bas=1.2, b=0.7, hs=1.2), T("ÖNCE KENDİNE ÖDE", 800, 750, GOLD, b=1.6, bas=0.4)], ["pay", "money"])
S("Çoğumuz maaş yatınca", [O("para_yigini", 330, 430, b=1.3), A(500, 430, 760, 430, bas=0.7), O("sepet", 930, 430, b=1.2, bas=1.0), A(1100, 430, 1360, 430, bas=1.7), O("bos_kasa", 1550, 430, b=1.2, bas=2.2), Y("MAAŞ", 330, 680, bo=50, r=WH, bas=0.3), Y("HARCA", 930, 680, bo=50, r=RED, bas=1.0), Y("KALAN: 0", 1550, 680, bo=50, r=RED, bas=2.2)], ["shopping", "credit card"])
S("Hiç kalmıyor", [O("bos_kasa", 960, 420, b=1.8, bas=0.3), O("carpi", 960, 420, b=1.8, bas=1.2), Y("“KALIRSA BİRİKTİRİRİM”", 960, 780, bo=64, r=WH, bas=0.3), Y("HİÇ KALMIYOR", 960, 900, bo=90, r=RED, bas=1.2)], ["empty wallet", "wallet"])
S("Kuralı tersine çevir", [O("para_yigini", 330, 430, b=1.3), A(500, 430, 760, 430, bas=0.6), O("kasa", 930, 430, b=1.3, bas=0.9), *DROP(930, 160, 3, bas=1.4), A(1100, 430, 1360, 430, bas=2.0), O("sepet", 1550, 430, b=1.2, bas=2.4), Y("1) MAAŞ", 330, 680, bo=48, r=WH, bas=0.3), Y("2) BİRİKİM", 930, 680, bo=48, r=GRN, bas=0.9), Y("3) HARCAMA", 1550, 680, bo=48, r=WH, bas=2.4)], ["bank transfer", "money"])
S("Mümkünse otomatik", [O("telefon", 480, 430, b=1.4), A(680, 430, 960, 430, bas=0.8), O("kasa", 1160, 430, b=1.3, bas=1.2), *DROP(1160, 160, 3, bas=1.8), O("saat", 1620, 430, b=1.0, bas=2.4), Y("OTOMATİK TALİMAT", 960, 780, bo=70, r=GOLD, bas=0.5)], ["phone", "bank"])
S("Yüzde on da olsa", [N(10, 480, 360, bo=260, on="%", r=GRN, say=1.6), O("para_yigini", 1050, 430, b=1.5, bas=0.8), A(1250, 430, 1480, 430, bas=1.6), O("kasa", 1640, 430, b=0.9, bas=2.0), Y("DA OLSA FARK EDER", 960, 800, bo=70, r=WH, bas=1.0)], ["coins", "cash"])
S("Gözünün görmediği para", [O("kasa", 560, 430, b=1.5), O("kilit", 560, 430, b=0.8, bas=1.0), KISI(1250, 430, b=1.4, bas=0.4), O("carpi", 1250, 250, b=0.7, bas=1.8), Y("GÖRMEDİĞİN PARA", 960, 780, bo=60, r=WH, bas=0.6), Y("HARCANMAZ", 960, 890, bo=96, r=GOLD, bas=1.4)], ["bank", "vault"])

# ---- KURAL 3 (acil durum fonu: temsili fon, oklarla cebe, olaylar)
S("Üçüncü kural: acil", [Y("3", 330, 300, bo=300, r=GOLD), O("kasa", 1150, 430, b=1.8, bas=0.5), *DROP(1150, 130, 4, bas=1.0), O("kalkan", 1560, 400, b=1.1, bas=2.6), T("ACİL DURUM FONU", 960, 780, GOLD, b=1.7, bas=0.5)], ["savings", "money"])
S("Hayat düzenli görünür", [O("ev", 560, 430, b=1.4), KISI(960, 430, b=1.2, bas=0.4), O("takvim", 1360, 430, b=1.2, bas=0.8), O("unlem", 960, 200, b=1.2, bas=3.2), Y("HAYAT DÜZENLİ GÖRÜNÜR", 960, 780, bo=76, r=WH, bas=0.4), Y("TA Kİ BEKLENMEDİK BİR ŞEY OLANA KADAR", 960, 880, bo=48, r=RED, bas=3.2)], None)
S("Telefon bozulur", [O("telefon", 380, 420, b=1.3), O("telefon_hata", 380, 420, b=1.3, bas=0.9, dongu="sarsinti"), Y("TELEFON BOZULUR", 380, 700, bo=44, r=WH, bas=0.4), O("bina", 960, 420, b=1.3, bas=2.0), O("carpi", 960, 420, b=1.3, bas=3.0), Y("İŞTEN ÇIKARILIRSIN", 960, 700, bo=44, r=RED, bas=2.0), O("kalp", 1540, 420, b=1.3, bas=4.2), O("unlem", 1640, 300, b=0.8, bas=5.0), Y("SAĞLIK HARCAMASI", 1540, 700, bo=44, r=WH, bas=4.2)], None)
S("İşte o an", [KISI(380, 430, b=1.3, duygu="dusunceli"), O("bos_kasa", 960, 430, b=1.3, bas=0.9), O("carpi", 960, 430, b=1.3, bas=1.5), A(1150, 430, 1360, 430, bas=2.0), O("kart", 1560, 430, b=1.2, bas=2.4), Y("FON YOKSA", 960, 700, bo=60, r=RED, bas=1.0), Y("KREDİ KARTI / BORÇ", 1250, 820, bo=60, r=RED, bas=2.4)], ["credit card", "debt"])
S("Kural şu: en az", [O("kasa", 440, 430, b=1.5), *DROP(440, 130, 4, bas=0.6), O("takvim", 1050, 430, b=1.3, bas=1.0), N(6, 1560, 400, bo=200, son=" AY", r=GOLD, bas=1.4, say=2.0), Y("3–6 AYLIK GİDER", 960, 790, bo=76, r=WH, bas=1.0)], ["savings", "coins"])
S("Kira, market, faturalar", [O("ev", 380, 430, b=1.3), O("market", 960, 430, b=1.3, bas=0.7), O("belge", 1540, 430, b=1.2, bas=1.4), Y("KİRA", 380, 700, bo=54, r=WH, bas=0.3), Y("MARKET", 960, 700, bo=54, r=WH, bas=0.7), Y("FATURA", 1540, 700, bo=54, r=WH, bas=1.4), Y("GELİR GİRMESE BİLE AYAKTA KAL", 960, 880, bo=50, r=GOLD, bas=3.0)], ["supermarket", "bills"])
S("Bu para yatırım", [O("kasa", 480, 430, b=1.5), O("kalkan", 480, 430, b=0.9, bas=0.9), O("grafik_yukari", 1200, 430, b=1.3, bas=1.4), O("carpi", 1200, 430, b=1.3, bas=2.2), Y("YATIRIM DEĞİL,", 960, 780, bo=70, r=WH, bas=1.4), Y("SİGORTA", 960, 890, bo=100, r=GRN, bas=2.2)], None)
S("O yüzden ihtiyaç", [O("kasa", 400, 430, b=1.4), Y("ACİL DURUM FONU", 400, 700, bo=44, r=GOLD, bas=0.3), GIT("para", 560, 430, 1200, 430, bas=1.2, b=1.0, hs=2.0), A(560, 560, 1120, 560, bas=0.8), KISI(1380, 430, b=1.3, bas=0.6), O("tik", 1560, 250, b=0.7, bas=3.4), Y("İHTİYAÇ OLUNCA", 1000, 640, bo=44, r=WH, bas=1.0), Y("HEMEN ULAŞILABİLİR • DEĞERİ DÜŞMEZ", 960, 880, bo=52, r=GRN, bas=2.6)], ["bank", "money"])
S("Diyelim ki aylık", [Y("AYLIK GİDER: 25.000", 960, 140, bo=80, r=WH, bas=0.2), O("kasa", 560, 470, b=1.0, b2=1.6, buyu=3.0, bas=1.0), *DROP(560, 160, 4, bas=1.0), Y("25.000 × 3 = 75.000", 1360, 340, bo=64, r=GOLD, bas=1.6), Y("25.000 × 6 = 150.000", 1360, 470, bo=64, r=GOLD, bas=2.8), Y("HEDEF FON: 75.000 – 150.000", 960, 880, bo=60, r=GRN, bas=3.6)], ["money", "savings"])

# ---- KURAL 4
S("Dördüncü kural: yetmeyen", [Y("4", 330, 300, bo=300, r=GOLD), O("buyutec", 1150, 430, b=1.6, bas=0.4), O("para", 1500, 430, b=1.2, bas=0.8), T("TAKİP EDİLMEYEN PARA", 960, 780, GOLD, b=1.5, bas=0.5)], ["money", "cash"])
S("Çoğumuz param yetmiyor", [KISI(520, 430, b=1.5, duygu="dusunceli"), O("bos_kasa", 1250, 430, b=1.3, bas=0.8), O("soru", 880, 220, b=1.0, bas=1.4), Y("“PARAM YETMİYOR”", 960, 800, bo=90, r=RED, bas=0.5)], ["empty wallet", "wallet"])
S("Ama bazen asıl", [O("para_yigini", 440, 430, b=1.5, b2=0.3, buyu=4.0, bas=0.4), A(640, 430, 1000, 430, bas=1.0), O("soru", 1150, 430, b=1.6, bas=1.6), O("buyutec", 1560, 430, b=1.4, bas=2.4), Y("PARA NEREYE GİDİYOR?", 960, 800, bo=76, r=GOLD, bas=0.6)], ["money", "cash"])
S("Basit bir test", [O("belge", 560, 440, b=1.7), Y("KİRA", 560, 330, bo=40, r=WH, bas=1.0), Y("MARKET", 560, 400, bo=40, r=WH, bas=1.7), Y("KAHVE", 560, 470, bo=40, r=WH, bas=2.4), Y("ABONELİK", 560, 540, bo=40, r=WH, bas=3.1), T("BASİT TEST", 1340, 340, GOLD, b=1.5, bas=0.4), Y("HARCAMALARI KÂĞIDA DÖK", 1340, 520, bo=50, r=WH, bas=1.0)], ["receipt", "bills"])
S("Her biri için", [KISI(480, 430, b=1.5, duygu="dusunceli"), O("konusma", 960, 260, b=1.5, bas=0.6), Y("“BİR AY DURDURSAM", 1300, 400, bo=56, r=WH, bas=0.8), Y("HAYATIM ALTÜST OLUR MU?”", 1300, 500, bo=56, r=GOLD, bas=1.6)], None)
S("Cevap hayır", [O("belge", 560, 430, b=1.4), O("carpi", 560, 430, b=1.4, bas=1.0), Y("İHTİYAÇ DEĞİL,", 1340, 360, bo=70, r=RED, bas=0.5), Y("ALIŞKANLIK", 1340, 490, bo=100, r=GOLD, bas=1.2)], ["credit card", "cash"])
S("Belki de kenara", [*[O("coin", 300 + i * 230, 440 + (i % 2) * 60, b=0.7, bas=0.3 + i * 0.35, g="dus", dg=None) for i in range(7)], Y("GÖRÜNMEYEN", 960, 760, bo=84, r=WH, bas=0.4), Y("KÜÇÜK HARCAMALAR", 960, 880, bo=84, r=GOLD, bas=1.2)], ["coins", "cash"])

# ---- KURAL 5
S("Beşinci kural: yetmiş", [Y("5", 330, 300, bo=300, r=GOLD), O("saat", 1150, 430, b=1.5, bas=0.4), O("para_yigini", 1560, 430, b=1.1, b2=1.6, buyu=3.0, bas=1.0), T("72 KURALI", 960, 780, GOLD, b=1.8, bas=0.5)], ["money", "coins"])
S("Paranın ne zaman", [O("para_yigini", 480, 440, b=1.0), A(680, 440, 1000, 440, bas=0.8), O("para_yigini", 1250, 440, b=1.6, bas=1.5), O("saat", 1640, 300, b=0.9, bas=2.0), Y("PARAM NE ZAMAN", 960, 780, bo=64, r=WH, bas=0.4), Y("İKİYE KATLANIR?", 960, 880, bo=84, r=GOLD, bas=1.4)], ["money", "cash"])
S("Yıllık getiriyi yetmiş", [Y("72", 560, 380, bo=240, r=GOLD, bas=0.3), Y("÷", 840, 380, bo=200, r=WH, bas=1.0), Y("GETİRİ", 1180, 380, bo=110, r=GRN, bas=1.3), Y("=", 1470, 380, bo=200, r=WH, bas=2.0), Y("YIL", 1660, 380, bo=110, r=GOLD, bas=2.3), O("saat", 960, 760, b=1.0, bas=2.6)], ["calculator", "money"])
S("Yıllık yüzde sekiz", [Y("72 ÷ 8 =", 480, 330, bo=96, r=WH, bas=0.3), N(9, 480, 540, bo=200, son=" YIL", r=GRN, bas=1.4, say=1.6), O("para_yigini", 1160, 430, b=1.0, bas=0.6), A(1330, 430, 1480, 430, bas=1.6), O("para_yigini", 1640, 430, b=1.6, bas=2.0), Y("×2", 1640, 700, bo=80, r=GOLD, bas=2.3)], ["money", "growth"])
S("Yüzde on ikiyle", [Y("72 ÷ 12 =", 480, 330, bo=96, r=WH, bas=0.3), N(6, 480, 540, bo=200, son=" YIL", r=GRN, bas=1.0, say=1.2), O("grafik_yukari", 1250, 430, b=1.5, bas=0.8), Y("DAHA HIZLI", 1250, 720, bo=60, r=GOLD, bas=1.6)], ["stock", "graph"])
S("Kolay, değil mi", [O("tik", 960, 430, b=1.8, bas=0.3), Y("KOLAY DEĞİL Mİ?", 960, 780, bo=84, r=GOLD, bas=0.8)], None)
S("Bu kural, enflasyonu", [O("market", 480, 430, b=1.4), O("etiket", 1000, 430, b=1.0, b2=1.8, buyu=4.0, bas=0.8), O("grafik_yukari", 1500, 430, b=1.2, bas=1.5), T("ENFLASYON", 960, 160, RED, b=1.5, bas=0.4), Y("FİYATLAR ARTIYOR", 960, 780, bo=64, r=WH, bas=1.0)], ["supermarket", "prices"])
S("Diyelim ki yıllık", [N(30, 480, 400, bo=260, on="%", r=RED, bas=0.4, say=1.6), O("etiket", 1150, 430, b=1.0, b2=1.9, buyu=4.0, bas=0.8), A(1350, 430, 1500, 430, bas=1.4), O("etiket", 1650, 430, b=1.9, bas=1.8), Y("YILLIK ENFLASYON (ÖRNEK)", 960, 800, bo=54, r=WH, bas=1.0)], ["price tags", "supermarket"])
S("Parayı hiç değerlendirmeden", [O("para_yigini", 520, 430, b=1.7, b2=0.55, buyu=5.0, bas=0.5), A(800, 430, 1100, 430, bas=1.0), O("saat", 1300, 430, b=1.2, bas=1.4), Y("≈ 2,5 YIL", 1300, 700, bo=60, r=RED, bas=1.8), Y("ALIM GÜCÜ YARIYA İNER", 960, 860, bo=70, r=RED, bas=2.4)], ["money", "cash"])
S("Yani yastığın altındaki", [O("para_yigini", 560, 430, b=1.6, b2=0.5, buyu=5.0, bas=0.4), Y("YASTIK ALTINDAKİ PARA", 1340, 360, bo=60, r=WH, bas=0.5), Y("DURMUYOR, ERİYOR", 1340, 500, bo=76, r=RED, bas=1.2)], ["money", "cash"])
S("Burada rakam örnektir", [O("belge", 560, 430, b=1.5), O("buyutec", 960, 430, b=1.3, bas=0.8), T("RAKAM ÖRNEKTİR", 1400, 330, GRI, b=1.4, bas=0.4), Y("GÜNCEL ENFLASYON: TÜİK", 1400, 520, bo=48, r=WH, bas=1.0)], None)

# ---- KURAL 6
S("Altıncı kural: borç", [Y("6", 330, 300, bo=300, r=GOLD), O("kart", 1150, 430, b=1.6, bas=0.4), O("para_yigini", 1560, 430, b=0.7, b2=1.4, buyu=5.0, bas=1.2), T("BORÇ KURALI", 960, 780, GOLD, b=1.8, bas=0.5)], ["credit card", "debt"])
S("Kredi kartı güvence", [O("kart", 480, 430, b=1.5), O("kalkan", 1000, 430, b=1.4, bas=0.8), O("carpi", 1000, 430, b=1.4, bas=1.5), Y("GÜVENCE DEĞİL,", 1500, 380, bo=64, r=WH, bas=0.5), Y("BORÇ", 1500, 520, bo=130, r=RED, bas=1.2)], ["credit card", "payment"])
S("Asgari tutarı ödediğinde", [O("kart", 420, 430, b=1.3), GIT("coin", 600, 430, 880, 430, bas=0.7, b=0.6, hs=1.3), O("tik", 960, 300, b=0.8, bas=1.8), O("para_yigini", 1200, 440, b=0.6, b2=1.6, buyu=6.0, bas=1.0), O("grafik_yukari", 1600, 430, b=1.1, bas=2.4), Y("ASGARİ ÖDEME", 420, 700, bo=44, r=WH, bas=0.4), Y("KALAN BORCA FAİZ İŞLER", 1400, 760, bo=56, r=RED, bas=2.0)], ["credit card", "bills"])
S("Kural basit: kartı", [O("kart", 480, 430, b=1.4), O("takvim", 1000, 430, b=1.3, bas=0.7), O("tik", 1500, 430, b=1.4, bas=1.5), A(680, 430, 840, 430, bas=0.6), A(1180, 430, 1340, 430, bas=1.2), Y("AY SONU", 1000, 700, bo=54, r=WH, bas=0.7), Y("TAMAMEN KAPAT", 1250, 860, bo=76, r=GRN, bas=1.5)], ["credit card", "bank"])
S("Kapatamıyorsan", [O("kart", 560, 430, b=1.4), O("carpi", 560, 430, b=1.4, bas=1.2), O("sepet", 1200, 430, b=1.3, bas=0.5), O("carpi", 1200, 430, b=1.3, bas=1.8), Y("KAPATAMIYORSAN,", 960, 780, bo=64, r=WH, bas=0.4), Y("O HARCAMAYI YAPMA", 960, 890, bo=76, r=RED, bas=1.2)], ["credit card", "shopping"])
S("Taksitli alışverişte", [O("sepet", 440, 430, b=1.3), O("sutun", 1060, 430, b=1.3, bas=0.8, veri=[0.25, 0.25, 0.25, 0.25, 0.25]), O("kasa", 1560, 430, b=1.2, bas=1.6), Y("TAKSİTLER", 960, 160, bo=84, r=WH, bas=0.3), Y("GELİRİNİN MAKUL BİR KISMINI GEÇMESİN", 960, 800, bo=56, r=GOLD, bas=1.0)], ["shopping", "credit card"])
S("Enflasyonlu ülkede", [O("saat", 480, 430, b=1.3), A(680, 430, 920, 430, bas=0.8), O("unlem", 1100, 430, b=1.4, bas=1.4), O("kart", 1560, 430, b=1.2, bas=1.8), Y("TAKSİT ZAMANLA HAFİFLER AMA", 960, 760, bo=50, r=WH, bas=0.4), Y("BUGÜN SENİ ZORLAYAN ÖDEME SIKIŞTIRABİLİR", 960, 860, bo=52, r=RED, bas=2.0)], ["bills", "payment"])

# ---- KURAL 7
S("Yedinci kural: erken", [Y("7", 330, 300, bo=300, r=GOLD), O("kartopu", 1250, 430, b=0.8, b2=1.9, buyu=6.0, bas=0.4), T("ERKEN BAŞLA", 960, 780, GOLD, b=1.8, bas=0.5)], ["money", "coins"])
S("En güçlü kural", [O("kartopu", 560, 440, b=0.7, b2=2.0, buyu=6.0, bas=0.3), A(900, 440, 1250, 440, bas=1.0), O("para_yigini", 1500, 440, b=1.7, bas=1.6), Y("BİLEŞİK GETİRİ", 960, 820, bo=80, r=GOLD, bas=0.6)], ["money", "growth"])
S("Bileşik getiri dediğimiz", [O("para_yigini", 440, 430, b=1.2), A(640, 430, 880, 430, bas=0.8), O("para_yigini", 1060, 430, b=1.4, bas=1.2), O("para_yigini", 1060, 430, b=1.4, bas=1.2), O("bitki", 1560, 430, b=1.5, bas=1.8), Y("KAZANCIN DA KAZANÇ GETİRMESİ", 960, 800, bo=60, r=GOLD, bas=0.5)], ["money", "coins"])
S("Bir örnek: her", [O("takvim", 400, 430, b=1.3), O("kasa", 1000, 430, b=1.4, bas=0.6), *DROP(1000, 150, 5, bas=0.8, ara=0.7), Y("HER AY 1.000 LİRA", 1450, 360, bo=60, r=WH, bas=0.4), Y("YILLIK %10 (VARSAYIM)", 1450, 470, bo=44, r=GOLD, bas=1.2), T("GARANTİ DEĞİL", 1450, 600, GRI, b=1.0, bas=2.4)], ["coins", "savings"])
S("Bu bir varsayım", [O("hedef", 560, 430, b=1.5), O("unlem", 1200, 430, b=1.3, bas=0.8), T("VARSAYIM", 960, 780, GRI, b=1.8, bas=0.4), Y("GARANTİ DEĞİL", 960, 890, bo=60, r=WH, bas=1.0)], ["calculator", "numbers"])
S("On yılda cebinden", [O("sutun", 560, 430, b=1.4, veri=[0.15, 0.3, 0.5, 0.7, 1.0]), Y("10 YIL", 560, 160, bo=80, r=WH, bas=0.3), Y("CEBİNDEN: 120.000", 560, 760, bo=44, r=GRI, bas=0.6), N(204845, 1330, 400, bo=120, son=" LİRA", r=GRN, bas=1.0, say=1.8), Y("HESAPTA", 1330, 260, bo=54, r=WH, bas=0.8)], ["stock", "graph"])
S("Yirmi yılda iki", [O("grafik_yukari", 560, 430, b=1.6), Y("20 YIL", 560, 160, bo=80, r=WH, bas=0.3), Y("CEBİNDEN: 240.000", 560, 760, bo=44, r=GRI, bas=0.6), N(759369, 1330, 400, bo=120, son=" LİRA", r=GRN, bas=1.0, say=2.2), Y("HESAPTA", 1330, 260, bo=54, r=WH, bas=0.8)], ["investment", "growth"])
S("Fark, yatırdığın", [O("para_yigini", 480, 440, b=1.0), Y("YATIRDIĞIN", 480, 700, bo=44, r=GRI, bas=0.3), O("para_yigini", 1060, 440, b=2.0, bas=1.0), Y("HESAPTAKİ", 1060, 700, bo=44, r=GRN, bas=1.0), O("saat", 1600, 440, b=1.3, bas=1.8), Y("FARK ZAMANDAN", 1450, 860, bo=70, r=GOLD, bas=2.0)], ["money", "cash"])
S("Bu yüzden paran", [KISI(480, 430, b=1.3), O("saat", 960, 430, b=1.3, bas=0.8), O("para_yigini", 1450, 430, b=1.2, b2=1.9, buyu=5.0, bas=1.4), Y("“PARAN ÇOKSA BAŞLA”", 960, 150, bo=64, r=RED, bas=0.3), Y("BAŞLA Kİ ZAMAN SENİN İÇİN ÇALIŞSIN", 960, 840, bo=64, r=GOLD, bas=1.8)], ["money", "growth"])

# ---- KAPANIS
S("Kısaca özetleyelim", [*[O("tik", 330 + i * 210, 330, b=0.7, bas=0.5 + i * 1.0) for i in range(7)], Y("50/30/20 • ÖNCE KENDİNE ÖDE • ACİL DURUM FONU • TAKİP", 960, 600, bo=44, r=WH, bas=1.0), Y("72 KURALI • BORÇ • ERKEN BAŞLA", 960, 700, bo=44, r=GOLD, bas=4.5)], ["checklist", "money"])
S("Bu yedi kuralın", [Y("7 KURAL", 560, 400, bo=150, r=GOLD), O("kasa", 1350, 430, b=1.4, bas=0.8), O("carpi", 1350, 430, b=1.4, bas=2.2), Y("TEK BAŞINA ZENGİN ETMEZ", 960, 800, bo=60, r=WH, bas=1.0)], ["money", "cash"])
S("Ama hepsi seni", [O("belge", 480, 430, b=1.3), A(680, 430, 1000, 430, bas=0.7), O("hedef", 1250, 430, b=1.5, bas=1.2), Y("PLANSIZLIKTAN ÇIKARIR", 960, 800, bo=80, r=GRN, bas=0.6)], None)
S("Finansal özgürlük, çok", [KISI(480, 430, b=1.3), O("saat", 960, 430, b=1.2, bas=0.7), O("kasa", 1450, 430, b=1.3, bas=1.2), Y("ÖZGÜRLÜK = DAVRANIŞ", 960, 160, bo=84, r=GOLD, bas=0.3), Y("ZAMAN + SABIR", 960, 800, bo=70, r=WH, bas=1.2)], ["money", "bank"])
S("Bu bir genel", [O("belge", 560, 430, b=1.5), T("GENEL BİLGİDİR", 1300, 380, GRI, b=1.4, bas=0.4), Y("YATIRIM TAVSİYESİ DEĞİLDİR", 1300, 540, bo=48, r=WH, bas=0.9)], None)
S("Şimdi sana bir", [O("soru", 560, 430, b=1.7), O("tik", 1000, 430, b=1.2, bas=1.2), Y("HANGİSİ SENDE", 1400, 360, bo=76, r=WH, bas=0.6), Y("EN EKSİK?", 1400, 500, bo=110, r=GOLD, bas=1.2)], None)
S("Yorumlara yaz", [O("konusma", 960, 400, b=1.8, bas=0.3), Y("YORUMLARA YAZ", 960, 800, bo=120, r=GOLD, bas=0.5)], None)
S("Bazen yıllardır aradığın", [O("ampul", 960, 400, b=1.8, bas=0.3), Y("CEVAP BAZEN TEK SATIRDA", 960, 780, bo=64, r=WH, bas=1.0)], None)

def UYGULA(sahneler):
    kullanilan = set()
    for sc in sahneler:
        for sh in sc["plan"]:
            if sh["an"] in YENI:
                o, hv = YENI[sh["an"]]
                _ys = sorted([_e for _e in o if _e.get("n") == "yazi" and _e.get("y", 0) > 640], key=lambda e: -e["y"])   # alttan yukari
                _alt = 825
                for _e in _ys:
                    _e["y"] = min(_e["y"], _alt)
                    _alt = _e["y"] - int(_e.get("boyut", 50) * 1.25) - 8   # alt yazi ile ve birbiriyle cakismasin
                sh["cizim"]["ogeler"] = o
                kullanilan.add(sh["an"])
                if hv:
                    sh["hv"] = list(hv); sh["yedek"] = "genel"
                else:
                    sh.pop("hv", None); sh["g"] = "genel"
                if "kart" in sh: sh.pop("kart")
    eksik = [a for a in YENI if a not in kullanilan]
    if eksik: raise SystemExit(f"cizim anchor eslesmedi: {eksik}")
