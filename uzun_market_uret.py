"""Uzun video 'market': Marketler paramizi nasil caliyor. uzun_market.json uretir.
Metin kullanicinin metnidir (tek degisiklik: 1 kg kahve 350 -> 450 TL; zaman damgalari ve ayiraclar cikarildi).
Gorseller: mantar pano (kucuk gorseller igneli, sirayla gelir ve kuculur), Pixabay klipleri, kenarlarda cizimler."""
import json, sys
sys.path.insert(0, ".")
src = open("uzun_fon_uret.py", encoding="utf-8").read()
exec(src[:src.index("M = {}")])      # Y,O,T,N,A,SAHNE,... (V/KS/KR kullanilmaz)

LBL = [255, 196, 46]


def PN(an, fotolar, o=(), notlar=(), hv=None):
    """Mantar pano: fotolar = [(ad, an_ifadesi|None), ...] (1-2 ise yanlara cizim, 3 ise tam pano)."""
    d = {"an": an, "pano": [], "cizim": {"ogeler": list(o), "kamera": [1.0, 1.0]}}
    for i, (g, a) in enumerate(fotolar):
        it = {"g": g}
        if a:
            it["an"] = a
        d["pano"].append(it)
    if notlar:
        d["not"] = [dict(n) for n in notlar]
    return d


def CK(an, o):
    """Mantar zemin uzerinde sadece cizim."""
    return {"an": an, "cizim": {"ogeler": list(o), "kamera": [1.0, 1.0]}}


def VK(an, hv, o=(), karart=0.28):
    """Tam ekran klip + ustte cizim."""
    return {"an": an, "hv": hv, "yedek": "genel", "karart": karart, "cizim": {"ogeler": list(o), "kamera": [1.0, 1.0]}}


def NOT(m, x, y, aci=-2.0, t=None, bo=46):
    d = {"m": m, "x": x, "y": y, "aci": aci, "bo": bo}
    if t is not None:
        d["t"] = t
    return d


GIRIS = ('Bir markete girdiğinizi düşünün. Sadece ekmek, süt ve birkaç temel ihtiyaç alacaksınız. Hatta evden çıkmadan önce alacaklarınızın listesini bile yaptınız. '
         'Ama marketten çıktığınızda bir bakıyorsunuz ki sepetiniz hiç planlamadığınız ürünlerle dolmuş. Üstelik başlangıçta harcamayı düşündüğünüz paranın neredeyse iki katını ödemişsiniz. '
         'Peki nasıl oldu bu? Gerçekten o ürünlere ihtiyacınız mı vardı? Yoksa birileri, siz farkında bile olmadan, onları satın almanızı mı sağladı? '
         'Aslında marketler yalnızca ürün satmıyor. İnsan psikolojisini, davranışlarını ve beynimizin karar verme mekanizmalarını da çok iyi kullanıyor. '
         'Üstelik bunların birçoğunun psikolojide ve davranışsal ekonomide bilimsel isimleri var. '
         'Bugün marketlerde karşımıza çıkan, çoğu zaman fark etmediğimiz satış taktiklerine ve beynimizin nasıl kolayca ikna edilebildiğine bakacağız. '
         'Çünkü videonun sonunda markete girdiğinizde artık eskisi gibi alışveriş yapamayabilirsiniz.')

T1 = ('Diyelim ki bir markette 1.000 TL’lik bir ürün gördünüz. Hemen yanında ise aynı ürünün 699 TL’ye düştüğünü gösteren kocaman kırmızı bir indirim etiketi var. '
      'Ne düşünürsünüz? Muhtemelen 699 TL’nin oldukça iyi bir fiyat olduğunu. '
      'Ama ilginç olan şu: Belki de o ürünün gerçek piyasa değeri zaten 650-700 TL civarında. '
      'Peki neden 699 TL bize bu kadar avantajlı geliyor? '
      'Bunun psikolojideki adı Anchoring Effect, yani Çıpalama Etkisi. '
      'İnsan beyni bir fiyatla karşılaştığında onu referans noktası olarak kullanabiliyor. Daha sonra gördüğü fiyatları da bu ilk bilgiye göre değerlendiriyor. '
      'Yani önce 1.000 TL’yi görüp ardından 699 TL’yi gördüğümüzde, 699 TL’yi ucuz olarak algılamaya daha yatkın oluyoruz. '
      'Oysa belki de 699 TL hiç de ucuz değil. '
      'İşin ilginç tarafı, bu yöntem yalnızca marketlerde değil; otomobil satışlarında, emlak sektöründe ve alışveriş sitelerinde de karşımıza çıkıyor. '
      'Bazen bir ürünün ne kadar ucuz olduğunu anlamak için önce ne kadar pahalı gösterildiğine bakmamız gerekiyor.')

T2 = ('Şimdi başka bir örnek düşünelim. Bir markette 500 gramlık bir kahve 200 TL, 1 kilogramlık kahve ise 450 TL. '
      'İlk bakışta büyük paketi almak çok daha mantıklı geliyor. '
      'Ama marketlerin ve üreticilerin kullandığı ambalaj ve fiyatlandırma stratejileri her zaman bu kadar basit değil. '
      'Bazen büyük paket, küçük pakete göre gram başına daha pahalı olabiliyor. '
      'Bazen de ihtiyacımızdan çok daha fazla ürün satın alarak aslında gereksiz harcama yapıyoruz. '
      'Burada devreye Unit Pricing, yani birim fiyat karşılaştırması giriyor. '
      'Bir ürünün kilogram, litre veya adet başına ne kadara geldiğini hesaplamak, gerçek fiyat avantajını anlamanın en kolay yollarından biri. '
      'Çünkü önemli olan paketin büyüklüğü değil, aynı miktarda ürüne ne kadar para ödediğiniz. '
      'Bir de işin başka bir boyutu var: Büyük paket aldığınızda ürünü daha hızlı tüketmeye başlayabiliyorsunuz. '
      'Davranışsal araştırmalarda buna porsiyon ve ambalaj büyüklüğünün tüketim üzerindeki etkisi deniyor. '
      'Yani bazen daha ekonomik olduğunu düşündüğümüz alışveriş, daha fazla tüketmemize neden olabiliyor.')

