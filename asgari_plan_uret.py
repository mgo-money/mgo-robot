# uzun_asgari.json planini uretir (asgari ucret 2027 uzun videosu).  python asgari_plan_uret.py
import json, re

GOLD = [255, 196, 46]; KREM = [244, 241, 232]; KIRMIZI = [235, 64, 52]; MAVI = [96, 140, 230]; YESIL = [70, 200, 120]


def o(n, x, y, **k):
    d = {"n": n, "x": x, "y": y}
    d.update(k)
    return d


def yz(metin, x, y, boyut, renk=KREM, bas=0.5, giris="fade"):
    return {"n": "yazi", "metin": metin, "x": x, "y": y, "boyut": boyut, "bas": bas, "giris": giris, "renk": renk}


def cz(*ogeler):
    return {"ogeler": list(ogeler)}


def YAT(g, an=None, cizim=None, karart=None, etiket=None, h="zi", ofs=0.0):
    sh = {"yat": g, "h": h}
    if an: sh["an"] = an
    if ofs: sh["ofs"] = ofs
    if cizim: sh["cizim"] = cizim; sh["karart"] = karart if karart is not None else 0.42
    if etiket: sh["ad_etiket"] = etiket
    return sh


def ZOOM(g, hedefler, an=None, cizim=None, etiket=None, ofs=0.0):
    sh = {"zoom": {"g": g, "hedefler": hedefler}}
    if an: sh["an"] = an
    if ofs: sh["ofs"] = ofs
    if cizim: sh["cizim"] = cizim
    if etiket: sh["ad_etiket"] = etiket
    return sh


def HD(an, kutu, z=None, vurgu="sari", ofs=0.0):
    d = {"an": an, "kutu": kutu, "vurgu": vurgu}
    if z: d["z"] = z
    if ofs: d["ofs"] = ofs
    return d


S = []

# 1 ACILIS ------------------------------------------------------------------------------------------------
S.append({"etiket": "01 · AÇILIŞ", "bolum": "Açılış", "satirlar": [
    "Asgari ücret açıklandı: net 36 bin 521 lira!",
    "Peki bu parayla 2027'de geçinebilecek miyiz?",
    "Dolar karşılığı yaklaşık 710 dolar. Geçen yıl asgari ücret yaklaşık 655 dolardı. Yani liradan bakınca yüzde 30 görünen zam, dolarda sadece yüzde 8.",
    "Türk-İş'e göre dört kişilik bir ailenin sadece yemek masrafı, yani açlık sınırı, 39 bin 508 lira. Yeni asgari ücret bunun bile altında.",
    "Peki bu zam gerçekten bir çözüm mü, yoksa asıl tehlike şimdi mi başlıyor? Market, kira ve faturaya nasıl yansıyacak? Hepsini anlatıyorum."],
    "plan": [
    ZOOM("hesap", [HD("net 36 bin 521 lira", [0.05, 0.30, 0.98, 0.66], vurgu="yok")]),
    ZOOM("tablo10", [HD("yaklaşık 710 dolar", [0.08, 0.958, 0.96, 1.0]), HD("yaklaşık 655 dolardı", [0.08, 0.905, 0.96, 0.953])], an="Dolar karşılığı yaklaşık 710 dolar"),
    ZOOM("turkis", [HD("39 bin 508 lira", [0.04, 0.02, 0.92, 0.235])], an="Türk-İş'e göre"),
    YAT("tl1", an="Peki bu zam gerçekten", karart=0.5, cizim=cz(
        o("soru", 560, 400, b=1.5, bas=0.3, giris="pop", dongu="bob"),
        yz("ÇÖZÜM MÜ?", 560, 650, 90, GOLD, 0.6),
        o("uyari", 1360, 400, b=1.5, bas=1.2, giris="pop", dongu="bob"),
        yz("TEHLİKE Mİ?", 1360, 650, 90, KIRMIZI, 1.4)))]})

