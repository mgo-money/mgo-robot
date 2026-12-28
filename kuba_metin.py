"""Kuba saldirisi Short'u: yeni_metinler.json'a 'kuba_saldiri' girdisini ekler (tekrar calistirilabilir)."""
import json
from PIL import Image
Image.open("ozel/kuba/trump1.png").convert("RGB").resize((1080, 1920), Image.LANCZOS).save("ozel/kuba/kapak.jpg", quality=95)
KB = json.load(open("kuba/kutular.json", encoding="utf-8"))

def T(m, x, y, b, r, bas, son=None, g="fade"):
    d = {"n": "yazi", "metin": m, "x": x, "y": y, "boyut": b, "renk": r, "bas": bas, "giris": g}
    if son: d["son"] = son
    return d
YES, AMB, KIR, BEY = [64, 201, 120], [227, 179, 65], [226, 72, 61], [244, 241, 232]
def VG(an, kutu, ofs=0.0): return {"tip": "vurgu", "an": an, "ofs": ofs, "kutu": list(kutu)}
def KT(an, dosya, ofs=0.0, anim=0.8): return {"tip": "katman", "an": an, "ofs": ofs, "dosya": "ozel/kuba/" + dosya, "anim": anim}
def KA(ad, an, ofs=0.0, **kw):
    d = {"tip": "kanim", "ad": ad, "an": an, "ofs": ofs}
    d.update(kw); return d
def PANO(dosya, bas=0.2): return [{"dosya": "ozel/kuba/" + dosya, "bas": bas}]
O_ = lambda ad: ["ozel/kuba/" + ad]

S = []
# 1) bombalama klibi (sessiz, cerceveli, ABD/Kuba bayraklari), konusma hemen basliyor
S.append({"konusma": "ABD Küba'yı vurdu. Ama altın yükselmedi, düştü. Dolar ise güçlendi. Peki neden?",
          "ozel": O_("s1.mp4"), "fx": [{"tip": "sarsinti", "an": "vurdu"}]})
# 2) harita: ABD bayragindan Havana'ya bomba
S.append({"konusma": "Sabaha karşı ABD, Havana Limanı'nı vurdu. Küba, Florida'nın hemen karşısında, yaklaşık 145 kilometre ötede.",
          "ozel": O_("harita.mp4"),
          "fx": [KA("bomba", "Sabaha", bomba_bas=0.7), KA("mesafe", "yaklaşık")]})
# 3) Trump'in aciklamasi (foto + alti metin, sari vurgu)
tk = KB["trump_a"]
S.append({"konusma": "Trump'a göre hedef; askeri tesis, tersane ve Küba'nın saldırgan insansız hava aracı ve füze programıydı.",
          "ozel": O_("trump_a.mp4"),
          "fx": [VG("askeri", tk[0]), VG("tersane", tk[1]), VG("insansız", tk[2]), VG("füze", tk[3])]})
# 4) yetkililer + Trump'in uyarisi
b1, b2 = KB["trump_b1"], KB["trump_b2"]
S.append({"konusma": "ABD'li yetkililer ise operasyonun sınırlı olduğunu, yeni saldırı planlanmadığını söyledi. Ama Trump uyardı: Küba saldırgan bir hamle yaparsa, çok daha güçlü ve sert bir saldırı gelecek.",
          "ozel": O_("trump_b.mp4"),
          "fx": [VG("sınırlı", b1[0]), VG("çok", b2[0], 0.0), VG("güçlü", b2[1], 0.0), KT("uyardı", "trump_b_uyari.png", 0.0, 0.8)]})
# 5) misilleme varsayimi + ABD'nin sert karsi saldirisi (animasyonlu harita)
S.append({"konusma": "Peki Küba karşılık verirse? Florida çok yakın. Misilleme gelirse ABD'nin cevabı çok daha sert olabilir.",
          "ozel": O_("harita.mp4"),
          "fx": [KA("misilleme", "Peki"), KA("karsi", "cevabı", -0.1)]})
# 6) gerilim aylardir
S.append({"konusma": "Bu sürpriz değildi. İki ülke arasındaki gerilim aylardır tırmanıyordu.", "pano": PANO("bayraklar.png"),
          "fx": [{"tip": "yazi", "satirlar": ["AYLARDIR TIRMANIYOR"], "an": "gerilim", "ofs": -0.1, "y": 440, "boyut": 84, "renkler": [AMB, AMB, AMB, AMB]}]})