T3 = ('Hiç dikkat ettiniz mi? Marketlerde bazı ürünlere ulaşmak için rafların arasında dolaşmanız gerekiyor. Bazıları ise tam göz hizanızda duruyor. '
      'Bunun arkasında Choice Architecture, yani Seçim Mimarisi denilen bir yaklaşım var. '
      'Bu kavram, insanların seçimlerini etkileyen ortamın ve seçeneklerin nasıl düzenlendiğini anlatıyor. '
      'Örneğin göz hizasındaki bir ürün, daha az dikkat çeken alt raflardaki bir ürüne göre daha kolay fark edilebilir. '
      'Bu nedenle markalar, ürünlerinin daha görünür noktalarda bulunmasını önemser. '
      'Üstelik çocukların göz hizasında renkli ambalajlı ürünler, çizgi film karakterleri ve dikkat çekici görseller bulunabiliyor. '
      'Çocuk bir ürünü görüyor, istiyor, ebeveyn de bazen sırf tartışma çıkmasın diye o ürünü sepete atıyor. '
      'Böylece bir ürünün satın alınması, yalnızca ihtiyaca değil, ürünün nasıl sunulduğuna da bağlı hale geliyor. '
      'Yani markette önünüze çıkan her ürün eşit şartlarda yarışmıyor.')

T4 = ('Market alışverişinizi bitirdiniz. Sepetiniz dolu. Artık kasaya gidip ödeme yapacaksınız. '
      'Tam o sırada gözünüzün önünde çikolatalar, sakızlar, küçük atıştırmalıklar ve içecekler beliriyor. '
      'Aslında bunların orada bulunması oldukça anlamlı. '
      'Çünkü alışverişin son aşamasında beklerken çevremizdeki ürünleri incelemeye daha fazla fırsat bulabiliyoruz. '
      'Üstelik bu ürünlerin çoğu, uzun uzun düşünmeden satın alınabilecek fiyatlarda. '
      'Bununla bağlantılı kavramlardan biri Impulse Buying, yani Dürtüsel Satın Alma. '
      'Dürtüsel satın alma, önceden planlanmamış ve çoğunlukla anlık bir istekle gerçekleştirilen alışveriştir. '
      'Başka bir deyişle markete girerken aklınızda olmayan bir çikolatayı, kasada beklerken bir anda satın almaya karar verebilirsiniz. '
      'Ve bu harcama tek başına küçük görünse de milyonlarca alışverişte tekrarlandığında oldukça büyük bir satış hacmine dönüşebilir.')

T5 = ('Şimdi size çok basit bir soru: 99,99 TL ile 100 TL arasında gerçekten anlamlı bir fark var mı? '
      'Matematiksel olarak neredeyse hiç yok. Ama psikolojik olarak var. '
      'Bunun adı Left-Digit Effect, yani Sol Basamak Etkisi. '
      'İnsanlar fiyatları değerlendirirken çoğu zaman ilk rakamlara daha fazla dikkat ediyor. '
      'Bu yüzden 99,99 TL, 100 TL’nin hemen altında olduğu için zihnimizde daha ucuz bir fiyat olarak konumlanabiliyor. '
      'Bir kuruşluk fark, satın alma kararımızı düşündüğümüzden daha fazla etkileyebiliyor. '
      'İşin ilginç tarafı, bu yöntem o kadar yaygın ki artık neredeyse her sektörde karşımıza çıkıyor. '
      'Giyim mağazaları, restoranlar, elektronik mağazaları, alışveriş siteleri… '
      'Hatta bazen 9.999 TL’lik bir ürünle 10.000 TL’lik bir ürün arasında yalnızca bir lira fark olmasına rağmen ilk fiyat daha avantajlıymış gibi hissediyoruz. '
      'Yani beynimiz her zaman hesap makinesi gibi çalışmıyor.')

T6 = ('Bir alışveriş sitesine girdiniz ve karşınıza şöyle bir mesaj çıktı: SON 2 ÜRÜN! Ya da: BU FIRSAT SADECE BUGÜNE ÖZEL! '
      'Ne hissedersiniz? Muhtemelen o ürünü biraz daha hızlı satın alma isteği duyarsınız. '
      'Çünkü insan psikolojisinde oldukça güçlü bir mekanizma var: Scarcity Effect, yani Kıtlık Etkisi. '
      'Bir şeyin sınırlı olduğunu düşündüğümüzde ona daha fazla değer verme eğiliminde olabiliyoruz. '
      'Bir ürünün tükenmek üzere olduğunu görmek, onu kaçırma ihtimalini aklımıza getiriyor. '
      'Burada bir başka kavram daha devreye giriyor: FOMO (Fear of Missing Out), yani Fırsatı Kaçırma Korkusu. '
      'İnsanlar yalnızca bir ürüne sahip olmak istemiyor. Bazen o ürünü alamadıkları için bir fırsatı kaçırdıklarını düşünüyorlar. '
      'Ancak burada önemli bir ayrıntı var: Her son ürün veya indirim geri sayımı gerçek değil. Gerçek stok bilgisiyle desteklenmeyen yapay aciliyet mesajları da kullanılabiliyor. '
      'Bu yüzden bir ürünü gerçekten istediğimiz için mi alıyoruz, yoksa kaçırmaktan korktuğumuz için mi, bunu ayırt etmek gerekiyor.')

T7 = ('Şimdi markete girdiniz ve makarna alacaksınız. Makarna reyonuna gittiniz. Ancak makarnanın hemen yakınında makarna sosları, peynirler ve diğer tamamlayıcı ürünler bulunuyor. '
      'Bir anda aklınıza şu geliyor: Makarna yapacaksam sos da almalıyım. '
      'Bu yaklaşımın pazarlamadaki adı Cross-Selling, yani Çapraz Satış. '
      'Amaç, müşterinin satın almak üzere olduğu ürünle ilişkili başka ürünleri de satın almasını sağlamak. '
      'Bir kahve makinesi alırken kahve kapsülü, telefon alırken kılıf, makarna alırken sos… Bunlar tesadüfen bir araya gelmek zorunda değil. '
      'Bir de Priming, yani Ön Etkileme kavramı var. '
      'Bu kavram, karşılaştığımız bir uyaranın sonraki düşüncelerimizi ve algılarımızı etkileyebilmesini ifade ediyor. '
      'Örneğin yemek tarifleri, ürün görselleri ve tamamlayıcı ürünlerin birlikte sunulması, zihnimizde o ürünleri beraber kullanma fikrini canlandırabiliyor. '
      'Böylece başlangıçta tek bir ürün almak için girdiğimiz marketten birkaç farklı ürünle çıkabiliyoruz.')

