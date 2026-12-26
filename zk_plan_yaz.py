"""Z kusagi uzun video plani -> uzun_zkusagi.json (scene plan, v3)."""
import json

SARI = [255, 205, 40]
KIRMIZI = [235, 64, 52]
YESIL = [70, 200, 120]
BEYAZ = [244, 241, 232]
MAVI = [96, 140, 230]


def T(metin, x, y, boyut=90, bas=0.5, renk=SARI, giris="pop"):
    return {"n": "yazi", "metin": metin, "x": x, "y": y, "boyut": boyut, "bas": bas, "giris": giris, "renk": renk}


def CZ(*og):
    return {"ogeler": list(og)}


def F(g, an, h="zi", cz=None, kr=0.0, odak=None, ad=None):
    d = {"g": g, "an": an, "h": h}
    if cz:
        d["cizim"] = CZ(*cz)
        d["karart"] = kr or 0.38
    if odak:
        d["odak"] = odak
    if ad:
        d["ad_etiket"] = ad
    return d


def Z(g, an, hedefler, ad=None, cz=None):
    d = {"zoom": {"g": g, "hedefler": hedefler}, "an": an}
    if ad:
        d["ad_etiket"] = ad
    if cz:
        d["cizim"] = CZ(*cz)
    return d


def H(an, kutu, vurgu="sari"):
    return {"an": an, "kutu": kutu, "vurgu": vurgu}


def Q(n, x, y, bas=0.4, b=1.3, dongu="bob"):
    return {"n": n, "x": x, "y": y, "b": b, "bas": bas, "giris": "pop", "dongu": dongu}


def HV(sorgu, an, yedek, cz=None, kr=0.3, ad=None):
    d = {"hv": sorgu, "an": an, "yedek": yedek, "h": "zi"}
    if cz:
        d["cizim"] = CZ(*cz)
        d["karart"] = kr
    if ad:
        d["ad_etiket"] = ad
    return d


def A(sorgu, sonuc, an, hedefler, ad=None):
    d = {"arama": {"sorgu": sorgu, "sonuc": sonuc, "hedefler": hedefler}, "an": an}
    if ad:
        d["ad_etiket"] = ad
    return d


def B(bul, an, vurgu="sari"):
    """OCR ile bulunan ifadenin tam ustunu cizen hedef."""
    return {"an": an, "bul": bul, "kutu": [0, 0, 1, 1], "vurgu": vurgu}


sahneler = []

# ---------------------------------------------------------------- AÇILIŞ
sahneler.append({
    "etiket": "01 · AÇILIŞ", "bolum": "Açılış",
    "satirlar": [
        "2,7 milyon genç. Ne okuyor, ne çalışıyor.",
        "Saat öğlen 1. Bir genç yeni uyanıyor. Elinde telefon, önünde boş bir gün.",
        "Annesi mutfaktan sesleniyor: Kaç gündür iş bakıyorsun? Cevap kısa: İş yok ki anne.",
        "Türkiye'de milyonlarca evde buna çok benzer bir sabah yaşanıyor.",
        "Gerçek rakam şu: 15 ile 24 yaş arasındaki her dört gençten biri ne okuyor ne çalışıyor. TÜİK'e göre oran yüzde 23. Yani yaklaşık 2,7 milyon genç.",
        "Büyükler diyor ki: Çalışmak istemiyorlar, tembeller. Gençler diyor ki: Çalışmak isteriz, ama nerede?",
        "Bu videoda bu kavgayı birlikte çözüyoruz. Gençler gerçekten çalışmak istemiyor mu? Diploma neden eskisi gibi iş getirmiyor? Telefondaki hayat gençleri nasıl etkiliyor? Ve 2027'de bizi ne bekliyor?",
        "Finans dilinde bu bir kayıp sermaye hikâyesi. Çünkü bir ülkenin en değerli yatırımı gençleri, ve o yatırım evde bekliyor.",
    ],
    "plan": [
        {"zoom": {"g": "neet_text", "hedefler": [H("ne okuyor", [0.10, 0.03, 0.92, 0.16])]},
         "graf": {"tip": "sayac", "hedef": 2.7, "ondalik": 1, "son": " MİLYON GENÇ", "baslik": "NE OKUYOR, NE ÇALIŞIYOR", "kaynak": "TÜİK · Gençlik 2025", "an": "2,7 milyon"},
         "ad_etiket": "TÜİK · 2025"},
        F("uyuyan", "Saat öğlen 1", "zi"),
        F("kanepe", "Annesi mutfaktan", "sol"),
        F("yagmur", "Cevap kısa", "zi"),
        F("sokak", "milyonlarca evde", "sag"),
        Z("neet_text", "Gerçek rakam şu", [
            H("yüzde 23", [0.10, 0.03, 0.92, 0.16]),
            H("Yani yaklaşık", [0.10, 0.77, 0.92, 0.90], "buyutec"),
        ], ad="TÜİK · 2025"),
        F("ilan", "Büyükler diyor ki", "zi", cz=[
            T("TEMBELLER!", 430, 300, 96, 0.5, KIRMIZI),
            T("İŞ YOK!", 1500, 300, 96, 2.9, SARI),
        ], kr=0.45),
        F("sokak", "Bu videoda bu kavgayı", "zo"),
        F("kanepe", "Finans dilinde bu", "zi", cz=[T("KAYIP SERMAYE", 960, 330, 104, 0.4, SARI)], kr=0.5),
    ],
})

