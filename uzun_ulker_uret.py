"""Uzun video 'ulker': Ulker'in hikayesi. uzun_ulker.json uretir.
Gorsel kurali: fotograf TAM EKRAN (yat), ayni konuya ait birden cok gorsel varsa pano; cizim sadece onemli anlarda
(harita, sayi, zaman). Stok klip yok. Murat Ulker klibi sessiz."""
import json

GOLD = [255, 196, 46]; RED = [226, 72, 61]; WH = [244, 241, 232]; BLU = [96, 140, 230]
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


def N(bit, x, y, bo=170, son="", bas=0.3, say=1.8, r=None, on="", ond=0, bd=0):
    d = {"n": "sayi", "bas_deger": bd, "bit": bit, "son_ek": son, "on": on, "x": x, "y": y, "boyut": bo, "sayma": say,
         "bas": bas, "giris": "fade", "ondalik": ond}
    if r:
        d["renk"] = r
    return d


def HARITA(bolge, vurgu, rotalar, kutu=(130, 110, 1660, 640), bas=0.0):
    return {"n": "harita", "kutu": list(kutu), "bolge": bolge, "vurgu": vurgu, "rotalar": rotalar, "bas": bas}


def TR(bas=0.1, etiket=True):
    v = {"ulke": "792", "renk": GOLD, "bas": bas}
    if etiket:
        v.update(etiket="TÜRKİYE", yer=[34, 39.3], boyut=24)
    return v


def S(an=None, yat=None, et=None, o=None, pano=None, klip=None, h="zi", karart=None, notlar=None):
    d = {}
    if an:
        d["an"] = an
    if yat:
        d["yat"] = yat
    if pano:
        d["pano"] = pano
    if notlar:
        d["not"] = notlar
    if klip:
        d["klip_dosya"] = klip
    if et:
        d["ad_etiket"] = et
    if h != "zi":
        d["h"] = h
    if o:
        d["cizim"] = {"ogeler": o, "kamera": [1.0, 1.03]}
    if karart is not None:
        d["karart"] = karart
    return d


def P(g, an=None):
    d = {"g": g}
    if an:
        d["an"] = an
    return d


sahneler = []

# ------------------------------------------------------------------ 1 ACILIS
sahneler.append({
    "bolum": "Açılış", "etiket": "01 · AÇILIŞ",
    "satirlar": [
        "“Ülker çikolatalı gofret sevmeyen var mı?”",
        "Bu cümleyi okurken kafanda bir ses duydun, değil mi?",
        "Çünkü bu sadece bir soru değil.",
        "Hepimizin hafızasına kazınmış bir cümle.",
        "O gofreti gördüğün anda, daha eline almadan, bu soru aklına geliyor.",
        "Soruyu duyunca cevap kendiliğinden geliyor: yok.",
        "Bir markanın adı, günlük konuşmamıza giren bir replik hâline geliyor.",
        "Bunu hayatımıza sokan, bu cümleyi hepimize ezberleten marka Ülker.",
        "Ve o markanın mimarı bir adam: Sabri Ülker.",
        "Rivayete göre adını bile bir romandan alan bir marka bu.",
        "Peki bu hikâye nerede başladı?",
        "Fabrikada değil.",
        "İstanbul’un en kalabalık semtlerinden birinde, Eminönü’ndeki bir hanın küçük bir odasında.",
        "Yıl 1944.",
        "Dünya savaşın ortasında.",
        "İki kardeş, üç çalışma arkadaşı ve bir fırın.",
        "Bugün bu şirketin ürünleri yüzden fazla ülkeye ihraç ediliyor.",
        "Bu videoda o küçük odadan dünyaya uzanan yolu anlatacağım: Ülker’in hikâyesi.",
    ],
    "plan": [
        S(yat="yiyen"),
        S("Hepimizin hafızasına", yat="nostalji"),
        S("O gofreti gördüğün", yat="yiyen", h="zo"),
        S("Soruyu duyunca", yat="luks", karart=0.5, o=[Y("YOK.", 960, 400, bo=300, r=GOLD, bas=1.9, g="pop")]),
        S("Bir markanın adı", yat="logo"),
        S("Bunu hayatımıza", pano=[P("potibor", "Bunu hayatımıza"), P("halley", "hepimize ezberleten")]),
        S("Ve o markanın", yat="sabri", et="SABRİ ÜLKER"),
        S("Rivayete göre adını", yat="kitap", et="SAFİYE EROL · ÜLKER FIRTINASI"),
        S("Peki bu hikâye", yat="eski_istanbul"),
        S("Eminönü’ndeki bir hanın", yat="etiket_eski", et="EMİNÖNÜ · ESKİ ÜLKER ETİKETİ"),
        S("Yıl 1944", yat="makine", karart=0.42, o=[N(1944, 960, 380, bo=260, bd=1900, say=1.5, r=GOLD)]),
        S("İki kardeş", yat="makine", h="zo", karart=0.5,
          o=[Y("İKİ KARDEŞ", 960, 250, bo=104, r=WH, bas=0.3), Y("ÜÇ ARKADAŞ", 960, 410, bo=104, r=WH, bas=1.2), Y("BİR FIRIN", 960, 570, bo=120, r=GOLD, bas=2.1)]),
        S("Bugün bu şirketin", yat="mutluluk_fab", karart=0.38, o=[N(100, 470, 330, bo=200, son="+", say=1.6, r=GOLD), Y("ÜLKEYE İHRAÇ", 470, 500, bo=60, r=WH, bas=1.2)]),
        S("Bu videoda o küçük", yat="logo", h="zo"),
    ]})