FINAL = ('Peki bütün bunlar ne anlama geliyor? '
         'Aslında marketler bize yalnızca ürün satmıyor. Ürünleri nasıl göreceğimizi, fiyatları nasıl değerlendireceğimizi ve hangi seçeneklere yöneleceğimizi etkileyen bir alışveriş ortamı oluşturuyor. '
         'Elbette her marketin her uygulaması bir tuzak değil. Bu yöntemlerin bir kısmı müşteriye kolaylık sağlamak için de kullanılıyor. '
         'Ancak tüketici olarak bilmemiz gereken önemli bir gerçek var: Bir ürünü satın almaya karar vermemiz, her zaman o ürüne gerçekten ihtiyacımız olduğu anlamına gelmiyor. '
         'Bazen bir indirim etiketi, bazen göz hizasındaki bir raf, bazen de son iki ürün uyarısı kararımızı etkileyebiliyor. '
         'Bir dahaki sefere markete girdiğinizde kendinize küçük bir soru sorun: Ben bu ürünü gerçekten istediğim için mi alıyorum, yoksa onu satın almamı kolaylaştıran bir şeyle mi karşılaştım? '
         'Çünkü bazen alışveriş sepetimizdeki en pahalı şey, satın aldığımız ürün değil, farkında olmadan verdiğimiz kararlardır.')

# Yan bolgeler: sol x 70-500, sag x 1420-1850 (pano ortada 1-2 gorselde); klip/cork-cizimde tum ekran serbest
# ------------------------------------------------------------------ GIRIS
SAHNE("Giriş", GIRIS, [
    PN("Bir markete girdiğinizi", [("arabaA", None)],
       [O("belge", 270, 360, b=1.25), Y("LİSTE", 270, 560, bo=52, r=LBL, bas=0.6),
        O("tik", 1650, 330, b=0.9, bas=1.2), Y("3 ÜRÜN", 1650, 520, bo=56, r=WH, bas=1.0)]),
    VK("Ama marketten çıktığınızda", ["supermarket", "shopping cart"],
       [O("sepet", 480, 420, b=1.3), Y("PLANSIZ ÜRÜNLER", 1330, 300, bo=66, r=WH, bas=0.8), O("unlem", 1330, 520, b=0.6, bas=1.6)]),
    CK("Üstelik başlangıçta harcamayı", [Y("BEKLENEN", 560, 190, bo=58, r=WH), O("para_yigini", 560, 430, b=1.1, bas=0.3),
        A(790, 430, 1010, 430, bas=1.2), Y("ÖDENEN", 1370, 120, bo=58, r=WH, bas=1.2), O("para_yigini", 1370, 450, b=1.6, bas=1.5),
        Y("NEREDEYSE 2 KAT", 960, 730, bo=70, r=RED, bas=2.2)]),
    PN("Peki nasıl oldu bu?", [("arabaB", None)],
       [O("soru", 280, 400, b=1.6, dg="bob"), Y("NASIL OLDU?", 280, 620, bo=48, r=WH, bas=0.6),
        O("sepet", 1650, 400, b=1.2, bas=1.0), Y("İHTİYAÇ MI?", 1650, 600, bo=50, r=GOLD, bas=1.2)]),
    CK("Yoksa birileri", [O("kisi", 560, 430, b=1.4, bas=0.2), O("beyin", 1350, 420, b=1.4, bas=1.2), A(760, 430, 1130, 430, bas=0.9),
        Y("SİZ FARKINDA DEĞİLKEN", 960, 730, bo=62, r=GOLD, bas=1.6)]),
    VK("Aslında marketler yalnızca", ["supermarket shelves", "grocery store"],
       [O("market", 470, 420, b=1.4), Y("SADECE ÜRÜN DEĞİL", 1330, 340, bo=60, r=WH, bas=0.6), Y("PSİKOLOJİ", 1330, 480, bo=100, r=GOLD, bas=1.5), O("beyin", 1330, 700, b=0.5, bas=2.2)]),
    CK("Üstelik bunların birçoğunun", [O("beyin", 520, 420, b=1.4), O("belge", 1000, 420, b=1.2, bas=0.8), O("mikrofon", 1420, 420, b=1.0, bas=1.4),
        Y("BİLİMSEL İSİMLERİ VAR", 960, 730, bo=60, r=WH, bas=1.0)]),
    VK("Bugün marketlerde karşımıza", ["shopping cart", "supermarket"],
       [O("buyutec", 480, 420, b=1.4), Y("GİZLİ SATIŞ", 1330, 340, bo=72, r=WH, bas=0.6), Y("TAKTİKLERİ", 1330, 470, bo=96, r=GOLD, bas=1.2)]),
    CK("Çünkü videonun sonunda", [O("sepet", 960, 400, b=1.6), O("unlem", 1380, 330, b=0.8, bas=1.4),
        Y("ESKİSİ GİBİ ALIŞVERİŞ YOK", 960, 730, bo=58, r=GOLD, bas=1.0)]),
])