# 7) Maduro
S.append({"konusma": "Ocak'ta ABD, Venezuela lideri Maduro'yu yakaladı.", "pano": PANO("maduro.png"),
          "fx": [{"tip": "yazi", "satirlar": ["3 OCAK 2026"], "an": "Ocak'ta", "ofs": 0.0, "y": 385, "boyut": 104, "renkler": [AMB, AMB, AMB, AMB]}, KA("etiket", "Venezuela", isim="NİCOLÁS MADURO", rol="Venezuela lideri", xy=[70, 1260])]})
# 8) petrol kesildi
S.append({"konusma": "Hemen ardından Küba'ya giden petrol kesildi. Yakıt bitti, Havana'da elektrik kesintileri günde yirmi saate kadar çıktı.", "pano": PANO("petrol.png"),
          "fx": [{"tip": "yazi", "satirlar": ["PETROL KESİLDİ"], "an": "petrol", "ofs": 0.0, "y": 440, "boyut": 96, "renkler": [KIR, KIR, KIR, KIR]}, {"tip": "yazi", "satirlar": ["20 SAAT KESİNTİ"], "an": "yirmi", "ofs": -0.2, "y": 1330, "boyut": 80, "renkler": [KIR, KIR, KIR, KIR]}]})
# 9) altin grafigi
S.append({"konusma": "Peki piyasa ne yaptı? Önce altına bakalım. Saldırı haberinin ardından ons altın yaklaşık yüzde bir düştü.", "ozel": O_("g_altin.mp4"),
          "fx": [KT("Peki", "g_altin_cizgi.png", 0.3, 3.6), KT("Saldırı", "g_altin_saldiri.png", -0.2, 0.5), KT("ons", "g_altin_notlar.png", 0.0, 0.8), KT("yaklaşık", "g_altin_damga.png", 0.0, 0.5)]})
# 10) dolar grafigi
S.append({"konusma": "Şimdi dolara bakalım. Dolar endeksi ise yüzde 0,3 yükseldi. Yatırımcı bu kez güvenli limanı altında değil, dolarda aradı.", "ozel": O_("g_dolar.mp4"),
          "fx": [KT("Şimdi", "g_dolar_cizgi.png", 0.3, 3.2), KT("endeksi", "g_dolar_saldiri.png", 0.0, 0.5), KT("yüzde", "g_dolar_notlar.png", 0.0, 0.8), KT("yükseldi", "g_dolar_damga.png", -0.2, 0.5)]})
# 11) neden: Kuba kucuk oyuncu
S.append({"konusma": "Peki neden? Çünkü Küba, petrol piyasasında küçük bir oyuncu. Bu saldırı petrol akışını tehdit etmiyor.", "pano": PANO("altin_trump.png"),
          "fx": [{"tip": "yazi", "satirlar": ["KÜBA: KÜÇÜK OYUNCU"], "an": "Çünkü", "ofs": 0.0, "y": 440, "boyut": 88, "renkler": [AMB, AMB, AMB, AMB]}]})
# 12) Iran farki
S.append({"konusma": "İran'da durum farklıydı. Orada mesele Hürmüz Boğazı'ydı.", "pano": PANO("satranc.png"),
          "fx": [{"tip": "yazi", "satirlar": ["İRAN FARKLI"], "an": "farklıydı", "ofs": -0.2, "y": 440, "boyut": 96, "renkler": [KIR, KIR, KIR, KIR]}]})
# 13) gemi haritasi
S.append({"konusma": "Haritadaki her nokta bir gemi. Dünya petrolünün büyük bölümü bu dar geçitten geçiyor.", "ozel": O_("gemiler.mp4"),
          "fx": [KA("gemiler", "Haritadaki", daireler=[[731, 1085, 125, 150, 1.2], [117, 1163, 130, 100, 2.2], [590, 1265, 115, 70, 3.2], [606, 861, 165, 115, 4.2]])]})
# 14) Hurmuz: akis ve kapanma
S.append({"konusma": "Hürmüz Boğazı, Basra Körfezi'ni açık denize bağlıyor. Burası kapanırsa petrol akışı durur. Şubatta uzmanlar petrolün 150 dolara çıkabileceğini söylemişti.",
          "ozel": O_("hurmuz.mp4"), "fx": [KA("hurmuz", "Hürmüz", kapanma_an="kapanırsa", fiyat_an="150")]})