# ---------------------------------------------------------------- BÖLÜM 1
sahneler.append({
    "etiket": "02 · TEMBEL Mİ?", "bolum": "Gerçekten tembel mi?",
    "satirlar": [
        "Önce şunu düzeltelim. O yüzde 23'lük grup, çalışmak istemeyenler demek değil. İçinde iş arayıp bulamayan da var, evde bakım yükü olan da, umudunu kaybedip aramayı bırakan da.",
        "Bir ipucu var: Gençlerde işsizlik geriledi, ama evde duran genç oranı biraz arttı. Yani bir kısım genç, aramaktan vazgeçmiş olabilir. Bu tembellik değil, umut kaybı.",
        "İkinci ipucu daha ilginç. Genç kadınlarda bu oran yüzde 31, genç erkeklerde yüzde 16. Neredeyse iki kat. Eğer sorun sadece istememek olsaydı, bu fark bu kadar büyük olmazdı.",
        "Peki gençler ne düşünüyor? Bir araştırmaya göre her on gençten yedisi, iş arasa bile kolay bulamayacağını düşünüyor. Ve gençlerin en büyük gelir kaynağı hâlâ aile desteği.",
        "TÜİK'in bir verisi daha var: Çalışan gençlerin yüzde 75'i işinden memnun, ama kazancından memnun olanlar sadece yüzde 52. Sorun işin kendisinden çok, kazancın yetmemesinde.",
        "Yani hikâye şu: Genç çalışmak istiyor ama kapılar dar, maaşlar düşük. Ev de bir süre sonra bekleme odasına dönüyor.",
    ],
    "plan": [
        F("kanepe", "Önce şunu düzeltelim", "zi"),
        F("ilan", "İçinde iş arayıp", "sag"),
        Z("neet_text", "Bir ipucu var", [
            H("Gençlerde işsizlik geriledi", [0.10, 0.48, 0.92, 0.68]),
            H("evde duran genç", [0.10, 0.77, 0.92, 0.90]),
        ], ad="TÜİK · GENÇLİK 2025"),
        Z("neet_text", "İkinci ipucu daha", [
            H("Genç kadınlarda bu oran", [0.10, 0.90, 0.92, 0.98]),
        ]),
        Z("neet_graf", "Neredeyse iki kat", [
            H("Neredeyse iki kat", [0.48, 0.50, 0.68, 0.86], "buyutec"),
        ]),
        F("kanepe", "Peki gençler ne", "sag", cz=[T("%72", 960, 320, 170, 0.8, SARI)], kr=0.5),
        Z("memnun", "TÜİK'in bir verisi", [
            H("yüzde 75'i işinden", [0.08, 0.30, 0.93, 0.44]),
            H("sadece yüzde 52", [0.08, 0.40, 0.93, 0.52], "buyutec"),
        ], ad="TÜİK · YAŞAM MEMNUNİYETİ"),
        F("yagmur", "Yani hikâye şu", "zo", cz=[T("KAPILAR DAR", 560, 330, 92, 0.4, KIRMIZI), T("MAAŞLAR DÜŞÜK", 1360, 330, 92, 1.6, SARI)], kr=0.45),
    ],
})

# ---------------------------------------------------------------- BÖLÜM 2
sahneler.append({
    "etiket": "03 · DİPLOMA", "bolum": "Diploma neden iş getirmiyor?",
    "satirlar": [
        "Bizim kuşağın hikâyesi basitti: Oku, diplomayı al, işe gir. Annelerimiz babalarımız bunu söylerdi.",
        "Bugün o cümle çatlamış durumda. TÜİK'e göre son on yılda mezun olanların yaklaşık beşte biri kayıtlı bir işte çalışmıyor. Eurostat verilerine göre Türkiye, 2024'te 33 ülke arasında üniversite mezunlarının işsizliğinin genel işsizliği aştığı tek ülke oldu. 25-34 yaş arası işsizlerin neredeyse yarısı, yani yüzde 49'u yükseköğretim mezunu.",
        "Bunu bir düşün: Dört yıl okuyorsun, aile borçlanıyor, sonra deneyimin yok diye kapıdan çevriliyorsun. Deneyim kazanmak için de iş gerekiyor. Gençlerin dediği deneyim açmazı tam bu.",
        "Peki gençler nereye bakıyor? Bir araştırmada Z kuşağının yüzde 43'ü devlet memuru olmak istiyor, kendi işini kurmak isteyen sadece yüzde 16. Eski bir Ipsos araştırmasında ise gençlerin çoğu kendi işini hayal ediyordu. İki sonuç farklı, ama ortak mesaj şu: Ya güvence, ya büyük kazanç. Ortası cazip gelmiyor.",
        "Finans dilinde buna risk iştahı diyoruz. Bu nesilde iştah ikiye bölünmüş: Biri sabit maaşı isteyen, biri her şeyi kazanmak isteyen. Sıradan bir özel sektör işi ise ikisine de uymuyor.",
    ],
    "plan": [
        F("diploma_oda", "Bizim kuşağın hikâyesi", "zi"),
        F("ilan", "Bugün o cümle", "zo", cz=[T("5'TE 1", 960, 330, 190, 1.4, SARI)], kr=0.5),
        Z("tepav1", "Eurostat verilerine göre", [
            H("33 ülke arasında", [0.06, 0.64, 0.96, 0.80], "buyutec"),
            H("tek ülke oldu", [0.06, 0.78, 0.96, 0.95]),
        ], ad="EUROSTAT · TEPAV"),
        Z("tepav2", "25-34 yaş arası", [
            H("yükseköğretim mezunu", [0.04, 0.58, 0.96, 0.80]),
        ], ad="TEPAV · TÜİK VERİSİ"),
        F("ilan", "Bunu bir düşün", "sol"),
        F("diploma_oda", "Deneyim kazanmak için", "zo", cz=[T("DENEYİM AÇMAZI", 960, 330, 100, 0.5, SARI)], kr=0.5),
        F("sokak", "Peki gençler nereye", "zi", cz=[T("MEMUR %43", 520, 300, 92, 0.8, MAVI), T("KENDİ İŞİM %16", 1400, 300, 92, 1.8, SARI)], kr=0.5),
        F("kanepe", "Finans dilinde buna", "sag", cz=[T("RİSK İŞTAHI", 960, 330, 104, 0.4, SARI)], kr=0.5),
    ],
})