# ------------------------------------------------------------------ 1 CIPALAMA
SAHNE("Çıpalama Etkisi", T1, [
    CK("Diyelim ki bir markette", [Y("1", 360, 330, bo=320, r=GOLD), T("ÇIPALAMA ETKİSİ", 1230, 330, GOLD, b=1.7),
        Y("İNDİRİM ETİKETLERİNİN GİZLİ GÜCÜ", 960, 730, bo=44, r=WH, bas=1.0)]),
    VK("Hemen yanında ise", ["price tag", "sale sign"],
       [O("etiket", 480, 400, b=1.5, metin="1.000 TL", renk=GRI),
        O("etiket", 1430, 400, b=1.5, bas=1.4, metin="699 TL"), A(700, 410, 1210, 410, bas=1.0)]),
    CK("Ne düşünürsünüz?", [O("kisi", 520, 430, b=1.4, duygu="dusunceli"), O("soru", 960, 330, b=1.1, bas=0.8),
        Y("699 TL İYİ FİYAT", 1400, 430, bo=60, r=GRN, bas=1.4)]),
    CK("Ama ilginç olan şu", [Y("GERÇEK DEĞER", 560, 280, bo=62, r=WH), Y("650–700 TL", 560, 430, bo=100, r=GOLD, bas=0.8),
        O("etiket", 1380, 400, b=1.4, bas=1.4, metin="699 TL")]),
    CK("Peki neden 699", [O("soru", 960, 400, b=2.0), Y("NEDEN AVANTAJLI GELİYOR?", 960, 730, bo=58, r=WH, bas=0.6)]),
    CK("Bunun psikolojideki adı", [O("beyin", 520, 410, b=1.5), T("ANCHORING EFFECT", 1300, 330, GOLD, b=1.3), Y("ÇIPALAMA ETKİSİ", 1300, 520, bo=70, r=WH, bas=1.0)]),
    CK("İnsan beyni bir", [O("beyin", 520, 410, b=1.4), A(720, 410, 1060, 410, bas=0.8), O("hedef", 1250, 410, b=1.2, bas=1.2),
        Y("İLK FİYAT = REFERANS", 960, 730, bo=58, r=GOLD, bas=1.6)]),
    CK("Yani önce 1.000", [Y("1.000 TL", 480, 330, bo=96, r=GRI), A(760, 330, 1030, 330, bas=0.8), Y("699 TL", 1380, 330, bo=104, r=RED, bas=1.2),
        Y("UCUZ GİBİ GELİR", 1380, 520, bo=56, r=GRN, bas=2.0)]),
    CK("Oysa belki de", [O("etiket", 960, 400, b=1.6, metin="699 TL"), O("soru", 1400, 330, b=0.9, bas=1.0), Y("UCUZ MU?", 960, 640, bo=76, r=RED, bas=0.6)]),
    VK("İşin ilginç tarafı", ["car dealership", "shopping online"],
       [O("dunya", 470, 420, b=1.2), Y("OTOMOBİL • EMLAK", 1340, 340, bo=56, r=WH, bas=0.8), Y("ALIŞVERİŞ SİTELERİ", 1340, 440, bo=56, r=GOLD, bas=1.4)]),
    CK("Bazen bir ürünün ne", [Y("UCUZ MU?", 560, 330, bo=90, r=WH), Y("ÖNCE NE KADAR", 1380, 280, bo=56, r=GRI, bas=0.8), Y("PAHALI GÖSTERİLDİĞİNE", 1380, 360, bo=48, r=GRI, bas=0.8),
        Y("BAK", 1380, 480, bo=110, r=GOLD, bas=1.6)]),
])

# ------------------------------------------------------------------ 2 BIRIM FIYAT
SAHNE("Birim Fiyat Tuzağı", T2, [
    CK("Şimdi başka bir örnek", [Y("2", 360, 330, bo=320, r=GOLD), T("BİRİM FİYAT TUZAĞI", 1250, 330, GOLD, b=1.6),
        Y("BÜYÜK PAKET HER ZAMAN UCUZ DEĞİL", 960, 730, bo=44, r=WH, bas=1.0)]),
    CK("Bir markette 500 gramlık", [O("etiket", 520, 380, b=1.3, metin="200 TL"), Y("500 GR KAHVE", 520, 580, bo=52, r=WH, bas=0.5),
        O("etiket", 1400, 380, b=1.6, bas=1.5, metin="450 TL"), Y("1 KG KAHVE", 1400, 600, bo=52, r=WH, bas=1.8)]),
    CK("İlk bakışta büyük", [O("tik", 960, 400, b=1.5), Y("BÜYÜK PAKET MANTIKLI GİBİ", 960, 730, bo=56, r=WH, bas=0.6)]),
    VK("Ama marketlerin ve", ["coffee beans", "supermarket shelf"],
       [O("etiket", 480, 400, b=1.3, metin="BOY"), Y("AMBALAJ + FİYAT", 1330, 340, bo=56, r=WH, bas=0.6), Y("STRATEJİSİ", 1330, 450, bo=80, r=GOLD, bas=1.2)]),
    CK("Bazen büyük paket", [Y("500 GR = 200 TL", 560, 280, bo=56, r=WH), Y("1 KG = 400 TL", 560, 380, bo=56, r=WH, bas=0.8),
        Y("1 KG = 450 TL", 1350, 330, bo=64, r=RED, bas=1.6), Y("GRAMI PAHALI!", 1350, 450, bo=60, r=RED, bas=2.2), O("unlem", 1350, 590, b=0.8, bas=2.4)]),
    CK("Bazen de ihtiyacımızdan", [O("sepet", 520, 420, b=1.5), O("para", 1040, 420, b=1.0, bas=0.9), O("carpi", 1500, 420, b=1.0, bas=1.6),
        Y("GEREKSİZ HARCAMA", 960, 730, bo=60, r=RED, bas=1.2)]),
    CK("Burada devreye Unit", [T("UNIT PRICING", 960, 280, GOLD, b=1.5), Y("BİRİM FİYAT KARŞILAŞTIRMASI", 960, 460, bo=58, r=WH, bas=0.8), O("buyutec", 960, 640, b=0.9, bas=1.4)]),
    CK("Bir ürünün kilogram", [Y("KİLOGRAM", 480, 380, bo=70, r=WH), Y("LİTRE", 960, 380, bo=70, r=WH, bas=0.7), Y("ADET", 1440, 380, bo=70, r=WH, bas=1.4),
        Y("BAŞINA NE KADAR?", 960, 640, bo=76, r=GOLD, bas=2.0)]),
    CK("Çünkü önemli olan", [Y("PAKET BÜYÜKLÜĞÜ", 560, 250, bo=60, r=GRI), O("carpi", 560, 480, b=0.7, bas=0.6), Y("ÖDEDİĞİN PARA", 1400, 250, bo=60, r=WH, bas=1.0),
        O("tik", 1400, 480, b=0.7, bas=1.4)]),
    PN("Bir de işin başka", [("arabaA", None)],
       [O("sepet", 270, 400, b=1.2), Y("BÜYÜK PAKET", 270, 590, bo=50, r=WH, bas=0.6),
        O("saat", 1650, 400, b=1.0, bas=1.2), Y("DAHA HIZLI TÜKETİM", 1650, 590, bo=42, r=GOLD, bas=1.6)]),
    CK("Davranışsal araştırmalarda buna", [O("belge", 520, 420, b=1.4), Y("PORSİYON VE AMBALAJ", 1300, 340, bo=52, r=WH, bas=0.6),
        Y("BÜYÜKLÜĞÜ ETKİSİ", 1300, 440, bo=52, r=GOLD, bas=1.2)]),
    CK("Yani bazen daha ekonomik", [Y("EKONOMİK SANDIK", 560, 330, bo=60, r=WH), A(800, 330, 1060, 330, bas=0.8), Y("DAHA ÇOK TÜKETİM", 1400, 330, bo=60, r=RED, bas=1.2),
        O("grafik_yukari", 1400, 560, b=0.8, bas=1.6)]),
])

