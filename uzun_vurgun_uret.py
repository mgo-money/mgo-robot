"""Uzun video 'vurgun': Thodex + Ciftlik Bank + Banker Kastelli. uzun_vurgun.json uretir.
Gorsel kurali: fotograf/klip ARKADA, hareketli cizim/rakam/harita USTTE; yazi-cizim-gorsel birbirine binmez
(fotograf karti bir yanda, cizimler bos yanda)."""
import json

GOLD = [255, 196, 46]; RED = [226, 72, 61]; GRN = [64, 160, 100]; BLU = [96, 140, 230]; WH = [244, 241, 232]; GRI = [160, 170, 185]
LZ, RZ = 500, 1420          # cizim bolgesi merkezleri: foto 'sag' ise sol bolge (500), foto 'sol' ise sag bolge (1420)
IST = [28.97, 41.0]


def Y(m, x, y, bo=90, r=None, bas=0.3, g="fade"):
    d = {"n": "yazi", "metin": m, "x": x, "y": y, "boyut": bo, "bas": bas, "giris": g}
    if r:
        d["renk"] = r
    return d


def O(n, x, y, b=1.2, bas=0.2, g="pop", dg="bob", **k):
    d = {"n": n, "x": x, "y": y, "b": b, "bas": bas, "giris": g}
    if dg:
        d["dongu"] = dg
    d.update(k)
    return d


def T(m, x, y, r, bas=0.3, b=1.2, g="pop"):
    return {"n": "etiket", "metin": m, "x": x, "y": y, "b": b, "renk": r, "bas": bas, "giris": g}


def N(bit, x, y, bo=170, son="", bas=0.3, say=1.8, r=None, on="", ond=0):
    d = {"n": "sayi", "bas_deger": 0, "bit": bit, "son_ek": son, "on": on, "x": x, "y": y, "boyut": bo, "sayma": say,
         "bas": bas, "giris": "fade", "ondalik": ond}
    if r:
        d["renk"] = r
    return d


def A(x, y, x2, y2, bas=0.5, k=18, r=None):
    d = {"n": "ok", "x": x, "y": y, "x2": x2, "y2": y2, "bas": bas, "kalinlik": k}
    if r:
        d["renk"] = r
    return d


def HARITA(bolge, vurgu, rotalar, kutu=(130, 110, 1660, 640), bolge2=None, gecis=4.0, bas=0.0):
    d = {"n": "harita", "kutu": list(kutu), "bolge": bolge, "vurgu": vurgu, "rotalar": rotalar, "bas": bas}
    if bolge2:
        d["bolge2"], d["gecis"] = bolge2, gecis
    return d


def TR(bas=0.1, etiket=True):
    v = {"ulke": "792", "renk": GOLD, "bas": bas}
    if etiket:
        v.update(etiket="TÜRKİYE", yer=[34, 39.3], boyut=24)
    return v


def ZAMAN(olaylar, y=420, gen=1300):
    return {"n": "zaman", "x": 960, "y": y, "gen": gen, "olaylar": olaylar}


def S(an=None, g=None, hv=None, o=None, h="zi", odak=None, karart=0.14):
    d = {}
    if an:
        d["an"] = an
    if hv:
        d["hv"] = hv
        d["yedek"] = "genel"
    if g:
        d["g"] = g
    if o:
        d["cizim"] = {"ogeler": o, "kamera": [1.0, 1.03]}
        if karart != 0.14:
            d["karart"] = karart
        if not (g or hv):
            d["g"] = "genel"
    if h != "zi":
        d["h"] = h
    if odak:
        d["odak"] = odak
    return d


sahneler = []

# ------------------------------------------------------------------ 1 ACILIS
sahneler.append({
    "bolum": "Açılış", "etiket": "01 · AÇILIŞ",
    "satirlar": [
        "Bir sabah uyanıyorsun. Hesabına giriyorsun. Ekranda tek bir cümle: Geçici olarak kapatıldı.",
        "Birikimin içeride. Borsanın sahibi ise çoktan başka bir ülkede. Seni aramıyor. Telefonunu açmıyor. Gitti.",
        "Bu sahne Türkiye'de üç kez yaşandı. Üç adam. Yüz binlerce insan. Milyarlarca dolar. Mahkemeler ikisine toplam 56 bin yıldan fazla hapis verdi. Ama mağdurların büyük bölümü parasını geri alamadı.",
        "Ve en kötüsü şu: Bu üç felaketin hepsinde kurbanlar, aynı hatayı yaptı. Hâlâ yapan çok kişi var.",
        "Videonun sonunda o hatayı göstereceğim. Önce en yeni olandan başlayalım.",
    ],
    "plan": [
        S(hv=["laptop screen", "computer screen"], o=[O("ekran_kapali", 960, 400, b=1.9)]),
        S("Birikimin içeride", hv=["bank vault", "safe"], o=[O("bos_kasa", 960, 400, b=1.6)]),
        S("Seni aramıyor", hv=["phone call", "smartphone"], o=[O("telefon", 700, 400, b=1.5), O("carpi", 1250, 400, b=1.1, bas=0.7)]),
        S("Gitti", hv=["airplane takeoff", "airport runway"],
          o=[O("ucak", 300, 420, b=1.5, dg=None, g="fade", x2=1620, y2=300, hsure=3.5)]),
        S("Bu sahne", g="genel", o=[O("kisi", 560, 400, b=1.1, bas=0.2, duygu="dusunceli"), O("kisi", 960, 400, b=1.1, bas=0.7, duygu="dusunceli"),
                                    O("kisi", 1360, 400, b=1.1, bas=1.2, duygu="dusunceli"), Y("3 ADAM", 960, 690, bo=130, r=GOLD, bas=1.6)]),
        S("Yüz binlerce", hv=["crowd people", "people walking"], o=[O("kullanici_kalabalik", 620, 420, b=1.6), Y("YÜZ BİNLERCE", 1330, 360, bo=96, r=WH, bas=0.6),
                                                                Y("İNSAN", 1330, 480, bo=96, r=WH, bas=0.9)]),
        S("Milyarlarca dolar", hv=["money", "banknotes"], o=[O("para_yigini", 560, 400, b=1.1), O("para_yigini", 960, 400, b=1.1, bas=0.5),
                                                              O("para_yigini", 1360, 400, b=1.1, bas=0.9), Y("MİLYARLARCA DOLAR", 960, 690, bo=100, r=GOLD, bas=1.3)]),
        S("Mahkemeler ikisine", g="genel", o=[N(56000, 960, 230, bo=210, son=" YIL", r=RED), O("terazi", 560, 580, b=0.9, bas=1.2), O("tokmak", 1360, 580, b=0.9, bas=1.6)]),
        S("Ama mağdurların", hv=["empty wallet", "worried man"], o=[O("bos_kasa", 560, 420, b=1.3), Y("BÜYÜK BÖLÜMÜ", 1340, 360, bo=84, r=RED, bas=0.5),
                                                                       Y("GERİ ALAMADI", 1340, 480, bo=84, r=RED, bas=0.9)]),
        S("Ve en kötüsü", g="genel", o=[O("uyari", 960, 380, b=1.5), Y("AYNI HATA", 960, 680, bo=130, r=GOLD, bas=0.6)]),
        S("Videonun sonunda", hv=["question mark", "mystery"], o=[O("soru", 960, 390, b=1.7), Y("HANGİ HATA?", 960, 690, bo=120, r=GOLD, bas=0.5)]),
        S("Önce en yeni", g="genel", o=[Y("EN YENİSİNDEN", 960, 330, bo=120, r=WH), Y("BAŞLIYORUZ", 960, 500, bo=140, r=GOLD, bas=0.7)]),
    ]})