# ---------------------------------------------------------------- BÖLÜM 3
sahneler.append({
    "etiket": "04 · TELEFON", "bolum": "Telefondaki dünya ve kolay para",
    "satirlar": [
        "Gençler günü nerede geçiriyor? Telefonda. Yeşilay'ın raporuna göre Türkiye'de haftalık sosyal medya süresi 25 saat. Dünya ortalaması 19. Televizyon ise gençler için bitmiş gibi: RTÜK'e göre Z kuşağının günlük TV süresi 2022'de bir saat kırk dakikayken 40 dakikaya indi.",
        "Şimdi o ekrana bir bakalım. Yurt dışında villa, sabah beş rutini, pasif gelir videoları, üç ayda zengin ol vaatleri. Hepsi beş saniyelik klipler.",
        "Burada finansta önemli bir yanılgı var: Hayatta kalan yanılgısı. Sosyal medyada sadece kazananları görürsünüz. Kaybedenler video çekmez. Bu yüzden kolay para sandığımızdan çok daha yaygın görünür.",
        "Haberlere göre bir kısım genç bu hayalle yasa dışı bahse, riskli kripto işlemlerine, hatta sosyal medyadan senetle anında kredi veren tefecilere yöneliyor. Bunların sayısı hakkında net bir rakam yok, ama haberler tek tek hikâyeleri anlatıyor: Bir borç, onu kapatmak için yeni bir risk, sonra yeni bir borç.",
        "Bu bir gençlik suçu değil. Üstelik bu tuzakları kuranlar genç değil. Gençler hedef, ve çok zaman yalnız kalıyor.",
    ],
    "plan": [
        F("sosyal", "Gençler günü nerede", "zi"),
        Z("yesilay", "Yeşilay'ın raporuna göre", [
            H("Yeşilay'ın raporuna", [0.03, 0.03, 0.22, 0.32], "buyutec"),
        ], ad="YEŞİLAY · SOSYAL MEDYA RAPORU", cz=None),
        F("sosyal", "haftalık sosyal medya", "sol", cz=[T("TÜRKİYE 25 SAAT", 560, 330, 84, 0.5, SARI), T("DÜNYA 19 SAAT", 1360, 330, 84, 1.9, BEYAZ)], kr=0.5),
        F("uyuyan", "Televizyon ise gençler", "zo", cz=[T("1 SA 40 DK", 560, 330, 92, 0.6, BEYAZ), T("40 DK", 1380, 330, 150, 2.4, KIRMIZI)], kr=0.55),
        {"tel": {"sorgu": "para kazanma yolları", "sonuclar": ["Evden kolay para kazan", "3 ayda zengin ol", "Pasif gelir sırları"], "baslik": "KOLAY\nPARA?"},
         "an": "Şimdi o ekrana"},
        F("kafe", "Burada finansta önemli", "zi", cz=[T("HAYATTA KALAN", 960, 300, 100, 0.4, SARI), T("YANILGISI", 960, 420, 100, 0.7, SARI)], kr=0.52),
        F("yagmur", "Haberlere göre", "sag", cz=[T("BAHİS", 380, 330, 76, 0.5, KIRMIZI), T("RİSKLİ KRİPTO", 960, 330, 76, 1.2, SARI), T("TEFECİ", 1540, 330, 76, 2.0, KIRMIZI)], kr=0.55),
        F("yagmur", "Bu bir gençlik suçu", "zo"),
    ],
})

# ---------------------------------------------------------------- BÖLÜM 4
sahneler.append({
    "etiket": "05 · DİL VE TAVIR", "bolum": "Gençlerin dili ve tavırları",
    "satirlar": [
        "Şöyle bir sahne düşünün. Bir iş ilanı var: Dinamik ve hızlı tempolu bir ekip, rekabetçi ortam. Bir genç bunu okuyor ve arkadaşına yazıyor: Maaş yazmıyor, red flag.",
        "Red flag, uzak durulacak işaret demek. Mid, ne iyi ne kötü, sıradan. Cringe, başkası adına utanmak. Slay, bir işi harika yapmak. Ghostlamak, mesajı okuyup kaybolmak. Gaslighting, birine kendi yaşadığından şüphe ettirmek. Bir de delulu, locked in, aura gibi laflar var; bunları gençlerin kendi aralarında sık kullandığı söyleniyor.",
        "Bu sözlük sadece espri değil. Bir grubun biz deme biçimi. Bizim kuşak da kendi döneminde öyle yaptı.",
        "Ama bu dilin altında ciddi bir olgunluk da var. Deloitte'un 44 ülkede yaptığı 2026 araştırmasına göre Z kuşağı ve milenyumların sadece yüzde 6'sı yöneticilik makamını asıl hedef saydı. Sebebi stres ve tükenmişlik. Yüzde 69'u ise konutun maliyeti kariyer kararını etkilediğini söylüyor. Yani artık her şeyini işe ver değil, sürdürülebilir bir hayat arıyorlar.",
        "Bu tavra büyükler çalışmak istemiyor diyor. Gençler ise kendimi yakmak istemiyorum diyor.",
    ],
    "plan": [
        F("ilan", "Şöyle bir sahne", "zi", cz=[T("MAAŞ YAZMIYOR = RED FLAG", 960, 300, 70, 3.5, KIRMIZI)], kr=0.2),
        F("kafe", "Red flag, uzak", "zi", cz=[T("RED FLAG", 540, 300, 80, 0.3, KIRMIZI), T("MID", 1380, 300, 80, 2.2, BEYAZ)], kr=0.5),
        F("kafe", "Cringe, başkası adına", "sag", cz=[T("CRINGE", 540, 300, 80, 0.2, SARI), T("SLAY", 1380, 300, 80, 2.0, YESIL)], kr=0.5),
        F("sosyal", "Ghostlamak, mesajı okuyup", "zi", cz=[T("GHOST", 540, 300, 80, 0.2, BEYAZ), T("GASLIGHTING", 1380, 300, 76, 2.2, KIRMIZI)], kr=0.5),
        F("kafe", "Bu sözlük sadece", "zo"),
        F("sokak", "Ama bu dilin", "zi", cz=[T("%6", 560, 330, 190, 5.0, SARI), T("%69", 1380, 330, 190, 11.0, MAVI)], kr=0.5, ad="DELOITTE · 2026"),
        F("kanepe", "Bu tavra büyükler", "sag", cz=[T("ÇALIŞMAK İSTEMİYOR", 560, 330, 62, 0.5, KIRMIZI), T("KENDİMİ YAKMAK İSTEMİYORUM", 1360, 330, 56, 2.4, SARI)], kr=0.55),
    ],
})

# ---------------------------------------------------------------- BÖLÜM 5
sahneler.append({
    "etiket": "06 · ERTELENEN HAYAT", "bolum": "Evdeki gençlik ve ertelenen hayat",
    "satirlar": [
        "Bir genç düşünün: Yirmi dört yaşında, mezun, hâlâ çocuk odasında. Arkadaşlarıyla buluşmak için bile bütçe yapıyor. Kafe yerine evde dizi, tatil yerine kısa gezi.",
        "Deloitte raporuna göre Z kuşağının yüzde 55'i evlilik, çocuk sahibi olma, iş kurma ya da eğitime devam etme gibi kararları parasızlık nedeniyle erteliyor. Evden ayrılmak, kira maliyeti yüzünden hayal oluyor.",
        "Bunun ekonomiye iki etkisi var. Birincisi kayıp. Çalışmayan genç, ödenmeyen vergi ve prim demek. Bu yük ailelerin bütçesine biniyor.",
        "İkincisi bir tuzak. Genç abonelik, oyun, kargo gibi küçük harcamalarla tüketiyor ama ev ya da şirket gibi kalıcı bir varlığa dönüşmüyor. Finans dilinde, birikim değil tüketimle büyümek.",
        "Sorun çalışmak istememekten çok, bir hayat kurmanın maliyeti ile gelir arasındaki makasın açılması.",
    ],
    "plan": [
        F("diploma_oda", "Bir genç düşünün", "zi"),
        Z("bloom", "Deloitte raporuna göre", [
            H("Deloitte raporuna göre", [0.03, 0.20, 0.97, 0.40]),
            H("yüzde 55'i", [0.04, 0.64, 0.96, 0.75], "buyutec"),
        ], ad="BLOOMBERG HT · DELOITTE"),
        F("yagmur", "Bunun ekonomiye iki", "zi"),
        F("kafe", "İkincisi bir tuzak", "sag", cz=[T("TÜKETİM", 560, 330, 100, 0.8, KIRMIZI), T("BİRİKİM", 1360, 330, 100, 2.6, YESIL)], kr=0.55),
        F("diploma_oda", "Sorun çalışmak istememekten", "zo", cz=[T("MALİYET", 560, 330, 100, 0.6, KIRMIZI), T("GELİR", 1360, 330, 100, 1.6, YESIL)], kr=0.5),
    ],
})