# 2 ONCE NE ACIKLANDI -------------------------------------------------------------------------------------
S.append({"etiket": "02 · NE AÇIKLANDI", "bolum": "Önce ne açıklandı?", "satirlar": [
    "Önce açıklananları kısaca hatırlayalım.",
    "Çalışma Bakanı Işıkhan, yeni yılın asgari ücretini duyurdu. Net asgari ücret 36 bin 521 lira oldu. Brüt ücret yaklaşık 42 bin 966 lira. Artış oranı yüzde 30,08.",
    "Bu rakam 1 Ocak 2027'de yürürlüğe giriyor. Şu an net 28 bin 75 lira alan bir çalışanın eline geçen para, aylık yaklaşık 8 bin 450 lira artıyor.",
    "İşverenler için de bir düzenleme var. Asgari ücret desteği 1.270 liradan 2.270 liraya çıkarıldı. Bu tutar çalışana ödenmiyor, işverenin sigorta prim borcundan düşülüyor."],
    "plan": [
    {"klip_dosya": "ozel/asgari_isikhan.mp4", "ad_etiket": "ÇALIŞMA BAKANI VEDAT IŞIKHAN"},
    ZOOM("hesap", [HD("Net asgari ücret 36 bin 521 lira oldu", [0.05, 0.30, 0.98, 0.66], vurgu="cizgi"),
                   HD("Brüt ücret", [0.06, 0.76, 0.42, 0.95]), HD("Artış oranı yüzde 30,08", [0.42, 0.76, 0.75, 0.95])], an="Net asgari ücret 36 bin 521 lira oldu"),
    YAT("tl2", an="Bu rakam 1 Ocak 2027'de", karart=0.5, cizim=cz(
        o("takvim", 520, 400, b=1.3, bas=0.2, giris="pop", dongu="bob"),
        yz("1 OCAK 2027", 520, 640, 64, GOLD, 0.5),
        o("para_yigini", 1400, 420, b=1.2, bas=0.9, giris="pop", dongu="bob"),
        {"n": "sayi", "bas_deger": 0, "bit": 8450, "son_ek": " TL", "x": 1400, "y": 650, "boyut": 84, "sayma": 1.4, "bas": 1.1, "giris": "fade", "ondalik": 0, "renk": GOLD},
        yz("AYLIK ARTIŞ", 1400, 730, 44, KREM, 1.3))),
    ZOOM("destek", [HD("Asgari ücret desteği 1.270 liradan", [0.05, 0.40, 0.97, 0.64]), HD("Bu tutar çalışana ödenmiyor", [0.05, 0.12, 0.97, 0.34])], an="İşverenler için de")]})

# 3 ZAM = ENFLASYON ---------------------------------------------------------------------------------------
S.append({"etiket": "03 · ZAM MI, ENFLASYON MU", "bolum": "Zam mı, enflasyon mu?", "satirlar": [
    "Peki bu yüzde 30'luk artış gerçekten bir artış mı? Bunu anlamak için enflasyona bakmak lazım.",
    "TÜİK'in açıkladığı Kasım verisine göre yıllık enflasyon yüzde 30,08. Evet, aynı rakam. Asgari ücrete yapılan zam ile bir yıllık fiyat artışı birbirine eşit çıktı.",
    "Yani cebinize giren para büyüdü ama fiyatlar da aynı oranda büyüdü. Alım gücü yerinde sayıyor. Üstelik yeni yılın ilk gününden sonra fiyatlar artmaya devam edecek.",
    "Peki dolar bugün kaç lira? Hemen bakalım. Dolar 51 lira 49 kuruş. Asgari ücretin dolar karşılığı yaklaşık 709 dolar. Geçen yıl 655 dolardı. Aradaki fark yaklaşık yüzde 8."],
    "plan": [
    ZOOM("tufe", [HD("yıllık enflasyon yüzde 30,08", [0.09, 0.17, 0.74, 0.225])], an="TÜİK'in açıkladığı", etiket="TÜİK · KASIM 2026"),
    YAT("tl1", an="Yani cebinize giren para", karart=0.55, cizim=cz(
        o("terazi", 960, 430, b=1.5, bas=0.2, giris="pop", dongu="bob"),
        o("etiket", 400, 300, metin="ZAM %30,08", b=1.1, bas=0.5, giris="pop", renk=GOLD),
        o("etiket", 1520, 300, metin="ENFLASYON %30,08", b=1.1, bas=0.9, giris="pop", renk=MAVI),
        yz("ALIM GÜCÜ YERİNDE SAYIYOR", 960, 700, 66, KREM, 1.5))),
    {"arama": {"sorgu": "dolar kaç tl", "sonuc": "dolar", "hedefler": [HD("51 lira 49 kuruş", [0.03, 0.12, 0.80, 0.27])]}, "an": "Peki dolar bugün kaç lira"},
    ZOOM("tablo10", [HD("yaklaşık 709 dolar", [0.08, 0.958, 0.96, 1.0]), HD("655 dolardı", [0.08, 0.905, 0.96, 0.953])], an="Asgari ücretin dolar karşılığı")]})