# ------------------------------------------------------------------ 2 THODEX: KURULUS
sahneler.append({
    "bolum": "Thodex", "etiket": "02 · THODEX",
    "satirlar": [
        "İlk hikâye, hepimizin hatırladığı.",
        "20 Eylül 2017. Sadece 400 bin liralık sermayeyle Koineks adında bir şirket kuruluyor. Türkiye'nin ilk kripto para borsalarından biri. Kurucusu: Faruk Fatih Özer. Genç, kendinden emin, kamera karşısında rahat biri.",
        "2020'de şirketin adı değişiyor: Thodex.",
        "Ve büyüyor. Hem de çok hızlı.",
        "Kasım 2020'de toplam işlem hacmi yaklaşık 3 milyar dolara çıkıyor. Kullanıcı sayısı 391 bini buluyor. Neredeyse 400 bin kişi, parasını bu borsada tutuyor.",
    ],
    "plan": [
        S(g="ofis_sag", o=[T("İLK HİKÂYE", LZ, 330, GOLD, b=1.5), O("buyutec", LZ, 590, b=1.0, bas=0.6)]),
        S("20 Eylül", g="thodex_ozer_sol", o=[O("takvim", RZ, 330, b=1.2, metin="20", ay="EYLÜL 2017"), N(400000, RZ, 590, bo=96, son=" LİRA", bas=0.8)]),
        S("Kurucusu Faruk", g="ofis_sag", h="sol", o=[T("KURUCU", LZ, 330, GOLD, b=1.5), Y("GENÇ • KENDİNDEN EMİN", LZ, 560, bo=46, r=WH, bas=0.8)]),
        S("2020'de", g="thodex_logo_sol", o=[T("KOİNEKS", RZ, 250, GRI, b=1.3), A(RZ, 340, RZ, 460, k=20, r=GOLD, bas=0.6), T("THODEX", RZ, 590, BLU, b=1.5, bas=1.0)]),
        S("Ve büyüyor", hv=["stock market chart", "trading graph"], o=[O("grafik_yukari", 960, 400, b=1.7)]),
        S("Kasım 2020'de", hv=["finance dollar", "money counting"], o=[N(3, 960, 260, bo=210, son=" MİLYAR $"), T("İŞLEM HACMİ", 960, 520, GOLD, b=1.3, bas=0.9)]),
        S("Kullanıcı sayısı", hv=["people crowd", "crowd walking"], o=[N(391000, 960, 240, bo=180, son=" KULLANICI"), O("kullanici_kalabalik", 960, 570, b=1.0, bas=0.6)]),
    ]})

# ------------------------------------------------------------------ 3 THODEX: DOGECOIN
sahneler.append({
    "satirlar": [
        "2021'in başında kripto dünyasında büyük bir heyecan var. Espri olarak çıkan Dogecoin birden herkesin konuştuğu bir yatırım oluyor.",
        "Thodex bu heyecanı kullanıyor. Bir kampanya duyuruyor: yeni üye olan herkese bedava Dogecoin verilecek.",
        "Toplam 4 milyon Dogecoin dağıtılacak. Kampanya 15 Mart ile 15 Nisan 2021 arasında sürüyor. Binlerce kişi akın ediyor. Üye oluyor, para yatırıyor. Borsa her gün daha da kalabalıklaşıyor.",
        "Burada küçük bir detay var. Bedava dağıtılan şey para değil, bir davet. Yeni gelen herkes, parasını borsanın kasasına yatırıyor. Kasa büyüdükçe, borsa daha da güvenilir görünüyor.",
    ],
    "plan": [
        S(hv=["bitcoin", "cryptocurrency coin"], o=[O("altin", 960, 400, b=1.5, adet=4), T("DOGECOIN", 960, 640, GOLD, b=1.5, bas=0.7)]),
        S("Thodex bu heyecanı", g="thodex_logo_sag", o=[T("BEDAVA", LZ, 330, GRN, b=1.6), O("altin", LZ, 590, b=1.0, bas=0.7, adet=2)]),
        S("Toplam 4 milyon", hv=["coins falling", "gold coins"], o=[N(4000000, 960, 220, bo=160, son=" DOGE"), O("takvim", 600, 520, b=0.95, metin="15", ay="MART 2021", bas=0.9),
                                                                   A(760, 520, 1160, 520, bas=1.4), O("takvim", 1320, 520, b=0.95, metin="15", ay="NİSAN 2021", bas=1.6)]),
        S("Binlerce kişi", hv=["crowd people", "queue people"], o=[O("kullanici_kalabalik", 960, 430, b=1.7), Y("AKIN ETTİ", 960, 710, bo=100, r=GOLD, bas=0.8)]),
        S("Burada küçük", g="genel", o=[O("kullanici_kalabalik", 420, 420, b=1.1), A(600, 420, 820, 420, bas=0.8), O("kasa", 1000, 420, b=1.1, bas=1.2),
                                       Y("BEDAVA DEĞİL, BİR DAVET", 960, 690, bo=76, r=GOLD, bas=1.8)]),
    ]})