# ---------------------------------------------------------------- BÖLÜM 6
sahneler.append({
    "etiket": "07 · EV VE ARABA", "bolum": "Ev ve araba hayal oldu",
    "satirlar": [
        "Şöyle bir hesap düşünün. Bir genç, telefonunda hesap makinesini açıyor. Önce bir telefon kaç aylık maaş diye bakıyor. Sonra araba. Sonra ev.",
        "2027'de net asgari ücret 36 bin 521 lira. Bu maaşın tamamını hiç harcamadan biriktirdiğinizi varsayalım. Haberlerdeki hesaba göre ortalama bir telefon bir aydan kısa sürede alınıyor. Ama 1,5 milyon liralık sıfır bir araba için yaklaşık 41 ay, yani 3 yıl 5 ay gerekiyor. Ortalama bir ev için ise 12 yıl 4 ay.",
        "Yani telefon bir ay, araba üç yıl, ev on iki yıl. Ve bu hesapta kira yok, yemek yok, fatura yok. Gerçek hayatta süre çok daha uzun.",
        "Bu sadece asgari ücretlinin derdi değil. BM'nin Kentler Raporu'na göre Türkiye'de ev sahibi olmak için ortalama 12,6 yıllık gelir gerekiyor ve Türkiye bu listede 183 ülke arasında 136'ncı sırada. Finans dilinde buna fiyat gelir oranı diyoruz. Oran yükseldikçe hayal uzaklaşır.",
        "Bir de şu var. TÜİK'e göre oturduğu evin sahibi olanların oranı 2020'de yüzde 57,8 iken 2024'te yüzde 56,1'e geriledi. Çok büyük bir düşüş değil, ama yön aşağı.",
        "O zaman genç ne yapıyor? Kimi aile evinde kalıyor, kimi uzaktan bir gün olur diye bakıyor, kimi yurt dışını düşünüyor. Ev ve araba bir zamanlar ilk maaşın ardından gelen hedefti. Şimdi ikincisi bile hayal diye anlatılıyor.",
    ],
    "plan": [
        F("kafe", "Şöyle bir hesap", "zi", odak=[0.85, 0.8], cz=[T("TELEFON?  ARABA?  EV?", 960, 330, 84, 2.0, SARI)], kr=0.45),
        F("telefon_haber_yedek", "x", "zi") if False else F("sosyal", "2027'de net asgari", "zi", cz=[T("36.521 TL", 960, 320, 160, 0.4, SARI)], kr=0.55),
        Z("telefon_haber", "Haberlerdeki hesaba göre", [
            H("bir aydan kısa", [0.0, 0.0, 1.0, 0.11]),
        ], ad="HABER · 2027 ASGARİ ÜCRET"),
        Z("oto_haber", "Ama 1,5 milyon", [
            H("41 ay", [0.0, 0.0, 0.62, 0.07]),
            H("yaklaşık 41 ay", [0.03, 0.74, 0.82, 0.83], "buyutec"),
            H("3 yıl 5 ay", [0.03, 0.86, 0.94, 0.95]),
        ]),
        Z("ev_haber", "Ortalama bir ev", [
            H("Ortalama bir ev", [0.10, 0.04, 0.82, 0.24]),
            H("12 yıl 4 ay", [0.10, 0.60, 0.82, 0.86], "buyutec"),
        ]),
        Z("ay148", "Yani telefon bir", [
            H("Yani telefon bir", [0.10, 0.42, 0.85, 0.72]),
        ]),
        F("araba", "Ve bu hesapta", "zi", cz=[T("KİRA YOK. YEMEK YOK.", 960, 330, 82, 0.4, BEYAZ), T("FATURA YOK.", 960, 440, 82, 1.2, BEYAZ)], kr=0.5),
        F("emlak", "Bu sadece asgari", "sol", cz=[T("12,6 YIL", 560, 330, 130, 0.6, SARI), T("183 ÜLKEDE 136.", 1360, 330, 86, 3.5, KIRMIZI)], kr=0.55, ad="BM · KENTLER RAPORU"),
        F("emlak", "Bir de şu var", "sag", cz=[T("%57,8", 560, 330, 130, 0.6, BEYAZ), T("%56,1", 1360, 330, 130, 3.0, KIRMIZI)], kr=0.55, ad="TÜİK · EV SAHİPLİĞİ"),
        F("diploma_oda", "O zaman genç ne", "zi"),
    ],
})

# ---------------------------------------------------------------- BÖLÜM 7
sahneler.append({
    "etiket": "08 · 2027", "bolum": "2027 için üç yol",
    "satirlar": [
        "Şimdi yarına bakalım. 2027'de bu hikâye üç yoldan birine gidebilir. Bunlar tahmin değil, düşünmek için senaryolar.",
        "Birinci yol, kırmızı yol. İşsizlik rakamı düşse bile evde duran genç sayısı yüksek kalır. Aile desteği uzar, ev ve evlilik daha da ertelenir.",
        "İkinci yol, sarı yol. Uzaktan çalışma ve dijital işler bir kısım gence gelir getirir. Ama diploma ile iş arasındaki uyumsuzluk sürer, herkes bu yola binemez.",
        "Üçüncü yol, yeşil yol. Staj ve mesleki eğitim güçlenir, şirketler genç alımına açılır, eğitim iş dünyasıyla birlikte yeniden kurulur.",
        "Hangisi olacak? Bu gençlerin tutumundan çok, ülkenin ne kadar nitelikli iş ürettiğine ve eğitimi nasıl yenilediğine bağlı.",
        "O zaman baştaki soruya dönelim: Z kuşağı çalışmak istemiyor mu? Elimizdeki veriler bunu tam desteklemiyor. Doğrusu şu: İş az, maaş düşük, diplomanın değeri sönük ve hayaller sosyal medyada şişirilmiş. Elbette bireysel tercihler de var. Ama bir nesli tek cümleyle suçlamak kolay, sorunu çözmek zor.",
        "Peki sizce Z kuşağı mı yanlış, yoksa sistem mi? Yorumlarda buluşalım! Beğenip abone olmayı unutmayın.",
    ],
    "plan": [
        F("sokak", "Şimdi yarına bakalım", "zi", cz=[T("2027", 960, 320, 200, 0.6, SARI)], kr=0.5),
        F("yagmur", "Birinci yol, kırmızı", "zi", cz=[T("KIRMIZI YOL", 960, 330, 110, 0.3, KIRMIZI)], kr=0.5),
        F("kafe", "İkinci yol, sarı", "sag", cz=[T("SARI YOL", 960, 330, 110, 0.3, SARI)], kr=0.5),
        F("sokak", "Üçüncü yol, yeşil", "sol", cz=[T("YEŞİL YOL", 960, 330, 110, 0.3, YESIL)], kr=0.5),
        F("ilan", "Hangisi olacak", "zo"),
        F("kanepe", "O zaman baştaki", "zi"),
        F("ilan", "Peki sizce Z", "zi", cz=[T("SİZCE SUÇLU KİM?", 960, 330, 110, 0.5, SARI)], kr=0.55),
    ],
})