# 4 ACLIK SINIRI ------------------------------------------------------------------------------------------
S.append({"etiket": "04 · AÇLIK SINIRI", "bolum": "Açlık sınırı ve yaşam maliyeti", "satirlar": [
    "Şimdi asıl can alıcı kısma gelelim: açlık sınırı.",
    "Türk-İş'in Kasım ayı araştırmasına göre dört kişilik bir ailenin sadece mutfak masrafı, yani açlık sınırı, 39 bin 508 lira. Yeni asgari ücret bunun yaklaşık 3 bin lira altında.",
    "Gıdayla birlikte kira, ulaşım ve fatura gibi bütün temel harcamaları sayarsanız, yoksulluk sınırı 128 bin 690 lira.",
    "Bekâr bir çalışanın tek başına aylık yaşama maliyeti bile 50 bin 999 lira. Net asgari ücretle arasında yaklaşık 14 bin 500 liralık fark var.",
    "Bunu dolara çevirirsek, aradaki fark aylık yaklaşık 280 dolar. Yani asgari ücretle çalışan bir bekâr, ay sonunu getirmek için her ay bu boşluğu bir yerden kapatmak zorunda.",
    "Mutfak enflasyonu da rahat bırakmıyor. Kasım ayında aylık yüzde 3,90, son on iki ayda ise yüzde 32,45 oldu."],
    "plan": [
    YAT("tl2", karart=0.55, cizim=cz(
        o("uyari", 960, 330, b=1.7, bas=0.2, giris="pop", dongu="bob"),
        yz("AÇLIK SINIRI", 960, 650, 120, GOLD, 0.6, "pop"))),
    ZOOM("turkis", [HD("dört kişilik bir ailenin", [0.04, 0.02, 0.92, 0.235], ofs=0.0), HD("yoksulluk sınırı 128 bin 690", [0.04, 0.30, 0.92, 0.56]),
                    HD("Bekâr bir çalışanın tek başına", [0.04, 0.61, 0.92, 0.77])], an="Türk-İş'in Kasım ayı", etiket="TÜRK-İŞ"),
    YAT("tl3", an="Bunu dolara çevirirsek", karart=0.55, cizim=cz(
        o("terazi", 560, 430, b=1.4, bas=0.2, giris="pop", dongu="bob"),
        {"n": "sayi", "bas_deger": 0, "bit": 280, "son_ek": " $", "x": 1400, "y": 430, "boyut": 190, "sayma": 1.5, "bas": 0.5, "giris": "fade", "ondalik": 0, "renk": GOLD},
        yz("AYLIK AÇIK", 1400, 600, 60, KREM, 1.0))),
    ZOOM("turkis", [HD("Mutfak enflasyonu da", [0.04, 0.80, 0.97, 0.99])], an="Mutfak enflasyonu da rahat")]})

# 5 MARKET -------------------------------------------------------------------------------------------------
S.append({"etiket": "05 · MARKET", "bolum": "Market", "satirlar": [
    "Bu rakamlar en çok markette hissediliyor.",
    "TÜİK'e göre son bir yılda gıda fiyatları yüzde 31,5 arttı. Genel enflasyon yüzde 30,08. Yani sofraya giren her şey, ortalamanın da üzerinde zamlandı.",
    "Üstelik raflarda yeni bir dönem başlıyor. Haberlere göre elektronik fiyat etiketleri yaygınlaşıyor ve fiyatlar anında, tek bir tuşla değişebiliyor.",
    "Sonuç şu: Maaş yılda bir kez güncelleniyor, raf fiyatı ise her gün."],
    "plan": [
    ZOOM("pahalandi", [HD("gıda fiyatları yüzde 31,5", [0.06, 0.64, 0.95, 0.78]), HD("Genel enflasyon yüzde 30,08", [0.06, 0.82, 0.95, 0.96])], an="TÜİK'e göre son bir yılda"),
    YAT("market", an="Üstelik raflarda yeni bir dönem", karart=0.3, cizim=cz(
        o("saat", 300, 440, b=1.2, bas=0.4, giris="pop", dongu="bob"),
        o("sepet", 1620, 440, b=1.2, bas=1.0, giris="pop", dongu="bob"),
        yz("ANINDA", 300, 660, 50, GOLD, 0.8), yz("ZAM", 1620, 660, 60, KIRMIZI, 1.4))),
    YAT("tl3", an="Maaş yılda bir kez", karart=0.55, cizim=cz(
        o("takvim", 520, 400, b=1.3, bas=0.2, giris="pop", dongu="bob"), yz("MAAŞ: YILDA BİR", 520, 650, 56, GOLD, 0.6),
        o("market", 1400, 400, b=1.3, bas=0.9, giris="pop", dongu="bob"), yz("RAF FİYATI: HER GÜN", 1400, 650, 56, KIRMIZI, 1.1)))]})