# ------------------------------------------------------------------ 4 THODEX: 20 NISAN
sahneler.append({
    "satirlar": [
        "Sonra 20 Nisan 2021 geliyor. Kripto dünyasında bu gün Doge Günü olarak biliniyor. Dogecoin o gün yaklaşık yüzde 20 yükseliyor. Herkes kâr etmek istiyor. Alıyor, satıyor, parasını çekmeye çalışıyor.",
        "Kripto için en hareketli günlerden biri. Herkes aynı anda parasını çekmek istiyor. Tam o anda sistem duruyor.",
        "Ama Thodex'te işlemler donuyor.",
        "Şirket bir açıklama yapıyor. Sisteme siber saldırı olduğunu söylüyor ve işlemleri durduruyor.",
        "Ertesi gün, 21 Nisan'da, sitede şu yazıyor: Geçici olarak kapatıldı.",
        "İnsanlar hesaplarına giremiyor. Müşteri hizmetlerine ulaşamıyor. Para çekemiyor.",
        "Bir saat geçiyor. Bir gün. Bir hafta.",
    ],
    "plan": [
        S(hv=["stock market screen", "trading chart"], o=[O("takvim", 960, 340, b=1.4, metin="20", ay="NİSAN 2021"), T("DOGE GÜNÜ", 960, 620, GOLD, b=1.5, bas=0.7)]),
        S("Dogecoin o gün", hv=["bitcoin chart", "crypto chart"], o=[O("grafik_yukari", 960, 360, b=1.5), N(20, 960, 650, bo=120, on="%", r=GRN, bas=0.8)]),
        S("Kripto için en", g="genel", o=[Y("HERKES AYNI ANDA", 960, 320, bo=100, r=WH), Y("PARA ÇEKMEK İSTİYOR", 960, 480, bo=100, r=GOLD, bas=0.9)]),
        S("Ama Thodex'te", g="genel", o=[O("uyari", 960, 380, b=1.5), Y("İŞLEMLER DONDU", 960, 680, bo=120, r=RED, bas=0.6)]),
        S("siber saldırı", hv=["hacker", "cyber attack"], o=[O("kilit", 960, 390, b=1.4), Y("\"SİBER SALDIRI\"", 960, 670, bo=96, r=RED, bas=0.6)]),
        S("Ertesi gün", hv=["laptop", "computer screen"], o=[O("ekran_kapali", 960, 400, b=1.9)]),
        S("İnsanlar hesaplarına", g="genel", o=[O("telefon_hata", 560, 410, b=1.5), O("soru", 1360, 410, b=1.0, bas=0.8), Y("PARA ÇEKİLEMİYOR", 1340, 640, bo=60, r=RED, bas=1.2)]),
        S("Bir saat", hv=["clock time lapse", "clock"], o=[ZAMAN([{"t": "1 SAAT", "m": "", "bas": 0.3}, {"t": "1 GÜN", "m": "", "bas": 1.3, "renk": GOLD}, {"t": "1 HAFTA", "m": "", "bas": 2.3, "renk": RED}], y=420)]),
    ]})

# ------------------------------------------------------------------ 5 THODEX: KACIS
sahneler.append({
    "satirlar": [
        "O sırada Faruk Fatih Özer, Türkiye'den ayrılıp Arnavutluk'un başkenti Tiran'a gitmiş durumda.",
        "Yanında yaklaşık 2 milyar dolar değerinde kripto para olduğu tahmin ediliyor. Bu, mahkemece kesinleşmiş bir rakam değil, basında geçen bir tahmin. Ama iddia öyle büyük ki, olay bir anda Türkiye'nin gündemi oluyor.",
        "22 Nisan'da soruşturma başlıyor. 23 Nisan'da Interpol, Özer için kırmızı bülten çıkarıyor. Kırmızı bülten, dünyadaki polislere şu çağrı demek: Bu kişiyi görürseniz yakalayın.",
        "Ama yakalanmıyor. Bir yıl boyunca.",
    ],
    "plan": [
        S(g="genel", o=[HARITA([8, 33, 48, 49], [TR(0.1), {"ulke": "008", "renk": RED, "bas": 2.6}],
                               [{"a": IST, "b": [19.82, 41.33], "bas": 2.6, "sure": 2.0, "etiket": "TİRAN", "kavis": 0.22}])]),
        S("Yanında yaklaşık", g="thodex_ozer_sag", o=[N(2, LZ, 190, bo=180, son=" MİLYAR $"), T("TAHMİN", LZ, 390, GOLD, b=1.1, bas=0.9), O("valiz", LZ, 620, b=0.75, bas=1.2)]),
        S("22 Nisan'da", hv=["police", "police lights"], o=[O("takvim", 700, 400, b=1.0, metin="22", ay="NİSAN"), A(850, 400, 1030, 400, bas=1.0), O("takvim", 1180, 400, b=1.0, metin="23", ay="NİSAN", bas=1.3)]),
        S("Interpol", g="thodex_ozer_sol", o=[O("kirmizi_bulten", RZ, 410, b=1.3)]),
        S("dünyadaki polislere", hv=["world map", "globe"], o=[O("dunya", 960, 380, b=1.6), Y("BU KİŞİYİ GÖRÜRSENİZ YAKALAYIN", 960, 690, bo=60, r=GOLD, bas=1.0)]),
        S("Bir yıl boyunca", g="genel", o=[O("saat", 960, 380, b=1.5), Y("BİR YIL BOYUNCA", 960, 680, bo=110, r=RED, bas=0.6)]),
    ]})