# ------------------------------------------------------------------ 2 KIRIM -> ISTANBUL
sahneler.append({
    "bolum": "Kırım’dan İstanbul’a", "etiket": "02 · KIRIM’DAN İSTANBUL’A",
    "satirlar": [
        "Hikâyenin kahramanı Sabri Ülker, 1920’de Kırım’da doğuyor.",
        "Ailesi Kırım Tatar kökenli.",
        "1929’da, daha çocukken, ailesiyle birlikte İstanbul’a göç ediyor.",
        "Küçük bir çocuk, yabancı bir şehir, yeni bir hayat.",
        "Zengin bir miras yok, büyük bir sermaye yok.",
        "Elinde olan tek şey, çalışmak ve öğrenmek.",
        "Yıllar sonra onu tanıyanlar hep aynı şeyi söyleyecek: mütevazı bir adamdı.",
        "Törenlere, toplantılara çok katılmazdı.",
        "Ona göre bir işin temeli dürüstlük, adil olmak, güvenilir olmak, hoşgörü ve sabırdı.",
        "Bu beş kelimeyi aklında tut, çünkü hikâyenin geri kalanı bu beş kelimenin etrafında dönüyor.",
    ],
    "plan": [
        S(yat="sabri_renkli", et="SABRİ ÜLKER"),
        S("1929’da, daha çocukken", yat="eski_istanbul", karart=0.55,
          o=[HARITA([25, 38.5, 42, 48], [{"ulke": "792", "renk": GOLD, "bas": 0.1}],
                    [{"a": [34.1, 45.3], "b": IST, "bas": 0.6, "sure": 2.2, "etiket": "KIRIM → İSTANBUL", "kavis": 0.2, "boyut": 30}])]),
        S("Küçük bir çocuk", yat="genc_okuyan"),
        S("Elinde olan tek şey", yat="genc_okuyan", h="zo",
          o=[Y("ÇALIŞMAK", 480, 300, bo=100, r=WH, bas=0.9), Y("ÖĞRENMEK", 1440, 300, bo=100, r=GOLD, bas=2.2)], karart=0.4),
        S("Yıllar sonra onu", yat="sabri_yasli", et="SABRİ ÜLKER"),
        S("Ona göre bir işin", o=[Y("DÜRÜSTLÜK", 960, 200, bo=96, r=WH, bas=2.2), Y("ADİL OLMAK", 960, 330, bo=96, r=WH, bas=3.2),
                                    Y("GÜVENİLİR OLMAK", 960, 460, bo=96, r=WH, bas=4.2), Y("HOŞGÖRÜ", 960, 590, bo=96, r=WH, bas=5.4),
                                    Y("SABIR", 960, 720, bo=110, r=GOLD, bas=6.2, g="pop")]),
        S("Bu beş kelimeyi", yat="sabri", h="zo"),
    ]})

# ------------------------------------------------------------------ 3 NOHUTCU HAN
sahneler.append({
    "bolum": "Nohutçu Han", "etiket": "03 · NOHUTÇU HAN",
    "satirlar": [
        "22 Şubat 1944.",
        "Sabri Ülker ağabeyi Asım Ülker’le birlikte Eminönü’ndeki Nohutçu Han’da bir atölye kuruyor.",
        "Yanlarında üç çalışma arkadaşı var.",
        "Üretilen ilk ürün, adı Ülker olan pötibör bisküvi.",
        "Bugün şirketin tarihinde ilk ürün olarak anılan bu bisküvi, İkinci Dünya Savaşı’nın zor yıllarında, kıt imkânlarla yapılıyor.",
        "Peki bu isim nereden geliyor?",
        "Sabri Ülker okumayı çok seven biriydi.",
        "Rivayete göre, büyük keyifle okuduğu bir romanın adını ürünlerine verdi: dönemin ünlü yazarlarından Safiye Erol’un Ülker Fırtınası romanı.",
        "Yani bugün dünyanın dört bir yanında raflarda gördüğün marka, bir roman kitabından geliyor.",
    ],
    "plan": [
        S(yat="eski_istanbul", h="zo", karart=0.5, o=[O("takvim", 960, 330, b=1.3, metin="22", ay="ŞUBAT", bas=0.3, dg=None), Y("1944", 960, 640, bo=170, r=GOLD, bas=1.2, g="pop")]),
        S("Sabri Ülker ağabeyi", yat="etiket_eski", et="EMİNÖNÜ · ESKİ ÜLKER ETİKETİ"),
        S("Yanlarında üç", yat="makine"),
        S("Üretilen ilk ürün", pano=[P("nostalji", "Üretilen ilk ürün"), P("potibor", "pötibör bisküvi")]),
        S("Peki bu isim", yat="logo"),
        S("Sabri Ülker okumayı", yat="genc_okuyan"),
        S("Rivayete göre, büyük", yat="kitap", et="SAFİYE EROL · ÜLKER FIRTINASI"),
        S("Yani bugün dünyanın", pano=[P("mcvities", "Yani bugün dünyanın"), P("turtles", "dört bir yanında"), P("halley", "raflarda gördüğün")]),
        S("bir roman kitabından", yat="kitap", h="zo"),
    ]})