# 6 KIRA ---------------------------------------------------------------------------------------------------
S.append({"etiket": "06 · KİRA", "bolum": "Kira", "satirlar": [
    "Gelelim kiraya.",
    "Aralık ayı için kira artış tavanı yüzde 31,13 olarak uygulanıyor. Yani 30 bin lira kira ödeyen biri, yeni dönemde yaklaşık 39 bin 300 lira ödemeye başlıyor.",
    "Konut, su, elektrik ve gazı kapsayan grupta yıllık artış yüzde 39,82. Yani enflasyon sepetinde en hızlı artan kalemlerden biri.",
    "İstanbul'a bakınca tablo daha da ağır. Paylaşılan verilere göre İstanbul'da 100 metrekarelik bir dairenin ortalama kirası yaklaşık 40 bin 453 lira. Bu, yeni net asgari ücretin üstünde bir rakam.",
    "Türkiye genelinde bu ortalama 24 bin 179 lira. Yani asgari ücretle çalışan biri, ortalama bir evin kirası için maaşının üçte ikisine yakınını ayırmak zorunda."],
    "plan": [
    YAT("kiralik", an="Gelelim kiraya"),
    YAT("kira31", an="Aralık ayı için kira artış tavanı"),
    ZOOM("pahalandi", [HD("yüzde 39,82", [0.06, 0.28, 0.95, 0.44])], an="Konut, su, elektrik"),
    YAT("haberturk", an="İstanbul'a bakınca tablo", etiket="HABERTÜRK · KİRA VERİLERİ"),
    ZOOM("kira40453", [HD("40 bin 453 lira", [0.02, 0.12, 0.98, 0.58])], an="Paylaşılan verilere göre"),
    ZOOM("kira100", [HD("24 bin 179 lira", [0.0, 0.06, 1.0, 0.118])], an="Türkiye genelinde bu ortalama"),
    YAT("salon", an="Yani asgari ücretle çalışan biri", karart=0.55, cizim=cz(
        yz("KİRA ≈ MAAŞIN 2/3'Ü", 960, 330, 84, GOLD, 0.5, "pop"),
        o("ev", 960, 560, b=1.0, bas=1.0, giris="pop", dongu="bob")))]})

# 7 OCAK ZAMLARI -------------------------------------------------------------------------------------------
S.append({"etiket": "07 · OCAK ZAMLARI", "bolum": "Ocak ayı zamları", "satirlar": [
    "Ocak ayı sadece asgari ücret zammıyla gelmiyor.",
    "Köprü, otoyol ve hızlı tren ücretlerinde 2027 için yaklaşık yüzde 21'lik zam bekleniyor. Haberlere göre Ankara İstanbul hızlı tren bileti 990 liradan yaklaşık 1.200 liraya çıkabilir.",
    "Vergi, harç ve cezalarda uygulanacak yeniden değerleme oranı yüzde 27,83 olarak belli oldu. Yani pek çok resmi ücret ve ceza yüzde 27,83 artacak.",
    "Elektrikte ise destekten yararlanma sınırı, yıllık 4 bin kilovatsaatten 3 bin kilovatsaate düşüyor. Daha fazla tüketen hane, fatura tarafında daha az destek görecek.",
    "Bunların hepsi yeni yılın ilk faturalarında ve ilk harcamalarında karşımıza çıkacak."],
    "plan": [
    YAT("kopru", an="Köprü, otoyol ve hızlı tren", karart=0.0, cizim=cz(
        o("araba", 300, 440, b=1.2, bas=0.4, giris="pop", dongu="bob"), yz("+%21", 1620, 440, 150, KIRMIZI, 0.8, "pop"))),
    ZOOM("degerleme_kart", [HD("yüzde 27,83", [0.05, 0.28, 0.76, 0.66])], an="Vergi, harç ve cezalarda"),
    ZOOM("degerleme_grafik", [HD("yüzde 27,83 artacak", [0.04, 0.28, 0.54, 0.64])], an="Yani pek çok resmi"),
    YAT("elektrik", an="Elektrikte ise destekten", karart=0.5, cizim=cz(
        o("ampul", 520, 300, b=1.1, bas=0.3, giris="pop", dongu="bob"),
        {"n": "sayi", "bas_deger": 4000, "bit": 3000, "son_ek": " kWh", "x": 1250, "y": 300, "boyut": 130, "sayma": 1.6, "bas": 0.6, "giris": "fade", "ondalik": 0, "renk": GOLD},
        yz("DESTEK SINIRI DÜŞÜYOR", 960, 520, 54, KREM, 1.0)))]})