# ------------------------------------------------------------------ 6 THODEX: YAKALANMA
sahneler.append({
    "satirlar": [
        "Eylül 2021'de Özer ve onunla birlikte çok sayıda kişi için gözaltı kararı veriliyor. Özer hariç hepsi yakalanıyor. Özer'in ise Arnavutluk'ta lüks bir tatil beldesinde kaldığı belirtiliyor.",
        "Bu sırada binlerce kişi parasının ne olduğunu öğrenemeden bekliyor.",
        "30 Ağustos 2022'de İçişleri Bakanlığı duyuruyor: Faruk Fatih Özer, Arnavutluk'un Vlorë şehrinde yakalandı. Bir yıl süren kaçış bitiyor. Özer Türkiye'ye getiriliyor ve dava başlıyor.",
    ],
    "plan": [
        S(hv=["police arrest", "handcuffs"], o=[O("takvim", 960, 340, b=1.3, metin="2021", ay="EYLÜL"), Y("GÖZALTI KARARI", 960, 640, bo=100, r=RED, bas=0.7)]),
        S("Özer hariç", g="thodex_ozer_sag", o=[T("ÖZER HARİÇ", LZ, 340, RED, b=1.4), Y("HEPSİ YAKALANDI", LZ, 560, bo=64, r=WH, bas=0.9)]),
        S("Arnavutluk'ta lüks", hv=["resort beach", "luxury hotel"], o=[T("ARNAVUTLUK", 960, 360, GOLD, b=1.5), Y("LÜKS BİR TATİL BELDESİ", 960, 600, bo=80, r=WH, bas=0.8)]),
        S("Bu sırada", hv=["waiting people", "waiting room"], o=[O("kullanici_kalabalik", 620, 430, b=1.5), O("soru", 1360, 430, b=1.2, bas=0.8), Y("PARAM NEREDE?", 1340, 650, bo=64, r=GOLD, bas=1.2)]),
        S("30 Ağustos", g="mahkeme_sag", o=[O("takvim", LZ, 330, b=1.3, metin="30", ay="AĞUSTOS 2022"), T("YAKALANDI", LZ, 590, RED, b=1.4, bas=0.8)]),
        S("Bir yıl süren", g="genel", o=[HARITA([16.5, 37.5, 24, 44], [{"ulke": "008", "renk": RED, "bas": 0.3, "etiket": "VLORË", "yer": [19.45, 40.45], "boyut": 28}], [])]),
    ]})

# ------------------------------------------------------------------ 7 THODEX: KARAR
sahneler.append({
    "satirlar": [
        "7 Eylül 2023'te karar geliyor. Özer ile kardeşleri Güven ve Serap Özer'in her birine 11 bin 196 yıl 10 ay 15 gün hapis cezası. Bu, bir insanın ömrünün yaklaşık 140 katı. Her biri için ayrıca 8 milyar 871 milyon lira para cezası. Üç kardeşin toplamı: 26 milyar 615 milyon lira. Mahkeme, pişmanlık göstermedikleri gerekçesiyle ceza indirimi de uygulamıyor.",
        "Dosyadaki 16 sanık ise delil yetersizliği nedeniyle nitelikli dolandırıcılık suçundan beraat ediyor.",
        "Kasım 2025'te Özer, Tekirdağ'daki cezaevinde ölü bulunuyor. Haberler olayı bu şekilde aktarıyor.",
        "Peki Thodex, bu türden ilk olay mıydı? Hayır. Üç yıl önce, başka bir adam aynı kaçışı yapmıştı.",
    ],
    "plan": [
        S(hv=["courtroom", "judge gavel"], o=[O("tokmak", 960, 380, b=1.6), T("7 EYLÜL 2023", 960, 650, GOLD, b=1.5, bas=0.6)]),
        S("11 bin", g="mahkeme_sol", o=[N(11196, RZ, 210, bo=160, son=" YIL", r=RED), O("terazi", RZ, 560, b=1.0, bas=0.9)]),
        S("Bu, bir insanın", g="genel", o=[O("kisi", 600, 430, b=1.2, duygu="sasirmis"), Y("× 140", 1330, 400, bo=190, r=RED, bas=0.7), Y("İNSAN ÖMRÜ", 1330, 580, bo=60, r=WH, bas=1.0)]),
        S("8 milyar", hv=["money", "cash"], o=[O("para_yigini", 960, 380, b=1.3), Y("26,6 MİLYAR LİRA", 960, 660, bo=110, r=RED, bas=0.7)]),
        S("Mahkeme, pişmanlık", g="genel", o=[Y("CEZA İNDİRİMİ YOK", 960, 360, bo=130, r=RED), O("carpi", 960, 600, b=0.9, bas=0.8)]),
        S("Dosyadaki 16", g="genel", o=[N(16, 960, 250, bo=190, son=" SANIK"), O("tik", 960, 520, b=0.9, bas=0.9), Y("DELİL YETERSİZLİĞİ", 960, 730, bo=52, r=WH, bas=1.2)]),
        S("Kasım 2025'te", g="genel", o=[Y("KASIM 2025", 960, 360, bo=130, r=WH), Y("TEKİRDAĞ CEZAEVİ", 960, 540, bo=64, r=GRI, bas=0.8)]),
        S("Peki Thodex", g="genel", o=[O("soru", 960, 390, b=1.5), Y("İLK MİYDİ?", 960, 680, bo=120, r=GOLD, bas=0.5)]),
        S("Üç yıl önce", hv=["calendar pages", "time passing"], o=[O("takvim", 960, 400, b=1.6, metin="2018", ay="")]),
    ]})