# ------------------------------------------------------------------ 3 SECIM MIMARISI
SAHNE("Seçim Mimarisi", T3, [
    CK("Hiç dikkat ettiniz mi", [Y("3", 360, 330, bo=320, r=GOLD), T("SEÇİM MİMARİSİ", 1250, 330, GOLD, b=1.6),
        Y("ÜRÜNLER NEDEN TAM O NOKTADA?", 960, 730, bo=44, r=WH, bas=1.0)]),
    PN("Marketlerde bazı ürünlere", [("arabaB", "Bazıları ise tam göz"), ("arabaC", None)],
       [O("market", 270, 400, b=1.3), Y("RAFLAR", 270, 580, bo=48, r=WH, bas=0.6), O("hedef", 1650, 400, b=1.0, bas=1.5), Y("GÖZ HİZASI", 1650, 580, bo=44, r=GOLD, bas=1.7)]),
    VK("Bunun arkasında Choice", ["supermarket shelves", "grocery shelves"],
       [O("beyin", 470, 420, b=1.3), T("CHOICE ARCHITECTURE", 1330, 340, GOLD, b=1.2), Y("SEÇİM MİMARİSİ", 1330, 500, bo=64, r=WH, bas=0.8)]),
    CK("Bu kavram, insanların", [O("kisi", 480, 420, b=1.3), A(660, 420, 940, 420, bas=0.7), O("sutun", 1150, 420, b=1.2, bas=1.1),
        Y("ORTAM SEÇİMİ ŞEKİLLENDİRİR", 960, 730, bo=52, r=WH, bas=1.4)]),
    CK("Örneğin göz hizasındaki", [Y("ÜST RAF", 480, 220, bo=50, r=GRI), Y("GÖZ HİZASI", 480, 380, bo=64, r=GOLD, bas=0.8), O("tik", 900, 380, b=0.8, bas=1.2),
        Y("ALT RAF", 1360, 560, bo=50, r=GRI, bas=1.4), O("carpi", 1360, 440, b=0.7, bas=2.0)]),
    CK("Bu nedenle markalar", [O("etiket", 480, 400, b=1.3, metin="MARKA"), O("hedef", 1000, 400, b=1.3, bas=0.9), O("dukkan", 1480, 400, b=1.2, bas=1.5),
        Y("MARKALAR GÖRÜNÜR OLMAK İSTER", 960, 730, bo=50, r=WH, bas=1.0)]),
    VK("Üstelik çocukların göz", ["children shopping", "kids supermarket"],
       [O("kisi", 470, 450, b=0.9), Y("ÇOCUK GÖZ HİZASI", 1330, 340, bo=60, r=WH, bas=0.6), Y("RENKLİ AMBALAJ", 1330, 450, bo=60, r=GOLD, bas=1.2)]),
    CK("Çocuk bir ürünü", [O("kisi", 460, 450, b=0.9), O("kalp", 460, 220, b=0.6, bas=0.8), A(650, 430, 940, 430, bas=1.0), O("sepet", 1180, 430, b=1.2, bas=1.5),
        Y("“İSTİYORUM!”", 960, 730, bo=70, r=GOLD, bas=0.6)]),
    CK("Böylece bir ürünün", [Y("İHTİYAÇ", 560, 330, bo=80, r=WH), Y("+", 960, 330, bo=90, r=GOLD, bas=0.6), Y("SUNUM", 1360, 330, bo=80, r=GOLD, bas=1.0),
        O("sepet", 960, 560, b=1.0, bas=1.6)]),
    CK("Yani markette önünüze", [O("sepet", 520, 420, b=1.2), Y("EŞİT ŞARTLARDA", 1300, 340, bo=56, r=WH, bas=0.6), Y("YARIŞMIYOR", 1300, 450, bo=80, r=RED, bas=1.2)]),
])

# ------------------------------------------------------------------ 4 KASA
SAHNE("Kasa Önü", T4, [
    CK("Market alışverişinizi bitirdiniz", [Y("4", 360, 330, bo=320, r=GOLD), T("KASA ÖNÜ ÜRÜNLERİ", 1250, 330, GOLD, b=1.6),
        Y("KASALARIN YANINDAKİ KÜÇÜK ÜRÜNLER", 960, 730, bo=44, r=WH, bas=1.0)]),
    VK("Sepetiniz dolu.", ["supermarket checkout", "cashier"],
       [O("sepet", 470, 430, b=1.4), O("kasa", 1330, 420, b=1.3, bas=1.0), A(660, 430, 1130, 430, bas=0.7)]),
    VK("Tam o sırada", ["chocolate", "candy"],
       [Y("ÇİKOLATA", 470, 330, bo=64, r=WH, bas=0.4), Y("SAKIZ", 470, 440, bo=64, r=WH, bas=0.9), Y("İÇECEK", 470, 550, bo=64, r=WH, bas=1.4), O("unlem", 1400, 430, b=1.1, bas=1.8), O("coin", 1650, 430, b=0.8, bas=2.2)]),
    CK("Aslında bunların orada", [O("market", 520, 420, b=1.3), O("tik", 1300, 420, b=1.1, bas=0.9), Y("TESADÜF DEĞİL", 960, 730, bo=66, r=GOLD, bas=0.6)]),
    CK("Çünkü alışverişin son", [O("saat", 520, 420, b=1.4), Y("BEKLERKEN", 1300, 340, bo=70, r=WH, bas=0.5), Y("ÇEVREYE BAKARIZ", 1300, 450, bo=60, r=GOLD, bas=1.2)]),
    CK("Üstelik bu ürünlerin çoğu", [O("para", 520, 420, b=1.0), O("tik", 1000, 420, b=1.0, bas=0.8), Y("DÜŞÜNMEDEN ALINIR", 960, 730, bo=58, r=WH, bas=0.6), O("sepet", 1450, 420, b=1.0, bas=1.4)]),
    CK("Bununla bağlantılı kavramlardan", [O("beyin", 520, 420, b=1.4), T("IMPULSE BUYING", 1300, 340, GOLD, b=1.3), Y("DÜRTÜSEL SATIN ALMA", 1300, 520, bo=56, r=WH, bas=1.0)]),
    CK("Dürtüsel satın alma,", [Y("PLANSIZ", 480, 330, bo=76, r=WH), Y("ANLIK İSTEK", 1380, 330, bo=76, r=GOLD, bas=0.8), O("unlem", 960, 520, b=0.9, bas=1.4)]),
    CK("Başka bir deyişle", [O("market", 480, 420, b=1.2), Y("AKLINDA YOKTU", 480, 620, bo=44, r=GRI, bas=0.6), A(700, 420, 1000, 420, bas=0.9),
        O("kasa", 1250, 420, b=1.2, bas=1.3), Y("KASADA ALDI", 1250, 620, bo=44, r=GOLD, bas=1.6)]),
    CK("Ve bu harcama tek", [O("coin", 400, 420, b=0.8), O("coin", 560, 420, b=0.8, bas=0.3), O("para_yigini", 960, 420, b=1.3, bas=1.2), O("grafik_yukari", 1500, 420, b=1.2, bas=2.0),
        Y("MİLYONLARCA ALIŞVERİŞ", 960, 730, bo=54, r=WH, bas=1.4)]),
])