# 8 TEHLIKE 1 ----------------------------------------------------------------------------------------------
S.append({"etiket": "08 · TEHLİKE 1", "bolum": "Tehlike 1: Tahminler kayıyor", "satirlar": [
    "Şimdi asıl tehlikeli kısma geliyoruz.",
    "Merkez Bankası, 12 Kasım'da yayımladığı Enflasyon Raporu'nda 2026 yıl sonu enflasyon tahminini yüzde 29,5'e yükseltti. Oysa yıl için ara hedef yüzde 24'tü. Yani hedefle tahmin arasında yaklaşık 5 puanlık sapma var.",
    "2027 için ara hedef yüzde 21, 2028 için yüzde 13,5. Bu hedefler tutarsa fiyat artışı belirgin biçimde yavaşlar. Ama bu yıl hedef kaçırıldıysa, gelecek yıl için de aynı risk sürüyor.",
    "Merkez Bankası'nın kendisi de risklere dikkat çekiyor: petrol fiyatları, savaşın emtia fiyatlarına etkisi ve küresel gıda fiyatları.",
    "İkinci bir tehlike ise ücret fiyat sarmalı. Maaşlar artınca işverenin maliyeti artıyor, maliyet fiyatlara yansıyor, fiyatlar artınca yeni bir ücret talebi doğuyor.",
    "Ekonomistler asgari ücret artışının enflasyona doğrudan etkisinin sınırlı olduğunu söylüyor. Asıl mesele, zam beklentisi. Beklenti yüksek kaldıkça fiyatlar da yüksek kalıyor."],
    "plan": [
    YAT("tl1", karart=0.55, cizim=cz(
        o("uyari", 960, 330, b=1.7, bas=0.2, giris="pop", dongu="bob"), yz("ASIL TEHLİKE", 960, 650, 120, GOLD, 0.6, "pop"))),
    YAT("karahan", an="Merkez Bankası, 12 Kasım'da", etiket="TCMB BAŞKANI FATİH KARAHAN", cizim=cz(
        yz("ARA HEDEF", 250, 400, 52, KREM, 0.6), yz("%24", 250, 500, 110, MAVI, 0.9, "pop"),
        yz("TAHMİN", 1670, 400, 52, KREM, 1.4), yz("%29,5", 1670, 500, 110, KIRMIZI, 1.7, "pop")), karart=0.0),
    ZOOM("karahan_yazi", [HD("yüzde 29,5'e yükseltti", [0.0, 0.40, 0.98, 0.78])], an="Enflasyon Raporu'nda"),
    ZOOM("tcmb", [HD("yıl için ara hedef yüzde 24'tü", [0.06, 0.29, 0.48, 0.43]), HD("Yani hedefle tahmin arasında", [0.52, 0.28, 0.96, 0.43])], an="Oysa yıl için ara hedef"),
    ZOOM("tcmb", [HD("petrol fiyatları", [0.05, 0.45, 0.97, 0.69])], an="Merkez Bankası'nın kendisi de"),
    YAT("tl2", an="İkinci bir tehlike ise", karart=0.55, cizim=cz(
        o("para", 300, 420, b=1.0, bas=0.2, giris="pop"), o("ok", 420, 420, x2=560, y2=420, bas=0.5),
        o("fabrika", 700, 420, b=1.0, bas=0.9, giris="pop"), o("ok", 820, 420, x2=960, y2=420, bas=1.2),
        o("sepet", 1100, 420, b=1.0, bas=1.6, giris="pop"), o("ok", 1220, 420, x2=1360, y2=420, bas=1.9),
        o("kisi", 1560, 420, b=1.0, bas=2.3, giris="pop", duygu="dusunceli"),
        yz("MAAŞ", 300, 620, 44, GOLD, 0.4), yz("MALİYET", 700, 620, 44, GOLD, 0.9), yz("FİYAT", 1100, 620, 44, GOLD, 1.6), yz("YENİ TALEP", 1560, 620, 44, GOLD, 2.3))),
    YAT("tl3", an="Ekonomistler asgari ücret artışının", karart=0.55, cizim=cz(
        o("beyin", 960, 400, b=1.4, bas=0.3, giris="pop", dongu="pulse"), yz("ZAM BEKLENTİSİ", 960, 650, 84, GOLD, 0.8, "pop")))]})