# ------------------------------------------------------------------ 4 ILK FABRIKA
sahneler.append({
    "bolum": "İlk fabrika, ilk büyüme", "etiket": "04 · İLK FABRİKA",
    "satirlar": [
        "Hanın küçük odasından bir fabrikaya doğru yol başlıyor.",
        "1948’de Takkeci semtinde ilk bisküvi fabrikası kuruluyor.",
        "Artık Ülker bir atölye değil, gerçek bir fabrika.",
        "Yıllar geçiyor, 1965’te Topkapı–Davutpaşa’daki fabrika modernleştiriliyor ve üretim kapasitesi artıyor.",
        "Sonra 1970’te büyük bir adım geliyor: Ankara’da, halka açık Anadolu Gıda kuruluyor.",
        "Üretim ilk kez İstanbul’un dışına çıkıyor.",
        "Artık bu sadece bir İstanbul bisküvisi değil.",
        "Bir Türkiye markası.",
    ],
    "plan": [
        S(yat="fabrika_sepya"),
        S("1948’de Takkeci", yat="fabrika_eski", et="1948 · TAKKECİ’DE İLK BİSKÜVİ FABRİKASI"),
        S("Artık Ülker bir", yat="kamyon"),
        S("Yıllar geçiyor", yat="fabrika_ici", et="1965 · TOPKAPI–DAVUTPAŞA MODERNLEŞİYOR"),
        S("Sonra 1970’te", yat="fabrika_hava", karart=0.55,
          o=[HARITA([25, 35.5, 45, 42.5], [TR(0.1)],
                    [{"a": IST, "b": [32.86, 39.93], "bas": 1.4, "sure": 2.0, "etiket": "ANKARA · ANADOLU GIDA", "kavis": 0.2, "boyut": 30}])]),
        S("Artık bu sadece", yat="fabrika_yeni", h="zo"),
        S("Bir Türkiye markası", yat="fabrika_hava"),
    ]})

# ------------------------------------------------------------------ 5 MERSIN
sahneler.append({
    "bolum": "Müşteri şikâyetinin peşinden Mersin’e", "etiket": "05 · MERSİN’E GİDEN KURUCU",
    "satirlar": [
        "İşte hikâyenin en sevdiğim yeri.",
        "Sabri Ülker’le yıllarca çalışan yöneticilerden biri, onun en büyük takıntısını anlatıyor: müşteri şikâyetleri.",
        "Şikâyetler onun için her zaman bir numaralı konuydu.",
        "Bir gün bir müşteri, gofretin bayat olduğunu yazıyor.",
        "Fabrikanın imalat müdürü ise kesin bir dille itiraz ediyor: gofret asla bayat olamaz, çünkü üretim sırasında her şey kontrol edildi.",
        "Sabri Ülker bu cevaba bakmıyor.",
        "O akşam yola çıkıyor, Mersin’e gidiyor.",
        "Müşteriyle yüz yüze konuşuyor, onu ikna ediyor.",
        "Hediye olarak bir koli Çokomel bırakıyor.",
        "Hepsi bu da değil: ürünün nasıl saklanması gerektiğini de tek tek anlatıyor.",
        "Bu hikâye bize şunu söylüyor: bir şirketin gerçek kalitesi, hata yapmadığında değil, hata ihtimali karşısında nasıl davrandığında ortaya çıkar.",
    ],
    "plan": [
        S(yat="sabri_yasli", et="SABRİ ÜLKER"),
        S("Şikâyetler onun için", yat="sabri_renkli", o=[Y("BİR NUMARALI KONU", 960, 200, bo=84, r=GOLD, bas=0.8)], karart=0.35),
        S("Bir gün bir müşteri", yat="luks", karart=0.58, o=[O("belge", 960, 330, b=1.4, bas=0.3), Y("“GOFRET BAYAT”", 960, 620, bo=100, r=RED, bas=1.3, g="pop")]),
        S("Fabrikanın imalat müdürü", yat="fabrika_ici", karart=0.5, o=[Y("“BAYAT OLAMAZ”", 960, 400, bo=120, r=WH, bas=1.0, g="pop")]),
        S("Sabri Ülker bu cevaba", yat="sabri", h="zo"),
        S("O akşam yola", yat="kamyon", karart=0.6,
          o=[HARITA([25, 35.5, 45, 42.5], [TR(0.1)],
                    [{"a": IST, "b": [34.64, 36.8], "bas": 0.8, "sure": 2.0, "etiket": "MERSİN", "kavis": 0.25, "boyut": 32}])]),
        S("Müşteriyle yüz yüze", yat="sabri_renkli", h="sol", karart=0.5,
          o=[O("kisi", 560, 420, b=1.25, duygu="normal"), O("konusma", 960, 250, b=0.8, bas=0.6), O("kisi", 1360, 420, b=1.25, duygu="mutlu", ters=True, bas=0.4)]),
        S("Hediye olarak bir koli", yat="nostalji", karart=0.5, o=[Y("1 KOLİ ÇOKOMEL", 960, 400, bo=120, r=GOLD, bas=0.8, g="pop")]),
        S("Hepsi bu da değil", o=[O("belge", 700, 400, b=1.4, bas=0.2), O("tik", 1240, 400, b=1.3, bas=1.0), Y("NASIL SAKLANIR?", 960, 690, bo=90, r=GOLD, bas=1.6)]),
        S("Bu hikâye bize şunu", yat="sabri", h="zo"),
    ]})