# ------------------------------------------------------------------ 5 SOL BASAMAK
SAHNE("Sol Basamak Etkisi", T5, [
    CK("Şimdi size çok", [Y("5", 360, 330, bo=320, r=GOLD), T("99,99 TL ETKİSİ", 1250, 330, GOLD, b=1.6),
        Y("99,99 TL NEDEN 100 TL'DEN UCUZ HİSSETTİRİYOR?", 960, 730, bo=40, r=WH, bas=1.0)]),
    CK("Matematiksel olarak neredeyse", [Y("99,99", 520, 380, bo=130, r=WH), Y("≈", 960, 380, bo=110, r=GOLD, bas=0.6), Y("100", 1400, 380, bo=130, r=WH, bas=0.9),
        Y("FARK NEREDEYSE YOK", 960, 640, bo=60, r=GRI, bas=1.2)]),
    CK("Ama psikolojik olarak", [O("beyin", 520, 420, b=1.5), Y("AMA", 960, 300, bo=90, r=GOLD), Y("PSİKOLOJİK FARK VAR", 1300, 520, bo=54, r=WH, bas=0.8)]),
    CK("Bunun adı Left-Digit", [T("LEFT-DIGIT EFFECT", 960, 300, GOLD, b=1.4), Y("SOL BASAMAK ETKİSİ", 960, 500, bo=80, r=WH, bas=0.8)]),
    CK("İnsanlar fiyatları değerlendirirken", [O("buyutec", 520, 420, b=1.4), Y("İLK RAKAM", 1300, 340, bo=90, r=GOLD, bas=0.6), Y("DAHA ÇOK DİKKAT ÇEKER", 1300, 480, bo=46, r=WH, bas=1.2)]),
    CK("Bu yüzden 99,99", [Y("99,99", 520, 320, bo=140, r=GRN), Y("1 ALTINDA", 520, 480, bo=52, r=WH, bas=0.8), Y("100", 1400, 320, bo=140, r=GRI, bas=0.6),
        Y("UCUZ HİSSEDİLİR", 960, 730, bo=60, r=GRN, bas=1.5)]),
    CK("Bir kuruşluk fark", [O("coin", 520, 420, b=0.9), Y("1 KURUŞ", 520, 600, bo=50, r=WH, bas=0.5), A(740, 420, 1000, 420, bas=0.8), O("etiket", 1300, 420, b=1.4, bas=1.2, metin="12 TL"),
        Y("KARARI ETKİLER", 1300, 640, bo=50, r=GOLD, bas=1.6)]),
    VK("İşin ilginç tarafı", ["clothing store", "shopping mall"],
       [Y("HER SEKTÖRDE", 470, 360, bo=60, r=WH, bas=0.4), O("dukkan", 470, 560, b=0.8, bas=1.0), O("dunya", 1400, 420, b=1.1, bas=1.6)]),
    CK("Giyim mağazaları, restoranlar,", [O("dukkan", 380, 420, b=1.0), Y("GİYİM", 380, 600, bo=42, r=WH, bas=0.4), O("market", 800, 420, b=1.0, bas=0.8), Y("RESTORAN", 800, 600, bo=42, r=WH, bas=1.0),
        O("telefon", 1220, 420, b=1.0, bas=1.4), Y("ELEKTRONİK", 1220, 600, bo=42, r=WH, bas=1.6), O("sepet", 1640, 420, b=1.0, bas=2.0), Y("ONLİNE", 1640, 600, bo=42, r=WH, bas=2.2)]),
    CK("Hatta bazen 9.999", [Y("9.999 TL", 520, 380, bo=100, r=GRN), Y("10.000 TL", 1400, 380, bo=100, r=GRI, bas=0.8), Y("SADECE 1 LİRA FARK", 960, 640, bo=60, r=WH, bas=1.5)]),
    CK("Yani beynimiz her", [O("beyin", 520, 420, b=1.5), O("carpi", 1000, 420, b=1.0, bas=0.8), Y("HESAP MAKİNESİ DEĞİL", 960, 730, bo=58, r=GOLD, bas=1.0)]),
])