# ------------------------------------------------------------------ 8 CIFTLIK BANK
sahneler.append({
    "bolum": "Çiftlik Bank", "etiket": "03 · ÇİFTLİK BANK",
    "satirlar": [
        "Yıl 2018. Çiftlik Bank adında bir sistem, binlerce kişiden para topluyor.",
        "Başında Mehmet Aydın var. Herkes ona Tosuncuk diyor. Samimi, esprili, sıradan biri gibi görünüyor. Bu da insanlara güven veriyor.",
        "Sistem, para yatıran insanlara gelir vaat ediyor. Para yatırıyorsun, getiri geliyor. Basit, anlaşılır, hızlı.",
        "Sonra 2018'de ses kesiliyor.",
        "Mehmet Aydın ülkeden çıkıyor. Haberlere göre yanında 511 milyon lira var. O günün kuruyla yaklaşık 134 milyon dolar. Gittiği yer: Güney Amerika.",
        "İnsanlar soruyor: Paramı nasıl geri alacağım? Cevap yok.",
        "Üç yıl geçiyor. Mehmet Aydın yurt dışında. Kardeşi Fatih Aydın da öyle. Birçok kişi artık umudu kesiyor.",
        "Sonra, 2021 Temmuz'unda bir haber düşüyor: Brezilya, Mehmet Aydın'ı Türkiye'ye gönderiyor.",
        "3 Temmuz 2021. İstanbul Havalimanı. Uçak iniyor. Ve polis, onu uçağın içinde gözaltına alıyor. Kardeşi Fatih ise aynı ay Uruguay'da yakalanıyor.",
        "Dava yıllarca sürüyor. Yirmi sanık, beş ayrı dava. İddianamede 4 bin 582 mağdurun adı geçiyor.",
        "Mahkemenin görevlendirdiği bilirkişi raporu ise 4 bin 414 şikâyetçinin toplam zararını yaklaşık 70,5 milyon lira olarak hesapladı. Rakamlar, kaynağa göre değişiyor.",
        "Ve 3 Şubat 2025'te karar çıkıyor. Mehmet Aydın ve kardeşi Fatih Aydın'a, ayrı ayrı, 45 bin 376 yıl 6 ay hapis cezası. Kırk beş bin yıl. Bu, bir insan ömrünün yaklaşık 570 katı. Ceza verilmesi, kaybolan paranın otomatik olarak geri geldiği anlamına gelmiyor.",
        "Ama asıl şaşırtıcı olan şu: Bu film aslında yeni değil. Bu oyunun ilk bölümü, 40 yıldan fazla önce oynanmış.",
    ],
    "plan": [
        S(hv=["farm", "cow field"], o=[O("takvim", 960, 340, b=1.4, metin="2018", ay=""), T("ÇİFTLİK BANK", 960, 630, GOLD, b=1.6, bas=0.7)]),
        S("Başında Mehmet", g="tarla_sag", o=[T("TOSUNCUK", LZ, 330, GOLD, b=1.5), Y("SAMİMİ • ESPRİLİ • SIRADAN", LZ, 540, bo=44, r=WH, bas=0.9)]),
        S("Para yatırıyorsun", hv=["money", "investment"], o=[O("para", 420, 400, b=1.0), A(590, 400, 780, 400, bas=0.6), O("grafik_yukari", 960, 400, b=1.0, bas=0.9),
                                                            A(1140, 400, 1320, 400, bas=1.3), T("GETİRİ", 1560, 400, GRN, b=1.1, bas=1.6)]),
        S("Sonra 2018'de", g="genel", o=[O("telefon_hata", 960, 340, b=1.2), Y("SES KESİLİYOR", 960, 650, bo=100, r=RED, bas=0.7)]),
        S("Mehmet Aydın ülkeden", hv=["airport", "airplane"], o=[O("ucak", 300, 400, b=1.5, dg=None, g="fade", x2=1620, y2=330, hsure=3.0)]),
        S("Haberlere göre", hv=["suitcase money", "cash"], o=[N(511, 700, 260, bo=170, son=" MİLYON LİRA"), O("valiz", 1380, 450, b=1.0, bas=0.7), T("≈ 134 MİLYON $", 700, 520, GOLD, b=1.1, bas=1.4)]),
        S("Gittiği yer", g="genel", o=[HARITA([-82, -38, 48, 60], [TR(0.1), {"ulke": "076", "renk": RED, "bas": 1.8}],
                                             [{"a": IST, "b": [-47.9, -15.8], "bas": 1.8, "sure": 2.4, "etiket": "BREZİLYA", "kavis": 0.2, "boyut": 28}])]),
        S("İnsanlar soruyor", g="genel", o=[O("soru", 960, 380, b=1.7), Y("PARAM NEREDE?", 960, 690, bo=100, r=GOLD, bas=0.6)]),
        S("Üç yıl geçiyor", hv=["calendar", "time passing"], o=[O("takvim", 600, 400, b=1.2, metin="2018", ay=""), A(780, 400, 1130, 400, bas=0.8), O("takvim", 1320, 400, b=1.2, metin="2021", ay="", bas=1.3),
                                                                Y("ÜÇ YIL", 960, 680, bo=100, r=GOLD, bas=1.8)]),
        S("Brezilya, Mehmet", g="genel", o=[HARITA([-82, -38, 48, 60], [TR(0.1), {"ulke": "076", "renk": RED, "bas": 0.1}],
                                                   [{"a": [-47.9, -15.8], "b": IST, "bas": 0.8, "sure": 2.4, "etiket": "SINIR DIŞI", "kavis": 0.2, "renk": GOLD, "boyut": 28}])]),
        S("3 Temmuz", g="gozalti_sag", o=[O("takvim", LZ, 330, b=1.3, metin="3", ay="TEMMUZ 2021"), T("İSTANBUL HAVALİMANI", LZ, 590, RED, b=1.0, bas=0.8)]),
        S("Fatih ise", g="genel", o=[HARITA([-76, -46, -28, -4], [{"ulke": "858", "renk": RED, "bas": 0.2, "etiket": "URUGUAY", "yer": [-56, -32.8], "boyut": 28}], [])]),
        S("Dava yıllarca", hv=["courtroom", "court"], o=[N(4582, 960, 240, bo=170, son=" MAĞDUR"), T("İDDİANAMEDE", 960, 480, GOLD, b=1.2, bas=0.9)]),
        S("Mahkemenin görevlendirdiği", g="genel", o=[N(4414, 960, 230, bo=150, son=" ŞİKÂYETÇİ"), Y("ZARAR: 70,5 MİLYON LİRA", 960, 440, bo=76, r=GOLD, bas=1.2),
                                                       Y("RAKAMLAR KAYNAĞA GÖRE DEĞİŞİYOR", 960, 590, bo=48, r=WH, bas=2.0)]),
        S("Ve 3 Şubat", g="genel", o=[O("tokmak", 960, 380, b=1.6), T("3 ŞUBAT 2025", 960, 650, GOLD, b=1.5, bas=0.6)]),
        S("Mehmet Aydın ve kardeşi", hv=["prison", "iron bars"], o=[N(45376, 960, 240, bo=190, son=" YIL", r=RED), O("terazi", 960, 540, b=0.95, bas=0.9)]),
        S("Kırk beş bin", g="genel", o=[Y("İNSAN ÖMRÜNÜN", 960, 300, bo=70, r=WH), Y("× 570", 960, 500, bo=210, r=RED, bas=0.8)]),
        S("Ceza verilmesi", g="genel", o=[O("bos_kasa", 960, 400, b=1.4), Y("CEZA ≠ PARA İADESİ", 960, 690, bo=96, r=GOLD, bas=0.7)]),
        S("Ama asıl", hv=["old film", "film reel"], o=[O("takvim", 960, 380, b=1.5, metin="1982", ay=""), Y("OYUNUN İLK BÖLÜMÜ", 960, 670, bo=90, r=GOLD, bas=0.8)]),
    ]})