# ------------------------------------------------------------------ 6 ON YIL SONRASI
sahneler.append({
    "bolum": "On yıl sonrasını görmek", "etiket": "06 · ON YIL SONRASI",
    "satirlar": [
        "Sabri Ülker’in bir başka alışkanlığı daha vardı: bugünü değil, yarını kurmak.",
        "Yağ fabrikasını kurduğunda tesisin kapasitesini o günün ihtiyacına göre değil, gelecek on yılın tüketimine göre planlamış.",
        "İlk yıllarda fabrikanın bir bölümü boş kalmış.",
        "Çevresindekiler bunu israf olarak görmüş olabilir.",
        "Ama on yıl sonra o boş alan dolmuş.",
        "Büyük düşünen, ilk günlerde pahalı görünen kararları verir.",
    ],
    "plan": [
        S(yat="fabrika_yeni"),
        S("Yağ fabrikasını kurduğunda", yat="fabrika_ici", karart=0.45, o=[Y("10 YIL SONRASI", 960, 300, bo=130, r=GOLD, bas=2.6, g="pop")]),
        S("İlk yıllarda fabrikanın", yat="fabrika_sepya"),
        S("Ama on yıl sonra", yat="fabrika_yeni", h="zo"),
        S("Büyük düşünen", yat="sabri_renkli"),
    ]})

# ------------------------------------------------------------------ 7 YILDIZ HOLDING
sahneler.append({
    "bolum": "Yıldız Holding doğuyor", "etiket": "07 · YILDIZ HOLDİNG",
    "satirlar": [
        "Fabrikalar çoğaldıkça bir soru ortaya çıkıyor: bu kadar büyüyen işi tek çatı altında nasıl yöneteceksin?",
        "Cevap 13 Kasım 1989’da geliyor.",
        "Ülker’in şirketleri bir araya getiriliyor ve Yıldız Holding doğuyor.",
        "Grup sadece bisküviyle yetinmiyor.",
        "1992’de yağ sektörüne, 1993’te süt ürünlerine giriyor ve Ülker İçim markası doğuyor.",
        "Sabri Ülker bu büyük grubun başında 2000 yılına kadar kalıyor.",
        "O yıl başkanlığı oğlu Murat Ülker’e devrediyor.",
        "Geride onlarca fabrika, yüzlerce marka ve binlerce çalışan bırakıyor.",
    ],
    "plan": [
        S(yat="fabrika_hava", karart=0.0),
        S("Cevap 13 Kasım", yat="yildiz_bina", karart=0.55, o=[O("takvim", 960, 330, b=1.3, metin="13", ay="KASIM", bas=0.3, dg=None), Y("1989", 960, 640, bo=170, r=GOLD, bas=1.2, g="pop")]),
        S("Ülker’in şirketleri bir", yat="yildiz_logo"),
        S("Grup sadece bisküviyle", yat="yildiz_bina"),
        S("1992’de yağ sektörüne", pano=[P("icim_banner", "1993’te süt ürünlerine"), P("icim_urunler", "Ülker İçim markası")],
          notlar=[{"m": "1992\nYAĞ", "x": 330, "y": 200, "aci": -3, "an": "1992’de yağ sektörüne"}, {"m": "1993\nSÜT · İÇİM", "x": 1590, "y": 200, "aci": 3, "an": "1993’te süt ürünlerine"}]),
        S("Sabri Ülker bu büyük", yat="sabri_yasli", et="SABRİ ÜLKER"),
        S("O yıl başkanlığı", yat="murat_yildiz", et="MURAT ÜLKER"),
        S("Geride onlarca fabrika", yat="fabrika_yeni", h="zo", karart=0.55,
          o=[Y("ONLARCA FABRİKA", 960, 260, bo=100, r=WH, bas=0.3), Y("YÜZLERCE MARKA", 960, 430, bo=100, r=WH, bas=1.5), Y("BİNLERCE ÇALIŞAN", 960, 600, bo=100, r=GOLD, bas=2.8)]),
    ]})