# ---------------------------------------------------------------- KAPANIŞ
sahneler.append({
    "etiket": "09 · KAPANIŞ", "bolum": "Kapanış",
    "satirlar": [
        "Bir sonraki hazırlayacağımız videoda çok önemli bir konuyu işleyeceğiz: Türkiye'nin dev sektörü olan tekstil nasıl bitti? Kaçırmamak için MGO Finans'a abone olmayı ve bildirimleri açmayı unutmayın.",
    ],
    "plan": [
        F("sokak", "Bir sonraki hazırlayacağımız", "zi", kr=0.35),
        {"kanal": True, "an": "Kaçırmamak için"},
    ],
})


YENI = [
# ---- Acilis
[
    {"zoom": {"g": "neet_text", "hedefler": [B("oranı %23,3", "ne okuyor")]},
     "graf": {"tip": "sayac", "hedef": 2.7, "ondalik": 1, "son": " MİLYON GENÇ", "baslik": "NE OKUYOR, NE ÇALIŞIYOR", "kaynak": "TÜİK · Gençlik 2025", "an": "2,7 milyon"},
     "ad_etiket": "TÜİK · 2025"},
    F("uyuyan", "Saat öğlen 1", "zi"),
    F("kanepe", "Elinde telefon", "zi", cz=[Q("telefon", 1500, 300, 0.4, 1.4)], kr=0.2),
    F("kanepe", "Annesi mutfaktan", "sol"),
    F("yagmur", "Cevap kısa", "zi", cz=[T("İŞ YOK Kİ ANNE", 960, 320, 90, 1.6, SARI)], kr=0.35),
    HV(["city street people walking", "crowd walking city"], "milyonlarca evde", "sokak"),
    HV(["apartment building windows night", "city apartments night"], "buna çok benzer", "kanepe"),
    Z("neet_text", "Gerçek rakam şu", [B("oranı %23,3", "TÜİK'e göre"), B("%23,3 oldu.", "Yani yaklaşık")], ad="TÜİK · 2025"),
    F("ilan", "Büyükler diyor ki", "zi", cz=[T("TEMBELLER!", 430, 300, 96, 0.5, KIRMIZI)], kr=0.4),
    F("diploma_oda", "Gençler diyor ki", "zi", cz=[T("ÇALIŞMAK İSTERİZ,", 960, 280, 80, 0.4, SARI), T("AMA NEREDE?", 960, 380, 80, 1.3, BEYAZ)], kr=0.45),
    F("sokak", "Bu videoda bu kavgayı", "zo"),
    HV(["university graduation students", "graduation caps"], "Diploma neden", "diploma_oda", cz=[T("DİPLOMA?", 960, 320, 110, 0.4, SARI)], kr=0.3),
    HV(["scrolling smartphone social media", "phone scrolling"], "Telefondaki hayat", "sosyal", cz=[T("TELEFON", 960, 320, 110, 0.4, SARI)], kr=0.3),
    HV(["calendar new year", "calendar pages"], "Ve 2027'de", "sokak", cz=[T("2027", 960, 320, 150, 0.4, SARI)], kr=0.3),
    F("kanepe", "Finans dilinde bu", "zi", cz=[T("KAYIP SERMAYE", 960, 330, 104, 0.4, SARI)], kr=0.5),
],
# ---- Bolum 1
[
    F("kanepe", "Önce şunu düzeltelim", "zi"),
    F("ilan", "İçinde iş arayıp", "sag", cz=[T("İŞ ARAYIP BULAMAYAN", 960, 300, 70, 0.3, SARI)], kr=0.4),
    HV(["woman caring family home", "family kitchen home"], "evde bakım", "kanepe", cz=[T("BAKIM YÜKÜ", 960, 300, 80, 0.3, SARI)], kr=0.35),
    F("yagmur", "umudunu kaybedip", "zi", cz=[T("UMUT KAYBI", 960, 300, 90, 0.3, KIRMIZI)], kr=0.45),
    Z("neet_text", "Bir ipucu var", [B("Gençlerde işsizlik oranı,", "Gençlerde işsizlik"), B("Ne eğitimde ne istihdamda olan gençlerin oranı 2024", "evde duran genç")], ad="TÜİK · GENÇLİK 2025"),
    F("sokak", "Yani bir kısım", "zi"),
    F("yagmur", "Bu tembellik değil", "zo", cz=[T("TEMBELLİK DEĞİL", 960, 300, 90, 0.4, KIRMIZI), T("UMUT KAYBI", 960, 420, 90, 1.2, SARI)], kr=0.5),
    Z("neet_text", "İkinci ipucu daha", [B("%30,9 oldu.", "Genç kadınlarda"), B("%16,3,", "genç erkeklerde")]),
    Z("neet_graf", "Neredeyse iki kat", [B("30,9", "Neredeyse iki kat", "sari")]),
    F("kanepe", "Eğer sorun sadece", "sag", cz=[T("FARK BU KADAR", 960, 300, 80, 0.4, BEYAZ), T("BÜYÜK OLMAZDI", 960, 400, 80, 1.0, KIRMIZI)], kr=0.5),
    F("ilan", "Peki gençler ne", "zi", cz=[T("%72", 960, 320, 170, 0.8, SARI)], kr=0.5),
    HV(["family dinner table home", "parents and son home"], "Ve gençlerin en", "kanepe", cz=[T("AİLE DESTEĞİ", 960, 320, 90, 0.4, SARI)], kr=0.3),
    Z("memnun", "TÜİK'in bir verisi", [B("%75,5'i", "Çalışan gençlerin"), B("elde ettiği kazançtan", "ama kazancından")], ad="TÜİK · YAŞAM MEMNUNİYETİ"),
    F("yagmur", "Sorun işin kendisinden", "zi", cz=[T("SORUN: KAZANÇ", 960, 320, 100, 0.4, KIRMIZI)], kr=0.45),
    F("kanepe", "Yani hikâye şu", "zo", cz=[T("KAPILAR DAR", 560, 330, 92, 0.4, KIRMIZI), T("MAAŞLAR DÜŞÜK", 1360, 330, 92, 1.6, SARI)], kr=0.45),
],
# ---- Bolum 2
[
    F("diploma_oda", "Bizim kuşağın hikâyesi", "zi", cz=[T("OKU", 560, 320, 110, 0.6, BEYAZ), T("DİPLOMAYI AL", 960, 320, 110, 1.6, BEYAZ), T("İŞE GİR", 1400, 320, 110, 2.6, SARI)], kr=0.5),
    HV(["university campus students walking", "university building"], "Annelerimiz babalarımız", "ilan"),
    F("ilan", "Bugün o cümle", "zo", cz=[T("5'TE 1", 960, 330, 190, 1.2, SARI)], kr=0.5),
    HV(["job interview office", "office interview"], "kayıtlı bir işte", "ilan"),
    A("mezun işsizliği", "tepav1", "Eurostat verilerine göre", [B("33 ülke arasında", "Türkiye, 2024'te"), B("tek ülke oldu", "aştığı tek ülke")], ad="EUROSTAT · TEPAV"),
    Z("tepav2", "25-34 yaş arası", [B("(%49,2) yükseköğretim mezunu", "yani yüzde 49'u")], ad="TEPAV · TÜİK VERİSİ"),
    F("ilan", "Bunu bir düşün", "sol", cz=[T("4 YIL OKUDUN", 960, 300, 90, 0.3, BEYAZ)], kr=0.45),
    HV(["student studying library", "student laptop studying"], "Dört yıl okuyorsun", "diploma_oda"),
    F("kanepe", "aile borçlanıyor", "zi", cz=[Q("para", 1500, 330, 0.3, 1.4)], kr=0.4),
    HV(["door closed rejection office", "business people walking office"], "kapıdan çevriliyorsun", "ilan", cz=[T("DENEYİMİN YOK", 960, 320, 100, 0.4, KIRMIZI)], kr=0.4),
    F("diploma_oda", "Deneyim kazanmak için", "zo", cz=[T("DENEYİM AÇMAZI", 960, 330, 100, 0.5, SARI)], kr=0.5),
    F("sokak", "Peki gençler nereye", "zi", cz=[T("MEMUR %43", 520, 300, 92, 0.8, MAVI), T("KENDİ İŞİM %16", 1400, 300, 92, 1.8, SARI)], kr=0.5),
    HV(["government office desk", "office building government"], "devlet memuru olmak", "sokak", cz=[T("MEMUR %43", 960, 320, 120, 0.4, MAVI)], kr=0.35),
    HV(["small business owner shop", "startup office laptop"], "kendi işini kurmak", "kafe", cz=[T("KENDİ İŞİ %16", 960, 320, 110, 0.4, SARI)], kr=0.35),
    F("kanepe", "Finans dilinde buna", "sag", cz=[T("RİSK İŞTAHI", 960, 330, 104, 0.4, SARI)], kr=0.5),
    F("ilan", "Bu nesilde iştah", "zi", cz=[T("SABİT MAAŞ", 560, 330, 90, 0.5, MAVI), T("HER ŞEY", 1400, 330, 90, 1.6, SARI)], kr=0.5),
],
# ---- Bolum 3
[
    HV(["scrolling smartphone social media", "phone scrolling night"], "Gençler günü nerede", "sosyal"),
    A("sosyal medya raporu", "yesilay", "Yeşilay'ın raporuna göre", [B("sosyal medya bağımlılığı", "haftalık sosyal medya")], ad="YEŞİLAY · SOSYAL MEDYA RAPORU"),
    F("sosyal", "Dünya ortalaması 19", "sol", cz=[T("TÜRKİYE 25 SAAT", 560, 330, 84, 0.2, SARI), T("DÜNYA 19 SAAT", 1360, 330, 84, 1.3, BEYAZ)], kr=0.5),
    HV(["old television living room", "tv remote"], "Televizyon ise gençler", "uyuyan", cz=[T("1 SA 40 DK", 560, 330, 92, 0.6, BEYAZ), T("40 DK", 1380, 330, 150, 2.4, KIRMIZI)], kr=0.5),
    {"tel": {"sorgu": "para kazanma yolları", "sonuclar": ["Evden kolay para kazan", "3 ayda zengin ol", "Pasif gelir sırları"], "baslik": "KOLAY\nPARA?"}, "an": "Şimdi o ekrana"},
    HV(["luxury villa pool", "luxury lifestyle"], "Yurt dışında villa", "emlak", cz=[T("VİLLA", 960, 320, 120, 0.3, SARI)], kr=0.2),
    HV(["morning routine alarm", "sunrise morning routine"], "sabah beş rutini", "uyuyan", cz=[T("SABAH 5 RUTİNİ", 960, 320, 90, 0.3, SARI)], kr=0.3),
    HV(["money passive income laptop", "laptop coffee cafe working"], "pasif gelir videoları", "kafe", cz=[T("PASİF GELİR", 960, 320, 100, 0.3, SARI)], kr=0.3),
    F("sosyal", "üç ayda zengin", "zi", cz=[T("3 AYDA ZENGİN OL", 960, 320, 90, 0.3, SARI)], kr=0.4),
    F("kafe", "Burada finansta önemli", "zi", cz=[T("HAYATTA KALAN", 960, 300, 100, 0.4, SARI), T("YANILGISI", 960, 420, 100, 0.7, SARI)], kr=0.52),
    F("sosyal", "Sosyal medyada sadece", "sag", cz=[T("SADECE KAZANANLAR", 960, 320, 90, 0.4, SARI)], kr=0.5),
    F("yagmur", "Kaybedenler video çekmez", "zi", cz=[T("KAYBEDENLER VİDEO ÇEKMEZ", 960, 320, 76, 0.4, KIRMIZI)], kr=0.5),
    F("yagmur", "Haberlere göre", "sag", cz=[T("BAHİS", 380, 330, 76, 0.5, KIRMIZI), T("RİSKLİ KRİPTO", 960, 330, 76, 1.5, SARI), T("TEFECİ", 1540, 330, 76, 2.6, KIRMIZI)], kr=0.55),
    HV(["empty wallet", "debt bills stress"], "Bir borç", "yagmur", cz=[T("BORÇ → RİSK → BORÇ", 960, 320, 80, 0.4, KIRMIZI)], kr=0.45),
    F("yagmur", "Bu bir gençlik suçu", "zo"),
],
# ---- Bolum 4
[
    F("ilan", "Şöyle bir sahne", "zi"),
    A("iş ilanı maaş yazmıyor", "ilan", "Bir genç bunu okuyor", [], ad=None) if False else F("ilan", "Bir genç bunu", "sag", cz=[T("MAAŞ YAZMIYOR = RED FLAG", 960, 300, 70, 0.5, KIRMIZI)], kr=0.3),
    HV(["text message phone chat", "typing message smartphone"], "arkadaşına yazıyor", "sosyal"),
    F("kafe", "Red flag, uzak", "zi", cz=[T("RED FLAG", 960, 300, 100, 0.2, KIRMIZI)], kr=0.5),
    F("kafe", "Mid, ne iyi", "sag", cz=[T("MID", 960, 300, 110, 0.2, BEYAZ)], kr=0.5),
    F("kafe", "Cringe, başkası adına", "zi", cz=[T("CRINGE", 960, 300, 100, 0.2, SARI)], kr=0.5),
    F("kafe", "Slay, bir işi", "sol", cz=[T("SLAY", 960, 300, 110, 0.2, YESIL)], kr=0.5),
    F("sosyal", "Ghostlamak, mesajı okuyup", "zi", cz=[T("GHOST", 960, 300, 100, 0.2, BEYAZ)], kr=0.5),
    F("sosyal", "Gaslighting, birine", "sag", cz=[T("GASLIGHTING", 960, 300, 90, 0.2, KIRMIZI)], kr=0.5),
    F("kafe", "Bir de delulu", "zi", cz=[T("DELULU · LOCKED IN · AURA", 960, 300, 70, 0.2, SARI)], kr=0.5),
    F("kafe", "Bu sözlük sadece", "zo"),
    HV(["friends talking cafe", "friends laughing together"], "Bizim kuşak da", "kafe"),
    F("sokak", "Ama bu dilin", "zi", cz=[T("OLGUNLUK", 960, 320, 110, 0.4, SARI)], kr=0.5, ad="DELOITTE · 2026"),
    F("sokak", "sadece yüzde 6'sı", "sol", cz=[T("%6", 960, 320, 220, 0.3, SARI), T("YÖNETİCİ OLMAK İSTİYOR", 960, 520, 60, 0.8, BEYAZ)], kr=0.55),
    HV(["stress burnout office", "tired worker desk"], "Sebebi stres", "yagmur", cz=[T("STRES · TÜKENMİŞLİK", 960, 320, 76, 0.3, KIRMIZI)], kr=0.4),
    F("sokak", "Yüzde 69'u ise", "sag", cz=[T("%69", 960, 320, 220, 0.3, MAVI), T("KONUT MALİYETİ KARARI ETKİLİYOR", 960, 520, 54, 0.8, BEYAZ)], kr=0.55),
    F("kanepe", "Bu tavra büyükler", "sag", cz=[T("ÇALIŞMAK İSTEMİYOR", 560, 330, 62, 0.5, KIRMIZI), T("KENDİMİ YAKMAK İSTEMİYORUM", 1360, 330, 56, 2.4, SARI)], kr=0.55),
],
# ---- Bolum 5
[
    F("diploma_oda", "Bir genç düşünün", "zi"),
    F("kafe", "Arkadaşlarıyla buluşmak", "zi", cz=[Q("kasa", 1500, 330, 0.3, 1.2)], kr=0.45),
    HV(["watching tv series home sofa", "streaming series home"], "Kafe yerine evde", "kanepe", cz=[T("KAFE YERİNE DİZİ", 960, 320, 90, 0.3, SARI)], kr=0.35),
    Z("bloom", "Deloitte raporuna göre", [B("Yeni neslin yarısı parasızlık", "Deloitte raporuna göre"), B("Z kuşağının yüzde 55'i", "Z kuşağının yüzde 55'i")], ad="BLOOMBERG HT · DELOITTE"),
    F("diploma_oda", "evlilik, çocuk sahibi", "zi", cz=[T("EVLİLİK", 520, 320, 80, 0.3, SARI), T("ÇOCUK", 960, 320, 80, 1.0, SARI), T("İŞ KURMAK", 1400, 320, 80, 1.8, SARI)], kr=0.5),
    F("yagmur", "Evden ayrılmak", "zi", cz=[T("KİRA = HAYAL", 960, 320, 100, 0.3, KIRMIZI)], kr=0.45),
    F("kanepe", "Bunun ekonomiye iki", "zi"),
    HV(["tax calculator money", "calculator coins"], "ödenmeyen vergi", "kafe", cz=[T("ÖDENMEYEN VERGİ VE PRİM", 960, 320, 72, 0.3, SARI)], kr=0.4),
    F("kafe", "İkincisi bir tuzak", "sag", cz=[T("TÜKETİM", 560, 330, 100, 0.8, KIRMIZI), T("BİRİKİM", 1360, 330, 100, 2.6, YESIL)], kr=0.55),
    HV(["online shopping package delivery", "courier delivery package"], "abonelik, oyun, kargo", "sosyal", cz=[T("ABONELİK · OYUN · KARGO", 960, 320, 76, 0.3, SARI)], kr=0.3),
    F("diploma_oda", "Sorun çalışmak istememekten", "zo", cz=[T("MALİYET", 560, 330, 100, 0.6, KIRMIZI), T("GELİR", 1360, 330, 100, 1.6, YESIL)], kr=0.5),
],
# ---- Bolum 6
[
    F("kafe", "Şöyle bir hesap", "zi", odak=[0.85, 0.8], cz=[T("TELEFON?  ARABA?  EV?", 960, 330, 84, 1.2, SARI)], kr=0.45),
    F("sosyal", "Önce bir telefon", "zi", cz=[Q("telefon", 960, 320, 0.2, 1.5)], kr=0.45),
    HV(["car dealership showroom", "new car showroom"], "Sonra araba", "araba", cz=[Q("araba", 960, 320, 0.2, 1.5)], kr=0.4),
    HV(["apartment building construction", "modern apartment building"], "Sonra ev", "emlak", cz=[Q("ev", 960, 320, 0.2, 1.5)], kr=0.4),
    F("sosyal", "net asgari ücret 36", "zi", cz=[T("36.521 TL", 960, 320, 170, 0.3, SARI)], kr=0.55),
    Z("telefon_haber", "Haberlerdeki hesaba göre", [B("bir aydan kısa sürede", "ortalama bir telefon")], ad="HABER · 2027 ASGARİ ÜCRET"),
    Z("oto_haber", "Ama 1,5 milyon", [B("41 AY", "yaklaşık 41 ay"), B("41,07 aylık", "yani 3 yıl"), B("3 yıl 5 aya", "3 yıl 5 ay")]),
    Z("ev_haber", "Ortalama bir ev", [B("12 YILDAN FAZLA", "Ortalama bir ev"), B("milyon 412 bin 500 lira", "12 yıl 4 ay")]),
    Z("ay148", "Yani telefon bir", [B("148 ay boyunca", "Yani telefon bir"), B("12 yıl", "ev on iki yıl")]),
    F("araba", "Ve bu hesapta", "zi", cz=[T("KİRA YOK. YEMEK YOK.", 960, 330, 82, 0.4, BEYAZ), T("FATURA YOK.", 960, 440, 82, 1.2, BEYAZ)], kr=0.5),
    F("emlak", "Bu sadece asgari", "sol", cz=[T("12,6 YIL", 960, 330, 150, 0.6, SARI)], kr=0.55, ad="BM · KENTLER RAPORU"),
    F("emlak", "Türkiye bu listede", "sag", cz=[T("183 ÜLKEDE 136.", 960, 330, 100, 0.4, KIRMIZI)], kr=0.55),
    F("emlak", "Bir de şu var", "zi", cz=[T("%57,8", 560, 330, 130, 0.6, BEYAZ), T("%56,1", 1360, 330, 130, 3.0, KIRMIZI)], kr=0.55, ad="TÜİK · EV SAHİPLİĞİ"),
    F("diploma_oda", "O zaman genç ne", "zi"),
    HV(["airplane takeoff window", "airport departure"], "kimi yurt dışını", "sokak", cz=[T("YURT DIŞI?", 960, 320, 110, 0.3, SARI)], kr=0.35),
    F("araba", "Şimdi ikincisi bile", "zo", cz=[T("İKİNCİSİ BİLE HAYAL", 960, 320, 90, 0.4, KIRMIZI)], kr=0.5),
],
# ---- Bolum 7
[
    F("sokak", "Şimdi yarına bakalım", "zi", cz=[T("2027", 960, 320, 200, 0.6, SARI)], kr=0.5),
    F("kanepe", "Bunlar tahmin değil", "zi", cz=[Q("hedef", 960, 330, 0.3, 1.5)], kr=0.45),
    F("yagmur", "Birinci yol, kırmızı", "zi", cz=[T("KIRMIZI YOL", 960, 330, 110, 0.3, KIRMIZI)], kr=0.5),
    F("kanepe", "Aile desteği uzar", "sag", cz=[T("AİLE DESTEĞİ UZAR", 960, 330, 80, 0.3, KIRMIZI)], kr=0.5),
    HV(["working remotely laptop home", "laptop work from home"], "İkinci yol, sarı", "kafe", cz=[T("SARI YOL", 960, 330, 110, 0.3, SARI)], kr=0.4),
    F("kafe", "Ama diploma ile iş", "sag", cz=[T("UYUMSUZLUK SÜRER", 960, 330, 80, 0.3, SARI)], kr=0.5),
    HV(["internship training workshop", "vocational training"], "Üçüncü yol, yeşil", "sokak", cz=[T("YEŞİL YOL", 960, 330, 110, 0.3, YESIL)], kr=0.4),
    F("sokak", "Staj ve mesleki", "sol", cz=[T("STAJ · MESLEKİ EĞİTİM", 960, 330, 76, 0.3, YESIL)], kr=0.5),
    F("ilan", "Hangisi olacak", "zo"),
    F("kanepe", "O zaman baştaki", "zi"),
    F("ilan", "Elimizdeki veriler bunu", "sag", cz=[T("İŞ AZ · MAAŞ DÜŞÜK", 960, 330, 80, 0.3, SARI)], kr=0.5),
    F("diploma_oda", "Ama bir nesli", "zi", cz=[T("NESLİ SUÇLAMAK KOLAY", 960, 330, 76, 0.3, BEYAZ)], kr=0.5),
    F("ilan", "Peki sizce Z", "zi", cz=[T("SİZCE SUÇLU KİM?", 960, 330, 110, 0.5, SARI)], kr=0.55),
],
# ---- Kapanis
[
    F("sokak", "Bir sonraki hazırlayacağımız", "zi", kr=0.35),
    {"kanal": True, "an": "Kaçırmamak için"},
],
]
for _s, _p in zip(sahneler, YENI):
    _s["plan"] = _p