# 9 TEHLIKE 2 ----------------------------------------------------------------------------------------------
S.append({"etiket": "09 · TEHLİKE 2", "bolum": "Tehlike 2: İşveren ve işsizlik", "satirlar": [
    "İkinci büyük tehlike, işveren tarafında.",
    "Asgari ücret yükselince her işveren bu yükü aynı rahatlıkla taşıyamıyor. Özellikle küçük esnaf ve düşük kârla çalışan işletmeler için personel maliyeti ciddi bir yük.",
    "Devlet bu yüzden desteği artırdı ama destek, ancak prim borcu olmayan ve belgelerini zamanında veren işverene uygulanıyor.",
    "Bu arada işgücü piyasasında zayıflama işaretleri var. TÜİK'e göre Temmuz Eylül döneminde işsizlik oranı yüzde 8,1'e çıktı. Hizmet üretim endeksi de Ekim ayında bir önceki aya göre yüzde 1,3 geriledi.",
    "Talep zayıflarsa işletmeler işe alımı yavaşlatabilir ya da çalışanı kayıt dışına itebilir. O zaman asgari ücret yüzde 30 artmış olsa bile, o ücreti alabilecek iş sayısı azalabilir.",
    "Son olarak ara zam meselesi var. Ekonomist Muhammet Bayram, 2027'nin temmuz ayında yeniden bir ara zam yapılma ihtimalini yüksek görüyor. Ama 2026'da yıl ortasında ara zam yapılmadı.",
    "Ara zam gelirse kayıp kısmen telafi edilir. Ama bunun garantisi yok."],
    "plan": [
    YAT("kepenk", an="Asgari ücret yükselince her işveren", karart=0.35, cizim=cz(
        o("dukkan", 480, 380, b=1.1, bas=0.4, giris="pop", dongu="bob"), yz("KÜÇÜK ESNAF", 480, 580, 56, GOLD, 0.8))),
    ZOOM("destek", [HD("prim borcu olmayan", [0.05, 0.62, 0.97, 0.96])], an="Devlet bu yüzden desteği"),
    ZOOM("issizlik", [HD("yüzde 8,1'e çıktı", [0.55, 0.28, 0.85, 0.50])], an="Bu arada işgücü piyasasında", etiket="TÜİK · TEMMUZ-EYLÜL 2026"),
    ZOOM("hizmet", [HD("yüzde 1,3 geriledi", [0.05, 0.805, 0.60, 0.845])], an="Hizmet üretim endeksi de"),
    YAT("tl2", an="Talep zayıflarsa işletmeler", karart=0.55, cizim=cz(
        o("kisi", 560, 420, b=1.3, bas=0.3, giris="pop", duygu="uzgun"), o("carpi", 1360, 420, b=1.3, bas=1.0, giris="pop"),
        yz("İŞ SAYISI AZALABİLİR", 960, 700, 64, GOLD, 1.3))),
    YAT("ekonomist", an="Son olarak ara zam meselesi", etiket="EKONOMİST MUHAMMET BAYRAM"),
    YAT("tl1", an="Ara zam gelirse kayıp", karart=0.55, cizim=cz(
        o("takvim", 560, 420, b=1.3, bas=0.3, giris="pop", dongu="bob"), yz("TEMMUZ 2027", 560, 640, 56, GOLD, 0.6),
        o("soru", 1360, 420, b=1.4, bas=1.0, giris="pop", dongu="bob"), yz("GARANTİ YOK", 1360, 640, 56, KIRMIZI, 1.3)))]})