# ------------------------------------------------------------------ 8 IKINCI KUSAK
sahneler.append({
    "bolum": "İkinci kuşak ve dünya sahnesi", "etiket": "08 · DÜNYA SAHNESİ",
    "satirlar": [
        "1959 doğumlu Murat Ülker, Boğaziçi Üniversitesi mezunu.",
        "1984’te Ülker Grubu’na kontrol koordinatörü olarak katılıyor.",
        "Babası kadar mütevazı olmasa da en az onun kadar iddialı: şirketi hep global bir dev olarak görüyor.",
        "Ve bu hayal gerçek oluyor.",
        "2008’de lüks çikolata markası Godiva satın alınıyor.",
        "2014’ün başında Amerikalı DeMet’s Candy Company, aynı yılın kasımında ise İngiliz United Biscuits alınıyor.",
        "Bu satın alma, bir Türk şirketinin yaptığı en büyük uluslararası satın alma olarak kayıtlara geçiyor.",
        "Yıldız Holding dünyanın en büyük bisküvi üreticilerinden biri hâline geliyor.",
    ],
    "plan": [
        S(klip="ozel/ulker_murat.mp4", et="MURAT ÜLKER"),
        S("1984’te Ülker Grubu’na", yat="murat_yakin", et="MURAT ÜLKER"),
        S("Babası kadar mütevazı", pano=[P("sabri_renkli", "Babası kadar mütevazı"), P("murat_yildiz", "en az onun")]),
        S("2008’de lüks", pano=[P("murat_godiva", "2008’de lüks"), P("godiva_etkinlik", "Godiva satın alınıyor")]),
        S("2014’ün başında Amerikalı", pano=[P("turtles", "2014’ün başında Amerikalı"), P("ub_logo", "aynı yılın kasımında"), P("mcvities", "İngiliz United Biscuits")]),
        S("Bu satın alma, bir", yat="yildiz_bina", karart=0.6,
          o=[HARITA([-80, 28, 45, 58], [TR(0.1, etiket=False), {"ulke": "840", "renk": RED, "bas": 1.0}, {"ulke": "826", "renk": RED, "bas": 1.8}],
                    [{"a": IST, "b": [-74.0, 40.7], "bas": 1.0, "sure": 2.0, "etiket": "ABD", "kavis": 0.3, "boyut": 30},
                     {"a": IST, "b": [-0.12, 51.5], "bas": 1.8, "sure": 1.6, "etiket": "İNGİLTERE", "kavis": 0.3, "boyut": 30}])]),
        S("Yıldız Holding dünyanın", yat="mcvities", h="zo"),
    ]})