plan = {
    "id": "zkusagi", "kanal": "finans", "foto_on": "zk_", "foto_zoom": 0.07,
    "baslik": "Z Kuşağı Neden Çalışmıyor? 2,7 Milyon Genç Ne Okuyor Ne Çalışıyor | 2027",
    "aciklama": "Z kuşağı gerçekten çalışmak istemiyor mu? TÜİK verilerine göre 15-24 yaş arası her dört gençten biri ne okuyor ne çalışıyor. Bu videoda NEET oranı, üniversite mezunu işsizliği, sosyal medya ve kolay para hayali, ertelenen evlilik ve ev, asgari ücretle araba ve ev hesabı ve 2027 için üç yolu anlatıyorum.\n\nBölümler:\n0:00 Açılış",
    "etiketler": ["z kuşağı", "genç işsizliği", "neet", "ne okuyor ne çalışıyor", "üniversite mezunu işsizliği", "2027", "asgari ücretle ev almak", "gençler neden çalışmıyor", "z kuşağı çalışmak istemiyor mu", "tüik gençlik"],
    "muzik": "merak", "sahne_bosluk": 0.3, "cumle_bosluk": 0.16, "soru_bosluk": 0.08,
    "whoosh": 0.0, "klip_serbest": True, "flas": True, "flas_guc": 0.7,
    "etiket_goster": False, "ilerleme_cubugu": False, "ses_kilit": False,
    "outro_sn": 9, "abone": True, "abone_ifadesi": "xx yok xx", "min_plan": 1.0,
    "etiket_stil": "mavi", "kapak": "kapak_aday/uzun_zkusagi_kapak.jpg", "abone_ilk": True,
    "yorum": "Sizce Z kuşağı mı yanlış, yoksa sistem mi? Yorumlara yazın.",
    "muzik_dosya": "merak/603152.mp3",
    "sahneler": sahneler,
}
json.dump(plan, open("uzun_zkusagi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sahne", len(sahneler), "shot", sum(len(s["plan"]) for s in sahneler))