# 10 SENARYOLAR --------------------------------------------------------------------------------------------
S.append({"etiket": "10 · SENARYOLAR", "bolum": "Üç senaryo", "satirlar": [
    "Peki 2027'de bizi neler bekleyebilir? Üç ihtimale bakalım.",
    "Birinci ihtimal: Merkez Bankası hedefine yaklaşır. Enflasyon yıl boyunca yavaşlar ve ücretin erime hızı da düşer. Ama bu senaryoda bile ilk aylarda kira, fatura ve ulaşım zamları cüzdanı sıkıştırmaya devam eder.",
    "İkinci ihtimal: Enflasyon tahminlerin üzerinde kalır. O zaman yıl ortasına doğru asgari ücretin alım gücü hızla düşer ve ara zam talebi güçlenir.",
    "Üçüncü ihtimal: Ara zam gelir ama fiyatlar da yeni zamma göre ayarlanır. Bu durumda kazanç kısa sürede kaybolur.",
    "Hangisi olursa olsun ortak nokta şu: Net 36 bin 521 lira, bugünkü fiyatlarla bile açlık sınırının altında."],
    "plan": [
    YAT("tl1", karart=0.6, cizim=cz(o("hedef", 960, 360, b=1.3, bas=0.3, giris="pop", dongu="pulse"), yz("ÜÇ İHTİMAL", 960, 650, 110, GOLD, 0.6, "pop"))),
    YAT("tl2", an="Birinci ihtimal", karart=0.6, cizim=cz(
        yz("SENARYO 1", 960, 170, 70, GOLD, 0.2, "pop"),
        o("hedef", 520, 430, b=1.2, bas=0.5, giris="pop", dongu="pulse"), o("grafik_asagi", 1400, 430, b=0.8, bas=1.0, giris="pop"),
        yz("HEDEFE YAKLAŞIR", 960, 700, 64, KREM, 1.4))),
    YAT("tl3", an="İkinci ihtimal", karart=0.6, cizim=cz(
        yz("SENARYO 2", 960, 170, 70, GOLD, 0.2, "pop"),
        o("uyari", 520, 430, b=1.3, bas=0.5, giris="pop", dongu="bob"), o("grafik_yukari", 1400, 430, b=0.8, bas=1.0, giris="pop"),
        yz("TAHMİNİN ÜSTÜNDE", 960, 700, 64, KREM, 1.4))),
    YAT("tl1", an="Üçüncü ihtimal", karart=0.6, cizim=cz(
        yz("SENARYO 3", 960, 170, 70, GOLD, 0.2, "pop"),
        o("takvim", 520, 430, b=1.3, bas=0.5, giris="pop", dongu="bob"), o("etiket", 1400, 430, metin="ZAM → FİYAT", b=1.1, bas=1.0, giris="pop", renk=KIRMIZI),
        yz("KAZANÇ KISA SÜREDE ERİR", 960, 700, 60, KREM, 1.4))),
    YAT("tl2", an="Hangisi olursa olsun", karart=0.6, cizim=cz(
        {"n": "sayi", "bas_deger": 0, "bit": 36521, "son_ek": " TL", "x": 640, "y": 380, "boyut": 110, "sayma": 1.3, "bas": 0.3, "giris": "fade", "ondalik": 0, "renk": GOLD},
        yz("NET ASGARİ ÜCRET", 640, 480, 40, KREM, 0.6),
        {"n": "sayi", "bas_deger": 0, "bit": 39508, "son_ek": " TL", "x": 1380, "y": 380, "boyut": 110, "sayma": 1.3, "bas": 1.0, "giris": "fade", "ondalik": 0, "renk": KIRMIZI},
        yz("AÇLIK SINIRI", 1380, 480, 40, KREM, 1.3), o("ok", 840, 380, x2=1020, y2=380, bas=1.2)))]})

# 11 FINAL -------------------------------------------------------------------------------------------------
S.append({"etiket": "11 · SON", "bolum": "Son", "satirlar": [
    "Toparlarsak: Asgari ücret yüzde 30,08 artarak net 36 bin 521 lira oldu.",
    "Bu artış enflasyona eşit, açlık sınırının altında ve kira, market, fatura zamlarıyla yarışmak zorunda.",
    "Asıl tehlike, rakamın kendisinden çok, fiyatların bu rakamı ne kadar hızlı eritebileceği.",
    "Peki sizce bu yüzde 30'luk zam yeterli mi? Sizin şehrinizde kira ve market bütçesi nasıl? Yorumlarda buluşalım!",
    "MGO Finans'a abone olmayı unutmayın."],
    "plan": [
    YAT("kart", karart=0.0),
    YAT("tl3", an="Bu artış enflasyona eşit", karart=0.6, cizim=cz(
        yz("%30,08 = %30,08", 960, 300, 100, GOLD, 0.4, "pop"), yz("AÇLIK SINIRININ ALTINDA", 960, 480, 70, KIRMIZI, 1.2))),
    YAT("tl1", an="Peki sizce bu yüzde 30'luk zam", karart=0.6, cizim=cz(
        o("kisi", 620, 420, b=1.3, bas=0.2, giris="pop", dongu="bob", duygu="dusunceli"),
        o("konusma", 1300, 330, b=1.6, bas=0.7, giris="pop", dongu="bob", metin="YETERLİ Mİ?"),
        yz("YORUMLARDA BULUŞALIM!", 960, 700, 70, GOLD, 1.2))),
    YAT("tl2", an="MGO Finans'a abone", karart=0.6)]})