# ------------------------------------------------------------------ 9 FUTBOL
sahneler.append({
    "bolum": "Futbol aşkı: Fenerbahçe ve Ülkerspor", "etiket": "09 · FENERBAHÇE VE ÜLKER",
    "satirlar": [
        "Murat Ülker’in iş dünyası kadar büyük bir tutkusu daha var: spor, özellikle de Fenerbahçe.",
        "1993’te Ülkerspor basketbol kulübünün kuruluşuna destek veriyor.",
        "Kulüp sonradan Fenerbahçe Ülker adını alıyor ve yıllar içinde dört kez lig şampiyonluğu yaşıyor.",
        "Anlatılana göre Sabri Ülker, kulübün kurulmasına bir şartla izin vermiş: şampiyonluk.",
        "Sonra stadyum geliyor.",
        "Fenerbahçe’nin futbol stadı yıllarca Ülker Stadyumu adını taşıyor.",
        "İsim hakkı için bir sezonluk bedel 9 milyon dolar, toplamda 90 milyon dolar.",
        "Sözleşme 2024–2025 sezonuyla sona eriyor.",
        "Basketbol takımlarının oynadığı Ülker Spor ve Etkinlik Salonu’nu ise Murat Ülker yaptırıp Fenerbahçe’ye hibe ediyor.",
        "Bir programda, Fenerbahçe’ye bugüne kadar 500 milyon dolar verdiğini söylüyor.",
        "Ve 2025’te hikâyenin ilginç bir bölümü geliyor.",
        "Stadyumun yeni isim sponsoru, ABD merkezli yoğurt markası Chobani oluyor: stadyum isim hakkı için 10, Avrupa maçları forma göğsü için 4 milyon euro.",
        "Murat Ülker devir teslimin ardından şunu paylaşıyor: “Bu bir devir teslim değil, nöbetteyiz.”",
        "Ülker, Halley markasıyla forma sponsorluğuna ve salonun isim sponsorluğuna devam ediyor.",
        "Yani bir bisküvi imparatorluğu ile bir yoğurt imparatorluğu, aynı kulübün çatısı altında buluşuyor.",
    ],
    "plan": [
        S(yat="murat_fb", et="MURAT ÜLKER"),
        S("1993’te Ülkerspor", yat="forma", et="ÜLKERSPOR · ESKİ FORMA"),
        S("Kulüp sonradan Fenerbahçe", yat="basket_ulker"),
        S("yıllar içinde dört kez", yat="sampiyon", karart=0.3, o=[N(4, 960, 210, bo=180, son="× LİG ŞAMPİYONU", say=1.0, r=GOLD)]),
        S("Anlatılana göre", yat="sampiyon", h="zo", karart=0.0),
        S("Sabri Ülker, kulübün", yat="sabri_yasli", et="SABRİ ÜLKER"),
        S("Sonra stadyum geliyor", yat="fb_stadyum"),
        S("İsim hakkı için bir", yat="fb_stadyum", h="zo", karart=0.58,
          o=[N(9, 520, 250, bo=170, say=0.8, r=GOLD), Y("MİLYON $ · BİR SEZON", 520, 400, bo=52, r=WH, bas=0.8),
             N(90, 1400, 250, bo=170, bas=2.4, say=1.0, r=GOLD), Y("MİLYON $ · TOPLAM", 1400, 400, bo=52, r=WH, bas=3.0)]),
        S("Basketbol takımlarının oynadığı", pano=[P("salon", "Basketbol takımlarının oynadığı"), P("arena", "Murat Ülker yaptırıp")]),
        S("Bir programda, Fenerbahçe’ye", yat="murat_fener", karart=0.45, o=[N(500, 1440, 250, bo=170, say=1.6, r=GOLD), Y("MİLYON $", 1440, 400, bo=60, r=WH, bas=1.0)]),
        S("Ve 2025’te hikâyenin", yat="chobani"),
        S("stadyum isim hakkı için 10", yat="chobani", h="zo", karart=0.58,
          o=[N(10, 520, 250, bo=170, say=0.8, r=GOLD), Y("MİLYON € · STADYUM İSMİ", 520, 400, bo=48, r=WH, bas=0.8),
             N(4, 1400, 250, bo=170, bas=2.0, say=0.6, r=GOLD), Y("MİLYON € · AVRUPA FORMASI", 1400, 400, bo=48, r=WH, bas=2.6)]),
        S("Murat Ülker devir teslimin", yat="murat_fener", h="zo", karart=0.5, o=[Y("“NÖBETTEYİZ”", 1400, 330, bo=100, r=GOLD, bas=2.6, g="pop")]),
        S("Ülker, Halley markasıyla", pano=[P("halley", "Ülker, Halley markasıyla"), P("salon", "salonun isim sponsorluğuna")]),
        S("Yani bir bisküvi", pano=[P("basket_ulker", "Yani bir bisküvi"), P("chobani", "bir yoğurt imparatorluğu")]),
    ]})

# ------------------------------------------------------------------ 10 PLADIS
sahneler.append({
    "bolum": "pladis: yedi yıldızlı bir isim", "etiket": "10 · PLADİS",
    "satirlar": [
        "2016’da bütün bu markalar tek bir çatıda birleşiyor: pladis.",
        "İsmin hikâyesi çok güzel.",
        "Yedi yıldızdan oluşan takımyıldızı Pleiades’ten, yani bizim dilimizde Ülker kümesinden geliyor.",
        "Hem gökyüzüne hem de grubun en bilinen markasına gönderme yapıyor.",
        "Birleşme sırasında rakamlar şöyle: 5,2 milyar dolar yıllık ciro, 14 ülkede üretim, 300’ün üzerinde marka.",
        "Bugün pladis, kendi açıklamasına göre bisküvide dünyanın ikinci, çikolatada yedinci büyük şirketi.",
    ],
    "plan": [
        S(yat="pladis_kolaj"),
        S("Yedi yıldızdan oluşan", o=[O("yildiz", 700, 300, b=0.8, bas=0.3, dg="pulse"), O("yildiz", 880, 230, b=0.7, bas=0.6, dg="pulse"), O("yildiz", 1050, 320, b=0.9, bas=0.9, dg="pulse"),
                                      O("yildiz", 1230, 250, b=0.7, bas=1.2, dg="pulse"), O("yildiz", 800, 470, b=0.7, bas=1.5, dg="pulse"), O("yildiz", 1000, 520, b=0.8, bas=1.8, dg="pulse"),
                                      O("yildiz", 1200, 460, b=0.7, bas=2.1, dg="pulse"), Y("PLEIADES · ÜLKER KÜMESİ", 960, 690, bo=76, r=GOLD, bas=3.0)]),
        S("Hem gökyüzüne hem", pano=[P("murat_pladis", "Hem gökyüzüne hem"), P("pladis", "grubun en bilinen markasına")]),
        S("Birleşme sırasında rakamlar", yat="pladis_kolaj", h="zo", karart=0.6,
          o=[Y("5,2", 400, 300, bo=190, r=GOLD, bas=0.4, g="pop"), Y("MİLYAR $ · YILLIK CİRO", 400, 450, bo=46, r=WH, bas=0.8),
             N(14, 960, 300, bo=190, bas=2.6, say=1.0, r=GOLD), Y("ÜLKEDE ÜRETİM", 960, 450, bo=46, r=WH, bas=3.0),
             N(300, 1520, 300, bo=190, son="+", bas=4.6, say=1.2, r=GOLD), Y("MARKA", 1520, 450, bo=46, r=WH, bas=5.0)]),
        S("Bugün pladis, kendi", yat="pladis_kolaj", karart=0.55,
          o=[Y("BİSKÜVİDE", 640, 280, bo=70, r=WH, bas=0.8), Y("2.", 640, 450, bo=230, r=GOLD, bas=1.4, g="pop"),
             Y("ÇİKOLATADA", 1280, 280, bo=70, r=WH, bas=3.0), Y("7.", 1280, 450, bo=230, r=GOLD, bas=3.6, g="pop")]),
    ]})