# ------------------------------------------------------------------ 9 BANKER KASTELLI
sahneler.append({
    "bolum": "Banker Kastelli", "etiket": "04 · BANKER KASTELLİ",
    "satirlar": [
        "Yıl 1980. Türkiye ekonomik olarak zor bir dönemden geçiyor. İnsanlar birikimlerini nereye emanet edeceklerini arıyor.",
        "İşte bu boşlukta bir isim ortaya çıkıyor: Cevher Özden.",
        "Özden yeni biri değil. Otuz yıldır borsada, borç senedi alım satımı yapıyor. Piyasayı tanıyor, insanları tanıyor. 1980'de kendi şirketini kuruyor: Banker Kastelli.",
        "Şirket, on bankanın aracısı gibi çalışıyor. İnsanlardan para topluyor, bu parayı bankalara yönlendiriyor.",
        "İnsanlar ona koşuyor. Çünkü bankaların aracısı olan bu isim güvenilir görünüyor.",
        "Aynı yılın sonunda, yaklaşık 550 bin kişi parasını ona emanet etmiş durumda. Toplam: yaklaşık 2,5 milyar dolar.",
        "Bunu bir düşün. 550 bin kişi. Hepsi parasını aynı adama emanet etmiş.",
        "Ama bu paranın bir bölümünü Özden, kendi yatırım işlerinde kullanıyor.",
        "Sonra 1982'nin yazı geliyor. Merkez Bankası yeni denetim önlemleri getiriyor. Piyasada sular değişiyor.",
        "Ve bir gün, Cevher Özden ortadan kayboluyor. Gittiği yer: İsviçre.",
        "Haber yayılınca Türkiye sarsılıyor. Çünkü bu sadece bir kaçış değil.",
        "Dönemin ekonomiden sorumlu başbakan yardımcısı Turgut Özal, olayın ardından görevden ayrılıyor.",
        "Tek bir bankerin kaçışı, hükümete kadar uzanıyor.",
    ],
    "plan": [
        S(hv=["old city", "vintage street"], o=[O("takvim", 960, 360, b=1.5, metin="1980", ay=""), Y("EKONOMİ ZOR DÖNEMDE", 960, 650, bo=70, r=WH, bas=0.8)]),
        S("Cevher Özden", g="ozden_sol", o=[Y("CEVHER ÖZDEN", RZ, 330, bo=90, r=GOLD), O("buyutec", RZ, 580, b=1.0, bas=0.8)]),
        S("Otuz yıldır", hv=["stock exchange", "trading floor"], o=[N(30, 960, 250, bo=200, son=" YIL"), Y("BORSADA", 960, 480, bo=100, r=GOLD, bas=0.9)]),
        S("Banker Kastelli", g="reklam_sag", o=[O("banka", LZ, 360, b=1.3), T("BANKER KASTELLİ", LZ, 620, RED, b=1.1, bas=0.7)]),
        S("Şirket, on bankanın", hv=["bank building", "bank"], o=[N(10, 960, 230, bo=190, son=" BANKA"), O("banka", 960, 560, b=0.95, bas=0.8)]),
        S("İnsanlar ona", hv=["crowd", "people walking city"], o=[O("kullanici_kalabalik", 960, 430, b=1.7)]),
        S("Aynı yılın", hv=["money", "banknotes"], o=[N(550000, 960, 340, bo=190, son=" KİŞİ")]),
        S("Toplam", g="genel", o=[Y("2,5 MİLYAR $", 960, 330, bo=190, r=GOLD), O("para_yigini", 960, 590, b=1.0, bas=0.7)]),
        S("Bunu bir düşün", g="ozden_sag", o=[Y("550 BİN KİŞİ", LZ, 330, bo=84, r=GOLD), Y("AYNI ADAMA EMANET", LZ, 490, bo=52, r=WH, bas=0.9)]),
        S("Ama bu paranın", g="genel", o=[O("uyari", 960, 380, b=1.4), Y("BİR BÖLÜMÜ KENDİ İŞLERİNDE", 960, 670, bo=64, r=RED, bas=0.7)]),
        S("Sonra 1982'nin", g="gazete_sol", o=[O("takvim", RZ, 330, b=1.2, metin="1982", ay="YAZ"), Y("MERKEZ BANKASI", RZ, 560, bo=60, r=WH, bas=0.8), Y("YENİ DENETİM", RZ, 650, bo=60, r=GOLD, bas=1.1)]),
        S("Ve bir gün", g="genel", o=[HARITA([-2, 35, 44, 52], [TR(0.1), {"ulke": "756", "renk": RED, "bas": 1.8}],
                                             [{"a": IST, "b": [8.54, 47.38], "bas": 1.8, "sure": 2.0, "etiket": "İSVİÇRE", "kavis": 0.2, "boyut": 28}])]),
        S("Haber yayılınca", g="gazete_sag", o=[T("23 HAZİRAN 1982", LZ, 330, RED, b=1.1), Y("KASTELLİ KAÇTI!", LZ, 560, bo=64, r=WH, bas=0.8)]),
        S("Dönemin ekonomiden", g="ozal_sol", o=[Y("TURGUT ÖZAL", RZ, 330, bo=90, r=GOLD), Y("GÖREVDEN AYRILDI", RZ, 480, bo=56, r=WH, bas=0.9)]),
        S("Tek bir bankerin", g="genel", o=[O("banka", 560, 420, b=1.2), A(760, 420, 1130, 420, bas=0.8), O("bayrak", 1340, 420, b=1.2, bas=1.3)]),
    ]})