# 15) Mart: Iran saldirisinda altin
S.append({"konusma": "Mart'ta İran saldırısında altın ilk gün 5 bin 434 dolara kadar fırladı. Ertesi gün 5 bin 124 dolara geriledi.", "ozel": O_("g_mart.mp4"),
          "fx": [KT("Mart'ta", "g_mart_mumlar.png", 0.0, 2.4), KT("saldırısında", "g_mart_baslik.png", 0.0, 0.5), KT("434", "g_mart_zirve.png", -0.3, 0.6), KT("Ertesi", "g_mart_dusus.png", 0.0, 0.8)]})
# 16) ders
S.append({"konusma": "Yani her savaş haberi altın al demek değildir. Piyasa haberin kendisine değil, petrol akışına ve dolara bakar.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("PİYASA NEYE", 540, 90, 100, BEY, 0.2), T("BAKIYOR?", 540, 215, 120, AMB, 0.5),
              {"n": "etiket", "metin": "PETROL AKIŞI", "x": 280, "y": 560, "b": 1.1, "bas": 2.6, "giris": "pop", "dongu": "bob"},
              {"n": "para", "x": 810, "y": 540, "b": 0.9, "bas": 3.6, "giris": "pop", "dongu": "bob"},
              T("DOLAR", 810, 720, 90, YES, 3.8)]}})
# 17) asil risk
S.append({"konusma": "Asıl risk Küba'nın cevabında.", "pano": PANO("diaz_temiz.png")})
# 18) kapanis
S.append({"konusma": "Sizce Küba karşılık verir mi, yoksa olay burada mı biter? Yorumlarda buluşalım.",
          "fx": [{"tip": "yorum", "satirlar": ["KÜBA KARŞILIK", "VERİR Mİ?"], "an": "Yorumlarda", "ofs": -0.1, "y": 1000}],
          "cizim": {"zemin": "pano", "ogeler": [T("SİZCE", 540, 120, 110, BEY, 0.2), T("OLAY BURADA MI BİTER?", 540, 260, 70, AMB, 0.9)]}})

d = json.load(open("yeni_metinler.json", encoding="utf-8"))
d = [v for v in d if v.get("id") != "kuba_saldiri"]
d.append({"id": "kuba_saldiri", "kanal": "finans", "format": "v2", "muzik": "hareketli", "muzik_carpan": 2.0, "yapildi": False, "uyari_kabul": True, "kapaksiz": True,
  "baslik": "ABD Küba'yı Vurdu: Altın Neden Düştü? Dolar ve Petrol Ne Olur? #shorts",
  "aciklama": "ABD'nin Havana Limanı'ndaki askeri tesis ve tersaneye yönelik saldırısı sonrası piyasalar: ons altın saldırı haberinin ardından yaklaşık yüzde bir geriledi, dolar endeksi yaklaşık yüzde 0,3 yükseldi. "
              "Trump'a göre hedef Küba'nın saldırgan insansız hava aracı ve füze programıydı; ABD'li yetkililer operasyonun sınırlı olduğunu ve yeni saldırı planlanmadığını söyledi. Trump, Küba'nın saldırgan bir hamlesi halinde çok daha güçlü bir saldırı olacağını belirtti. "
              "Mart'taki İran saldırısında ons altın ilk gün 5.434 dolara kadar çıkıp ertesi gün 5.124 dolara indi. Piyasa verileri 28 Aralık 2026 sabah işlemlerine aittir. Genel bilgidir; yatırım tavsiyesi değildir.",
  "etiketler": ["abd küba", "küba saldırı", "altın düştü", "altın neden düştü", "dolar", "ons altın", "gram altın", "petrol", "hürmüz boğazı", "trump küba", "havana", "ekonomi", "piyasalar", "borsa", "güvenli liman"],
  "kaynaklar": ["Reuters, Al Jazeera, Euronews (28 Aralık 2026 haberleri)", "Compound.ie / Bloomberg piyasa verileri", "Altın (GC=F), Dolar Endeksi (DX-Y.NYB) 15 dakikalık ve günlük veri, Yahoo Finance", "Bloomberg HT (2 Mart 2026 piyasa haberi)", "Medyascope (28 Şubat 2026)", "Council on Foreign Relations, The Week, New Statesman (Küba krizi)"],
  "kapak": {"satirlar": ["ABD KÜBA'YI VURDU", "ALTIN NEDEN", "DÜŞTÜ?"], "foto": "ozel/kuba/kapak.jpg", "karisim": 0.0, "yazi_merkez": 505, "karartma": 30},
  "seri": "PİYASA ANALİZİ", "sahneler": S})
json.dump(d, open("yeni_metinler.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", len(S), sum(len(s["konusma"].split()) for s in S), "kelime")