# ------------------------------------------------------------------ 11 BOYKOTLAR
sahneler.append({
    "bolum": "Boykot dalgaları", "etiket": "11 · BOYKOT DALGALARI",
    "satirlar": [
        "Bir marka bu kadar büyüyünce herkesin gözü üzerinde olur.",
        "Ülker de farklı dönemlerde farklı kesimlerin tepkisini çekiyor.",
        "Bu videoda taraf seçmiyoruz, sadece kayıtlara geçenleri anlatıyoruz.",
        "1997: 28 Şubat sürecinde, Ülker Grubu ürünlerinin askerler tarafından “alışveriş edilmemesi gereken markalar” listesine alındığı söylentisi yayılıyor.",
        "Tartışmalar yıllarca sürüyor.",
        "1999’da Sabri Ülker, kendisine ve şirkete yönelik iddialara sert bir açıklamayla cevap veriyor.",
        "2017: 1 Nisan’da yayınlanan “hesaplaşma zamanı yaklaşıyor” reklamı bir 1 Nisan şakasına gönderme yapıyor.",
        "Ama bazıları bunu darbe çağrısı olarak yorumluyor, şirket ceza alıyor ve bu kez muhafazakâr kesimlerden tepki geliyor.",
        "Murat Ülker durumu şöyle özetliyor: geçmişte laikler vuruyordu, sonra 1 Nisan olayı yaşandı, muhafazakârlar vurdu.",
        "2024: Şubat ayında sosyal medyada, Şok marketlerinde Starbucks ürünlerinin satılması gerekçesiyle boykot çağrıları yapılıyor.",
        "Ailenin bir üyesinin Starbucks ziyareti de tartışılıyor.",
        "Ülker’in açıklamasına göre ziyaret boykottan önceydi, bir nezaket ziyaretiydi ve İsrail’e herhangi bir destek söz konusu değildi.",
        "2025 Mart: Siyasi bir boykot çağrısı geliyor.",
        "Ülker’in adı paylaşılan bazı listelerde görünüyor, sonra listeden çıkarılıyor.",
        "Murat Ülker bu süreçte “Marka hep aynı yerde duruyor” diyor.",
        "Bu hikâye bize şunu gösteriyor: büyük bir marka, ne kadar dikkatli olursa olsun, toplumsal ve siyasi gerilimlerin tam ortasında kalabiliyor.",
    ],
    "plan": [
        S(yat="mutluluk_fab"),
        S("Bu videoda taraf", yat="yildiz_logo", karart=0.45, o=[Y("TARAF SEÇMİYORUZ", 960, 400, bo=110, r=WH, bas=0.8)]),
        S("1997: 28 Şubat", yat="luks", karart=0.62,
          o=[Y("1997", 960, 260, bo=230, r=GOLD, bas=0.2, g="pop"), Y("28 ŞUBAT SÜRECİ", 960, 470, bo=80, r=WH, bas=1.0), Y("“SÖYLENTİ”", 960, 600, bo=84, r=RED, bas=3.6, g="pop")]),
        S("Tartışmalar yıllarca sürüyor", yat="gazete1999", et="1999 · GAZETE KUPÜRÜ"),
        S("2017: 1 Nisan’da", yat="reklam1", et="2017 · ÜLKER REKLAMI"),
        S("hesaplaşma zamanı yaklaşıyor reklamı", yat="reklam2", et="2017 · ÜLKER REKLAMI"),
        S("Ama bazıları bunu", yat="tv_haber", et="2017 · TV HABERİ"),
        S("Murat Ülker durumu şöyle", yat="murat_fener", et="MURAT ÜLKER"),
        S("2024: Şubat ayında", yat="starbucks_sag", et="2024 · ŞUBAT"),
        S("Ülker’in açıklamasına göre", yat="fabrika_yeni"),
        S("2025 Mart", yat="yildiz_bina", h="zo", karart=0.62,
          o=[Y("2025 · MART", 960, 300, bo=150, r=GOLD, bas=0.2, g="pop"), Y("BOYKOT LİSTESİ", 960, 520, bo=90, r=WH, bas=1.6)]),
        S("Ülker’in adı paylaşılan", yat="fabrika_hava", karart=0.62, o=[Y("BOYKOT LİSTESİ", 960, 300, bo=96, r=WH, bas=0.2), Y("ADI LİSTEDEN ÇIKARILDI", 960, 480, bo=96, r=GOLD, bas=2.6, g="pop")]),
        S("Murat Ülker bu süreçte", yat="murat_yakin", karart=0.4, et="MURAT ÜLKER", o=[Y("“MARKA HEP AYNI YERDE DURUYOR”", 960, 200, bo=70, r=WH, bas=1.6)]),
        S("Bu hikâye bize şunu", yat="logo", h="zo"),
    ]})