# ------------------------------------------------------------------ 10 ORTAK SIFRE
sahneler.append({
    "bolum": "Ortak şifre", "etiket": "05 · ORTAK ŞİFRE",
    "satirlar": [
        "Şimdi üç hikâyeyi yan yana koy.",
        "Kastelli, bankaların aracısı olarak geldi. Kurumsal bir görüntüsü vardı. Çiftlik Bank, samimi bir yüzle geldi: Tosuncuk, herkesin yanındaki biri gibiydi. Thodex ise genç, modern ve teknolojik görünüyordu.",
        "Üç farklı yüz, üç farklı çağ. Ama her seferinde insanlar aynı şeye inandı: güven.",
        "Dikkat et: Üçünde de her şey düzgün görünüyordu: kampanya, kâr, büyüyen bir kalabalık.",
        "1982. 2018. 2021.",
        "Yıllar farklı. Teknoloji farklı. İnsanlar farklı. Ama bir şey hiç değişmiyor.",
        "Her seferinde, para topluyorlar. Para, kişinin kendi elinde değil, başkasının kasasında duruyor. Her seferinde, çok sayıda insan aynı şeyi düşünüyor: Bu kadar kişi katılmışsa güvenilirdir.",
        "Ve her seferinde, bir gün, kasanın sahibi ortadan kayboluyor.",
        "İşte ortak şifre bu. Hata da burada: paran başkasının elindeyse, o kişi kaçtığında senin yapabileceğin hiçbir şey kalmaz.",
        "Bu yüzden kripto dünyasında bir söz var: Anahtarlar sende değilse, paran da senin değil.",
        "Bu yüzden tek bir soru yeter: Bu para şu an kimin kontrolünde?",
        "1982'de 550 bin kişi bunu bilmiyordu. 2018'de binlerce kişi bilmiyordu. 2021'de yüz binlerce kişi bilmiyordu.",
        "Peki sen biliyor muydun?",
        "Sence bir sonraki hikâye ne zaman, hangi isimle gelecek?",
    ],
    "plan": [
        S(g="genel", o=[HARITA([-62, -24, 52, 58], [TR(0.1, etiket=True), {"ulke": "756", "renk": RED, "bas": 1.0}, {"ulke": "076", "renk": RED, "bas": 2.0}, {"ulke": "008", "renk": RED, "bas": 3.0}],
                               [{"a": IST, "b": [8.2, 46.8], "bas": 1.0, "sure": 1.4, "etiket": "İSVİÇRE", "kavis": 0.2, "boyut": 26},
                                {"a": IST, "b": [-47.9, -15.8], "bas": 2.0, "sure": 2.0, "etiket": "BREZİLYA", "kavis": 0.25, "boyut": 26},
                                {"a": IST, "b": [19.8, 41.3], "bas": 3.0, "sure": 1.2, "etiket": "ARNAVUTLUK", "kavis": 0.3, "boyut": 26}])]),
        S("Kastelli, bankaların", g="reklam_sag", o=[O("banka", LZ, 360, b=1.2), T("KURUMSAL GÖRÜNÜM", LZ, 600, GOLD, b=1.0, bas=0.8)]),
        S("Çiftlik Bank, samimi", g="tarla_sol", o=[T("SAMİMİ YÜZ", RZ, 340, GOLD, b=1.4), Y("\"HERKESİN YANINDAKİ BİRİ\"", RZ, 560, bo=44, r=WH, bas=0.9)]),
        S("Thodex ise genç", g="ofis_sag", o=[T("GENÇ • MODERN", LZ, 340, BLU, b=1.3), O("laptop", LZ, 590, b=0.85, bas=0.8)]),
        S("Üç farklı yüz", g="genel", o=[O("kalkan", 560, 400, b=1.3), Y("GÜVEN", 1340, 400, bo=170, r=GOLD, bas=0.7)]),
        S("Dikkat et", g="genel", o=[Y("HER ŞEY DÜZGÜN GÖRÜNÜYORDU", 960, 320, bo=70, r=WH), Y("KAMPANYA • KÂR • KALABALIK", 960, 490, bo=64, r=GOLD, bas=1.2)]),
        S("1982. 2018.", hv=["time lapse city", "city night"], o=[ZAMAN([{"t": "1982", "m": "BANKER KASTELLİ", "bas": 0.3}, {"t": "2018", "m": "ÇİFTLİK BANK", "bas": 0.9, "renk": RED},
                                                                    {"t": "2021", "m": "THODEX", "bas": 1.5, "renk": BLU}], y=400)]),
        S("Yıllar farklı", g="genel", o=[Y("YILLAR FARKLI", 960, 230, bo=96, bas=0.2), Y("TEKNOLOJİ FARKLI", 960, 370, bo=96, bas=1.0), Y("İNSANLAR FARKLI", 960, 510, bo=96, bas=1.8),
                                         Y("AMA BİR ŞEY DEĞİŞMİYOR", 960, 660, bo=76, r=GOLD, bas=2.8)]),
        S("para topluyorlar", hv=["money", "cash"], o=[O("para_yigini", 560, 410, b=1.1), A(760, 410, 1130, 410, bas=0.6), O("kasa", 1360, 410, b=1.1, bas=1.0),
                                                       Y("BAŞKASININ KASASINDA", 960, 690, bo=64, r=GOLD, bas=1.4)]),
        S("Bu kadar kişi", hv=["crowd", "people walking"], o=[O("kullanici_kalabalik", 560, 420, b=1.4), Y("GÜVENİLİRDİR", 1370, 380, bo=84, r=GRN, bas=0.8), O("tik", 1370, 560, b=0.8, bas=1.3)]),
        S("kasanın sahibi", g="genel", o=[O("bos_kasa", 960, 400, b=1.5), Y("ORTADAN KAYBOLUYOR", 960, 700, bo=80, r=RED, bas=0.8)]),
        S("İşte ortak şifre", g="genel", o=[O("kilit", 960, 370, b=1.5), Y("ORTAK ŞİFRE", 960, 660, bo=130, r=GOLD, bas=0.6)]),
        S("paran başkasının", g="genel", o=[Y("PARAN BAŞKASININ ELİNDEYSE", 960, 300, bo=84, r=WH), Y("YAPACAĞIN BİR ŞEY KALMAZ", 960, 470, bo=84, r=RED, bas=1.6)]),
        S("Anahtarlar sende", g="genel", o=[Y("ANAHTARLAR SENDE DEĞİLSE", 960, 300, bo=84, r=WH), Y("PARAN DA SENİN DEĞİL", 960, 480, bo=100, r=GOLD, bas=1.7)]),
        S("Bu yüzden tek", g="genel", o=[Y("BU PARA ŞU AN", 960, 300, bo=100, r=WH), Y("KİMİN KONTROLÜNDE?", 960, 470, bo=110, r=GOLD, bas=1.2)]),
        S("1982'de 550", hv=["time lapse", "city"], o=[ZAMAN([{"t": "1982", "m": "550 BİN KİŞİ", "bas": 0.3}, {"t": "2018", "m": "BİNLERCE KİŞİ", "bas": 1.4, "renk": RED}, {"t": "2021", "m": "YÜZ BİNLERCE KİŞİ", "bas": 2.5, "renk": BLU}], y=400)]),
        S("Peki sen", g="genel", o=[O("soru", 960, 390, b=1.7), Y("SEN BİLİYOR MUYDUN?", 960, 690, bo=100, r=GOLD, bas=0.6)]),
        S("Sence bir sonraki", g="genel", o=[Y("SIRADAKİ KİM?", 960, 420, bo=170, r=RED)]),
    ]})