# ------------------------------------------------------------------ 6 KITLIK
SAHNE("Kıtlık Etkisi ve FOMO", T6, [
    CK("Bir alışveriş sitesine", [Y("6", 360, 330, bo=320, r=GOLD), T("KITLIK ETKİSİ + FOMO", 1250, 330, GOLD, b=1.4),
        Y("SON ÜRÜNLER, SINIRLI STOK", 960, 730, bo=44, r=WH, bas=1.0)]),
    CK("SON 2 ÜRÜN", [T("SON 2 ÜRÜN!", 560, 360, RED, b=1.6), T("BUGÜNE ÖZEL!", 1370, 360, RED, b=1.6, bas=1.4), O("saat", 960, 640, b=0.7, bas=1.8)]),
    CK("Ne hissedersiniz? Muhtemelen", [O("kisi", 520, 430, b=1.4, duygu="dusunceli"), O("sepet", 1300, 420, b=1.3, bas=1.0), A(700, 430, 1080, 430, bas=0.8),
        Y("HIZLI ALMA İSTEĞİ", 960, 730, bo=56, r=GOLD, bas=1.2)]),
    CK("Çünkü insan psikolojisinde", [O("beyin", 520, 420, b=1.5), T("SCARCITY EFFECT", 1300, 340, GOLD, b=1.3), Y("KITLIK ETKİSİ", 1300, 520, bo=76, r=WH, bas=1.0)]),
    CK("Bir şeyin sınırlı", [O("kasa", 520, 420, b=1.3), Y("SINIRLI", 1300, 340, bo=84, r=WH, bas=0.5), Y("= DAHA DEĞERLİ", 1300, 470, bo=64, r=GOLD, bas=1.2)]),
    CK("Bir ürünün tükenmek", [O("bos_kasa", 520, 420, b=1.4), O("sepet", 1000, 420, b=1.0, bas=0.8), O("unlem", 1450, 420, b=1.0, bas=1.6),
        Y("KAÇIRMA İHTİMALİ", 960, 730, bo=58, r=RED, bas=1.2)]),
    CK("Burada bir başka", [T("FOMO", 560, 330, GOLD, b=2.0), Y("FEAR OF MISSING OUT", 1370, 280, bo=48, r=WH, bas=0.6), Y("FIRSATI KAÇIRMA KORKUSU", 1370, 400, bo=48, r=GOLD, bas=1.2)]),
    CK("İnsanlar yalnızca bir", [O("sepet", 520, 420, b=1.2), Y("SADECE ÜRÜN DEĞİL", 1300, 340, bo=54, r=WH, bas=0.4), Y("FIRSAT KAÇIRMA HİSSİ", 1300, 460, bo=54, r=GOLD, bas=1.4)]),
    CK("Ancak burada önemli", [O("uyari", 520, 420, b=1.4), Y("HER GERİ SAYIM", 1300, 340, bo=56, r=WH, bas=0.6), Y("GERÇEK DEĞİL", 1300, 460, bo=76, r=RED, bas=1.2)]),
    CK("Gerçek stok bilgisiyle", [O("bos_kasa", 520, 420, b=1.3), Y("YAPAY ACİLİYET", 1300, 380, bo=76, r=RED, bas=1.2)]),
    CK("Bu yüzden bir ürünü", [O("kisi", 520, 430, b=1.3, duygu="dusunceli"), Y("İSTEDİĞİM İÇİN Mİ?", 1300, 330, bo=52, r=GRN, bas=0.5), Y("KAÇIRMAKTAN Mİ", 1300, 450, bo=52, r=RED, bas=1.4),
        Y("KORKTUĞUM İÇİN?", 1300, 540, bo=52, r=RED, bas=1.4)]),
])

# ------------------------------------------------------------------ 7 CAPRAZ SATIS
SAHNE("Çapraz Satış ve Priming", T7, [
    CK("Şimdi markete girdiniz", [Y("7", 360, 330, bo=320, r=GOLD), T("ÇAPRAZ SATIŞ", 1250, 330, GOLD, b=1.6),
        Y("NEDEN SADECE BİR ÜRÜN ALMAYIZ?", 960, 730, bo=44, r=WH, bas=1.0)]),
    VK("Makarna reyonuna gittiniz.", ["pasta aisle", "supermarket shelves"],
       [Y("MAKARNA", 470, 400, bo=84, r=GOLD, bas=0.4), O("sepet", 1400, 400, b=1.1, bas=1.0), Y("SOS • PEYNİR", 1400, 600, bo=44, r=WH, bas=1.6)]),
    CK("Ancak makarnanın hemen", [Y("MAKARNA", 380, 330, bo=60, r=GOLD), Y("SOS", 960, 330, bo=60, r=WH, bas=0.9), Y("PEYNİR", 1540, 330, bo=60, r=WH, bas=1.5),
        O("sepet", 960, 560, b=1.0, bas=2.0)]),
    CK("Bir anda aklınıza", [O("kisi", 520, 430, b=1.4, duygu="dusunceli"), O("konusma", 1000, 330, b=1.2, bas=0.8), Y("“SOS DA ALMALIYIM”", 1380, 430, bo=52, r=GOLD, bas=1.2)]),
    CK("Bu yaklaşımın pazarlamadaki", [T("CROSS-SELLING", 960, 300, GOLD, b=1.4), Y("ÇAPRAZ SATIŞ", 960, 500, bo=84, r=WH, bas=0.8)]),
    CK("Amaç, müşterinin satın", [O("sepet", 520, 420, b=1.3), A(720, 420, 1000, 420, bas=0.8), O("sepet", 1250, 420, b=1.3, bas=1.2), Y("İLİŞKİLİ ÜRÜNLER", 1250, 620, bo=44, r=WH, bas=1.5)]),
    CK("Bir kahve makinesi", [Y("KAHVE MAKİNESİ", 380, 330, bo=40, r=WH), Y("+ KAPSÜL", 380, 420, bo=52, r=GOLD, bas=0.6),
        Y("TELEFON", 960, 330, bo=40, r=WH, bas=1.3), Y("+ KILIF", 960, 420, bo=52, r=GOLD, bas=1.8),
        Y("MAKARNA", 1540, 330, bo=40, r=WH, bas=2.4), Y("+ SOS", 1540, 420, bo=52, r=GOLD, bas=2.9)]),
    CK("Bir de Priming", [T("PRIMING", 960, 300, GOLD, b=1.5), Y("ÖN ETKİLEME", 960, 500, bo=84, r=WH, bas=0.8)]),
    CK("Bu kavram, karşılaştığımız", [O("ampul", 520, 420, b=1.4), A(720, 420, 1000, 420, bas=0.8), O("beyin", 1250, 420, b=1.4, bas=1.2), Y("İLK İZLENİM SONRAKİ DÜŞÜNCEYİ ETKİLER", 960, 730, bo=40, r=WH, bas=1.4)]),
    PN("Örneğin yemek tarifleri,", [("arabaA", None), ("arabaB", "tamamlayıcı ürünlerin birlikte")],
       [O("belge", 270, 380, b=1.2), Y("TARİF", 270, 560, bo=48, r=WH, bas=0.6), O("sepet", 1650, 380, b=1.0, bas=1.4), Y("BİRLİKTE KULLAN", 1650, 560, bo=40, r=GOLD, bas=1.6)]),
    CK("Böylece başlangıçta tek", [O("sepet", 520, 420, b=1.0), Y("1 ÜRÜN", 520, 600, bo=48, r=WH, bas=0.5), A(720, 420, 1000, 420, bas=0.9), O("sepet", 1300, 420, b=1.9, bas=1.2),
        Y("BİRKAÇ ÜRÜN", 1300, 680, bo=54, r=GOLD, bas=1.6)]),
])