# ------------------------------------------------------------------ 12 KAPANIS
sahneler.append({
    "bolum": "Kapanış", "etiket": "12 · KAPANIŞ",
    "satirlar": [
        "Bir hanın küçük odasında, iki kardeşle üç çalışanla başlayan bir bisküvi.",
        "Bir romandan alınmış bir isim.",
        "Müşteri şikâyeti için Mersin’e giden bir kurucu.",
        "On yıl sonrasını düşünerek kurulan tesisler.",
        "Bu hikâye bize büyük işlerin büyük sermayeyle değil, doğru değerlerle ve sabırla başladığını gösteriyor.",
        "Sana bir soru: Bugün elinde olan küçük bir fikir, yirmi yıl sonra ne olabilir?",
        "Yoruma yaz.",
        "Ve bu tarz gerçek şirket hikâyelerini kaçırmak istemiyorsan kanala abone olmayı unutma.",
    ],
    "plan": [
        S(yat="etiket_eski"),
        S("Bir romandan alınmış", yat="kitap"),
        S("Müşteri şikâyeti için", yat="sabri_yasli"),
        S("On yıl sonrasını düşünerek", yat="fabrika_hava"),
        S("Bu hikâye bize büyük", yat="sabri_ogullar", h="zo"),
        S("Sana bir soru", yat="logo", karart=0.5, o=[Y("ELİNDEKİ KÜÇÜK FİKİR", 960, 300, bo=96, r=WH, bas=0.6), Y("20 YIL SONRA?", 960, 470, bo=140, r=GOLD, bas=1.8, g="pop")]),
        S("Ve bu tarz gerçek", yat="potibor", h="zo"),
    ]})

plan = {
    "id": "ulker",
    "kanal": "finans",
    "foto_on": "ulker_",
    "baslik": "Ülker Fırtınası: Adını Bir Romandan Alan, İsmi Boykotlara Karışan Ama Yıkılmayan Türk Devi",
    "aciklama": ("Ülker Fırtınası: Ülker nasıl kuruldu? 1944’te Eminönü’ndeki Nohutçu Han’da iki kardeşin küçük bir atölyesiyle başlayan Ülker’in hikâyesi: Sabri Ülker’in Kırım’dan İstanbul’a yolu, "
                 "ismin bir romandan gelmesi rivayeti, Mersin’e giden kurucu, Yıldız Holding, Godiva ve United Biscuits satın almaları, pladis, Fenerbahçe ile bağı ve boykot tartışmaları.\n\n"
                 "Bölümler:\n0:00 Açılış\n\n"
                 "Bu video Ülker, Yıldız Holding ya da pladis ile bağlantılı değildir; bilgilendirme amaçlıdır. Bazı görseller arşiv, ürün ya da temsili görsellerdir; kapak görseli temsilidir. "
                 "Bazı ayrıntılar (ismin romandan gelmesi gibi) kaynaklarda rivayet olarak geçer. Video yatırım tavsiyesi içermez.\n\n"
                 "Kaynaklar: Yıldız Holding ve pladis kurumsal sayfaları, Forbes Türkiye, Capital, Hürriyet Daily News, dönemin basın haberleri."),
    "etiketler": ["ülker", "ülker hikayesi", "sabri ülker", "murat ülker", "ülker nasıl kuruldu", "yıldız holding", "pladis", "godiva", "marka hikayeleri",
                  "şirket hikayeleri", "çikolatalı gofret", "fenerbahçe ülker", "united biscuits"],
    "muzik": "merak",
    "outro_sn": 8,
    "abone_ifadesi": "kanala abone",
    "sahneler": sahneler,
    "yorum": "Bugün elinde olan küçük bir fikir, yirmi yıl sonra ne olabilir? Yaz, birlikte bakalım.",
}
plan["kapak"] = "kapak_aday/uzun_ulker_kapak.jpg"
with open("uzun_ulker.json", "w", encoding="utf-8") as f:
    json.dump(plan, f, ensure_ascii=False, indent=1)
print("sahne", len(sahneler), "plan", sum(len(s["plan"]) for s in sahneler), "kelime", sum(len(" ".join(s["satirlar"]).split()) for s in sahneler))