# ---- 'genel' (bulanik kolaj) tekrar etmesin: yazi/cizim sahnelerine konuya uygun hareketli klip ver (bulunamazsa genel kalir)
HV = {
    "Bu sahne": ["silhouette man", "man walking city"], "Mahkemeler ikisine": ["justice scales", "gavel"], "Ve en kötüsü": ["warning alert", "red alert"],
    "Önce en yeni": ["bitcoin", "cryptocurrency"], "Burada küçük": ["bank vault", "money safe"], "Kripto için en": ["crowd rush", "people running"],
    "Ama Thodex'te": ["red alert", "warning light"], "İnsanlar hesaplarına": ["smartphone", "phone screen"], "Bir yıl boyunca": ["clock", "time passing"],
    "Bu, bir insanın": ["hourglass", "clock"], "Mahkeme, pişmanlık": ["prison bars", "handcuffs"], "Dosyadaki 16": ["courtroom", "judge"],
    "Kasım 2025'te": ["prison", "fence"], "Peki Thodex": ["question mark", "puzzle"], "Sonra 2018'de": ["smartphone", "phone"],
    "İnsanlar soruyor": ["thinking man", "question mark"], "Mahkemenin görevlendirdiği": ["documents", "paperwork"], "Ve 3 Şubat": ["gavel", "court"],
    "Kırk beş bin": ["hourglass", "time lapse"], "Ceza verilmesi": ["empty wallet", "coins"], "Toplam": ["money", "dollar bills"],
    "Ama bu paranın": ["warning", "alert"], "Tek bir bankerin": ["government building", "parliament"], "Üç farklı yüz": ["handshake", "business meeting"],
    "Dikkat et": ["city lights", "office building"], "Yıllar farklı": ["calendar", "time lapse"], "kasanın sahibi": ["safe", "vault"],
    "İşte ortak şifre": ["padlock", "lock"], "paran başkasının": ["keys", "padlock"], "Anahtarlar sende": ["keys", "lock"], "Bu yüzden tek": ["question mark", "thinking"],
    "Peki sen": ["question mark", "thinking man"], "Sence bir sonraki": ["city night", "mystery"],
}
for _s in sahneler:
    for _sh in _s["plan"]:
        if _sh.get("g") == "genel" and _sh.get("an") in HV and not any(e["n"] == "harita" for e in _sh["cizim"]["ogeler"]):
            _sh["hv"] = HV[_sh["an"]]
            _sh["yedek"] = "genel"
            del _sh["g"]

plan = {
    "id": "vurgun",
    "kanal": "finans",
    "foto_on": "vurgun_",
    "baslik": "Türkiye'nin En Büyük 3 Dolandırıcısı ve Milyarlarca Dolarlık Vurgun",
    "aciklama": ("Banker Kastelli, Çiftlik Bank ve Thodex: üç farklı yıl, üç farklı yöntem, aynı sonuç. Yüz binlerce kişinin parasıyla ülkeden kaçan üç adamın gerçek hikâyesi ve üçünün ortak şifresi.\n\n"
                 "Bölümler:\n0:00 Açılış\n\n"
                 "Bu videodaki bazı görseller yapay zekâ ile üretilmiş ya da temsilîdir. Anlatılan bilgiler basında yer alan haberlere ve mahkeme kararlarına dayanır; "
                 "Thodex için geçen yaklaşık 2 milyar dolar rakamı mahkemece kesinleşmiş bir rakam değil, basında geçen bir tahmindir. Video yatırım tavsiyesi içermez.\n\n"
                 "Kaynaklar:\n"
                 "Çiftlik Bank kararı: https://bianet.org/haber/ciftlik-bank-kurucusu-mehmet-aydina-45-bin-376-yil-hapis-cezasi-304219\n"
                 "Çiftlik Bank bilirkişi raporu: https://www.bloomberght.com/ciftlik-bank-magdurlarinin-zarari-70-5-milyon-lira-2338428\n"
                 "Cevher Özden (Banker Kastelli): https://en.wikipedia.org/wiki/Cevher_%C3%96zden\n"
                 "Thodex davası: dönemin basın haberleri ve 7 Eylül 2023 tarihli mahkeme kararına ilişkin haberler."),
    "etiketler": ["thodex", "çiftlik bank", "banker kastelli", "dolandırıcılık", "vurgun", "kripto", "faruk fatih özer", "tosuncuk", "cevher özden", "finans hikayeleri"],
    "muzik": "merak",
    "outro_sn": 8,
    "abone": False,
    "sahneler": sahneler,
    "yorum": "Sence bu kadar insan kanabilir miydi, yoksa uyarı işaretleri baştan beri ortada mıydı?",
}

plan["kapak"] = "kapak_aday/uzun_3kacis_kapak.jpg"
with open("uzun_vurgun.json", "w", encoding="utf-8") as f:
    json.dump(plan, f, ensure_ascii=False, indent=1)
print("sahne", len(sahneler), "plan", sum(len(s["plan"]) for s in sahneler), "kelime", sum(len(" ".join(s["satirlar"]).split()) for s in sahneler))