# ------------------------------------------------------------------ FINAL
SAHNE("Final", FINAL, [
    PN("Peki bütün bunlar ne", [("arabaA", None), ("arabaB", "Aslında marketler bize")],
       [O("soru", 270, 380, b=1.2), Y("NE ANLAMA GELİYOR?", 270, 580, bo=38, r=WH, bas=0.6), O("beyin", 1650, 380, b=1.0, bas=1.6), Y("ORTAM KARARI ETKİLER", 1650, 580, bo=36, r=GOLD, bas=1.8)]),
    CK("Elbette her marketin", [O("market", 520, 420, b=1.4), O("tik", 1300, 420, b=1.0, bas=0.8), Y("HER UYGULAMA TUZAK DEĞİL", 960, 730, bo=52, r=GRN, bas=0.5)]),
    CK("Ancak tüketici olarak", [O("kisi", 520, 430, b=1.3), O("beyin", 1300, 420, b=1.4, bas=1.0), A(700, 430, 1080, 430, bas=0.7), Y("BİLMEK = FARK ETMEK", 960, 730, bo=56, r=GOLD, bas=1.4)]),
    CK("Bazen bir indirim", [O("etiket", 380, 420, b=1.1, metin="%30"), Y("İNDİRİM ETİKETİ", 380, 600, bo=36, r=WH, bas=0.4), O("market", 960, 420, b=1.1, bas=1.0), Y("GÖZ HİZASI", 960, 600, bo=36, r=WH, bas=1.2),
        O("unlem", 1540, 420, b=1.1, bas=2.0), Y("SON 2 ÜRÜN", 1540, 600, bo=36, r=WH, bas=2.2)]),
    CK("Bir dahaki sefere markete", [O("sepet", 480, 420, b=1.3), O("soru", 1000, 400, b=1.5, bas=0.8), Y("KÜÇÜK BİR SORU", 960, 730, bo=60, r=GOLD, bas=0.5)]),
    CK("Ben bu ürünü gerçekten", [Y("İSTEDİĞİM İÇİN Mİ?", 560, 330, bo=60, r=GRN), Y("KOLAYLAŞTIRAN BİR ŞEY Mİ?", 1360, 330, bo=50, r=RED, bas=1.8), O("soru", 960, 560, b=1.0, bas=0.6)]),
    CK("Çünkü bazen alışveriş", [O("sepet", 520, 420, b=1.4), Y("EN PAHALI ŞEY", 1300, 340, bo=60, r=WH, bas=0.8), Y("FARKINDA OLMADAN", 1300, 440, bo=56, r=GOLD, bas=1.4), Y("VERDİĞİN KARARLAR", 1300, 530, bo=56, r=GOLD, bas=1.8)]),
])

plan = {
    "id": "market", "kanal": "finans", "foto_on": "market_", "pano_arka": True,
    "baslik": "Market Sepetindeki Psikolojik Hırsızlık: Bunu Bilmeden Alışveriş Yapma",
    "aciklama": ("Bir markete sadece ekmek ve süt için giriyorsunuz, sepetle çıkıyorsunuz. Bu videoda marketlerde karşımıza çıkan 7 psikolojik satış taktiğini anlatıyorum: "
                 "çıpalama etkisi, birim fiyat tuzağı, seçim mimarisi, kasa önü ürünleri, sol basamak etkisi (99,99 TL), kıtlık etkisi ve FOMO, çapraz satış ve priming.\n\n"
                 "👇 Bu taktiklerden hangisine en çok yakalanıyorsun? Yorumlara yaz, konuşalım. Videoyu beğendiysen abone olmayı unutma.\n\n"
                 "⚠️ Her marketin her uygulaması bir tuzak değildir; bu yöntemlerin bir kısmı müşteriye kolaylık da sağlar. Videodaki fiyatlar örnektir. Genel bilgidir; yatırım tavsiyesi değildir. "
                 "Kapak ve bazı görseller yapay zekâ ile üretilmiş ya da temsilîdir."),
    "etiketler": ["market psikolojisi", "marketler paramızı nasıl çalıyor", "çıpalama etkisi", "birim fiyat", "99,99 tl", "dürtüsel alışveriş", "kıtlık etkisi", "fomo",
                  "çapraz satış", "priming", "davranışsal ekonomi", "alışveriş psikolojisi", "tasarruf", "kişisel finans", "indirim tuzağı", "mgo finans"],
    "muzik": "merak", "sahne_bosluk": 0.3, "cumle_bosluk": 0.16, "soru_bosluk": 0.08, "whoosh": 0.0,
    "etiket_goster": False, "ilerleme_cubugu": False, "ses_kilit": False, "outro_sn": 8, "abone": False,
    "sahneler": sahneler,
    "yorum": "Bu 7 taktikten hangisine en çok yakalanıyorsun? Ya da markette fark ettiğin başka bir numara var mı? Yorumlara yaz.",
    "kapak": "kapak_aday/uzun_market_kapak.jpg",
}

_SADE = [("supermarket", ["supermarket"]), ("shopping cart", ["shopping cart"]), ("price", ["price"]), ("sale", ["sale"]), ("coffee", ["coffee"]),
         ("shelves", ["supermarket"]), ("shelf", ["supermarket"]), ("checkout", ["supermarket"]), ("cashier", ["cashier"]), ("chocolate", ["chocolate"]),
         ("candy", ["candy"]), ("children", ["children"]), ("kids", ["children"]), ("pasta", ["pasta"]), ("clothing", ["clothing"]), ("mall", ["shopping mall"]),
         ("car", ["car"]), ("online", ["online shopping"]), ("grocery", ["supermarket"])]
def _sade(sorgular):
    out = []
    for q in sorgular:
        ql = q.lower()
        for k, v in _SADE:
            if k in ql:
                for x in v:
                    if x not in out: out.append(x)
    for q in sorgular:
        if q not in out: out.append(q)
    return out[:4]
for _s in plan["sahneler"]:
    for _sh in _s["plan"]:
        if _sh.get("hv"):
            _sh["hv"] = _sade(_sh["hv"])
import uzun_duzelt
for _u in uzun_duzelt.duzelt_plan(plan):
    print("UYARI", _u)
json.dump(plan, open("uzun_market.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sahne", len(sahneler), "shots", sum(len(s["plan"]) for s in sahneler), "kelime", sum(len(" ".join(s["satirlar"]).split()) for s in sahneler))