# ---- dogrulama: her 'an' ifadesi sahne metninde gecmeli
def nrm(k):
    k = k.lower().replace("’", "'")
    return re.sub(r"[^\wçğıöşü']", "", k)

hata = 0
for i, s in enumerate(S):
    toks = [nrm(w) for l in s["satirlar"] for w in l.split()]
    def var(ifade):
        h = [nrm(w) for w in ifade.split()]
        return any(toks[j:j + len(h)] == h for j in range(len(toks) - len(h) + 1))
    for sh in s["plan"]:
        if sh.get("an") and not var(sh["an"]):
            print(f"SAHNE {i+1}: bulunamadi plan an: {sh['an']}"); hata += 1
        for k in ("zoom", "arama"):
            for h in (sh.get(k) or {}).get("hedefler", []):
                if h.get("an") and not var(h["an"]):
                    print(f"SAHNE {i+1}: bulunamadi hedef an: {h['an']}"); hata += 1

kel = sum(len(l.split()) for s in S for l in s["satirlar"])
print("kelime", kel, "tahmini dk", round(kel / 155, 1), "hata", hata)

PLAN = {
 "id": "asgari", "kanal": "finans", "foto_on": "asgari_",
 "baslik": "Asgari Ücret Açıklandı: Zam mı, Tuzak mı? Market, Kira ve Faturada 2027'de Bizi Neler Bekliyor?",
 "aciklama": ("Asgari ücret açıklandı. Peki bu zam gerçekten bir çözüm mü, yoksa asıl tehlike şimdi mi başlıyor? Net asgari ücreti dolar karşılığı, açlık sınırı, "
              "market, kira ve Ocak ayı zamları üzerinden anlatıyorum. Merkez Bankası'nın enflasyon tahminleri, işveren ve işsizlik riski ile üç olası senaryo da videoda.\n\n"
              "Bölümler:\n0:00 Açılış\n\n"
              "Bu video yatırım tavsiyesi değildir. Rakamlar belirtilen tarih ve kaynaklara aittir; tahminler garanti değildir. Kapak ve bazı görseller yapay zekâ ile üretilmiş ya da temsilîdir.\n\n"
              "Kaynaklar:\n- Çalışma ve Sosyal Güvenlik Bakanlığı, 2027 asgari ücret açıklaması (22 Aralık 2026)\n- TÜİK Tüketici Fiyat Endeksi, Kasım 2026\n- Türk-İş Açlık ve Yoksulluk Sınırı, Kasım 2026\n"
              "- TCMB Enflasyon Raporu 2026-IV (12 Kasım 2026)\n- TÜİK İşgücü İstatistikleri, Temmuz-Eylül 2026; Hizmet Üretim Endeksi, Ekim 2026\n- Dolar/TL kuru, 23 Aralık 2026"),
 "etiketler": ["asgari ücret", "asgari ücret 2027", "asgari ücret zammı", "açlık sınırı", "enflasyon", "kira artışı", "ara zam", "dolar karşılığı asgari ücret", "2027 beklentileri", "yaşam maliyeti"],
 "muzik": "merak", "sahne_bosluk": 0.3, "cumle_bosluk": 0.16, "soru_bosluk": 0.08, "whoosh": 0.0,
 "etiket_goster": False, "ilerleme_cubugu": False, "ses_kilit": False, "outro_sn": 8, "abone": True, "abone_ifadesi": "MGO Finans'a abone",
 "min_plan": 2.0, "etiket_stil": "mavi",
 "kapak": "kapak_aday/uzun_asgari_kapak.jpg",
 "yorum": "Sizce bu yüzde 30'luk zam yeterli mi? Sizin şehrinizde kira ve market bütçesi nasıl? Yorumlara yazın.",
 "sahneler": S}
json.dump(PLAN, open("uzun_asgari.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("yazildi uzun_asgari.json")
