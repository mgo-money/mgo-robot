"""MrBeast Short: gorselleri hazirlar + metinler.json'a 'mrbeast' girdisini ekler (tekrar calistirilabilir)."""
import json
from PIL import Image, ImageFilter, ImageEnhance
U = "/mnt/user-data/uploads/"
KAY = {
 "mrbeast_supermarket": "93c23307-image.jpg", "mrbeast_kirmizi": "ea7198dc-image.jpg",
 "mrbeast_tweet": "a7d47d28-image.jpg", "mrbeast_haber": "997e5243-image.jpg",
 "mrbeast_fes1": "bf96ac78-image.jpg", "mrbeast_fes2": "bb6f23db-image.webp",
 "mrbeast_fes3": "595884ee-image.jpg", "mrbeast_oyun": "abe39c4a-image.jpg", "mrbeast_kanal": "df18f125-image.jpg"}
for ad, dosya in KAY.items():
    im = Image.open(U + dosya).convert("RGB")
    if im.height > 1600:
        o = 1600 / im.height; im = im.resize((int(im.width * o), 1600), Image.LANCZOS)
    if ad == "mrbeast_tweet":
        im = im.crop((0, 125, im.width, 525))
    im.save(f"ozel/{ad}.jpg", quality=95)
# kapak: bulanik arka plan + keskin foto altta, baslik ustte
G, Y = 1080, 1920
f = Image.open("ozel/mrbeast_kirmizi.jpg")
bg = f.copy(); o = max(G / bg.width, Y / bg.height)
bg = bg.resize((int(bg.width * o) + 1, int(bg.height * o) + 1), Image.LANCZOS)
bg = bg.crop(((bg.width - G) // 2, 0, (bg.width - G) // 2 + G, Y)).filter(ImageFilter.GaussianBlur(40))
bg = ImageEnhance.Brightness(bg).enhance(0.7)
w = 800; h = int(f.height * w / f.width)
fg = f.resize((w, h), Image.LANCZOS)
bg.paste(fg, ((G - w) // 2, Y - h - 70))
bg.save("ozel/mrbeast_kapak.jpg", quality=95)

def T(m, x, y, b, r, bas, son=None, g="fade"):
    d = {"n": "yazi", "metin": m, "x": x, "y": y, "boyut": b, "renk": r, "bas": bas, "giris": g}
    if son: d["son"] = son
    return d
B, A, K, Ac = [255, 255, 255], [227, 179, 65], [226, 72, 61], [120, 190, 255]
P = lambda d, bas=0.1: {"dosya": f"ozel/mrbeast_{d}.jpg", "bas": bas}
S = []
S.append({"konusma": "MrBeast videolarından para kazanmıyor, zarar ediyor!", "pano": [P("kirmizi")],
          "fx": [{"tip": "yazi", "satirlar": ["ZARAR EDİYOR!"], "an": "zarar", "ofs": 0.0, "y": 1000, "boyut": 120}]})
S.append({"konusma": "Bloomberg'e göre 2024'te video ve televizyon kolu yaklaşık 250 milyon dolar gelir elde etti ama yaklaşık 80 milyon dolar zarar etti.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("VİDEO VE TV KOLU · 2024", 540, 60, 54, B, 0.2),
              T("GELİR", 540, 190, 64, B, 0.6),
              {"n": "sayi", "bas_deger": 0, "bit": 250, "on": "$", "son_ek": " MİLYON", "x": 540, "y": 400, "boyut": 150, "renk": A, "sayma": 1.8, "bas": 1.8, "giris": "fade"},
              T("ZARAR", 540, 620, 64, B, 6.8),
              {"n": "sayi", "bas_deger": 0, "bit": 80, "on": "-$", "son_ek": " MİLYON", "x": 540, "y": 830, "boyut": 150, "renk": K, "sayma": 1.4, "bas": 7.6, "giris": "fade"}]}})
S.append({"konusma": "Şirket üç yıl üst üste zarar etti. Üstelik her video için 3-4 milyon dolar harcadığı belirtiliyor.", "pano": [P("haber")]})
S.append({"konusma": "Peki o zaman şirketi nasıl oluyor da yaklaşık 5 milyar dolar değerlemeyle yatırım alıyor?",
          "cizim": {"zemin": "pano", "ogeler": [
              T("ZARAR EDİYOR", 540, 120, 80, K, 0.2),
              {"n": "etiket", "x": 540, "y": 420, "b": 1.4, "bas": 0.9, "giris": "pop", "metin": "AMA"},
              T("DEĞERİ", 540, 640, 84, B, 2.6),
              {"n": "sayi", "bas_deger": 0, "bit": 5, "on": "$", "son_ek": " MİLYAR", "x": 540, "y": 880, "boyut": 190, "renk": A, "sayma": 2.2, "bas": 4.0, "giris": "fade"}]}})
S.append({"konusma": "Üstelik daha 28 yaşında ve kanalının 532 milyon abonesi var.", "pano": [P("kanal")]})
S.append({"konusma": "Forbes'un 2026 yaratıcılar listesinde 300 milyon dolar kazançla bir numara.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("FORBES 2026", 540, 130, 84, B, 0.2),
              T("YARATICILAR LİSTESİ", 540, 260, 54, Ac, 0.8),
              T("#1", 540, 560, 330, A, 1.6, g="pop"),
              {"n": "sayi", "bas_deger": 0, "bit": 300, "on": "$", "son_ek": " MİLYON", "x": 540, "y": 930, "boyut": 120, "renk": B, "sayma": 1.6, "bas": 3.6, "giris": "fade"}]}})
S.append({"konusma": "Servetinin 1 ile 2,6 milyar dolar arasında olduğu söyleniyor. 26 yaşında milyarder olduğunda dünyanın en genç sekizinci milyarderi sayıldı.",
          "pano": [P("oyun")],
          "fx": [{"tip": "yazi", "satirlar": ["MİLYARDER"], "an": "milyarder", "ofs": 0.0, "y": 1170, "boyut": 130}]})
S.append({"konusma": "Peki para nereden geliyor? Çikolatadan!", "pano": [P("fes1")]})
S.append({"konusma": "Feastables adlı çikolata markası 2024'te yaklaşık 250 milyon dolar satış yaptı ve 20 milyon doların üzerinde kâr etti.",
          "pano": [P("fes2", 0.1), P("fes3", 5.0)]})
S.append({"konusma": "Finans dilinde buna loss leader deniyor: zarar ettirerek müşteri çeken ürün. Süpermarketin sana zararına süt satıp, sepetine başka şey koydurması gibi.",
          "pano": [P("supermarket")],
          "fx": [{"tip": "yazi", "satirlar": ["LOSS LEADER"], "an": "loss", "ofs": 0.0, "y": 1130, "boyut": 120}]})
S.append({"konusma": "MrBeast'in videoları süt, çikolata ise kâr.",
          "cizim": {"sablon": "karsilastir", "zemin": "pano",
                    "sol": {"n": "sepet"}, "sag": {"n": "elmas"}, "orta": " ",
                    "ogeler": [T("VİDEOLAR = SÜT", 270, 640, 46, B, 0.8), T("ZARARINA", 270, 710, 50, K, 1.2),
                               T("ÇİKOLATA = KÂR", 810, 640, 46, A, 2.2), T("ASIL GELİR", 810, 710, 50, A, 2.6),
                               T("VS", 540, 430, 80, A, 0.6)]}})
S.append({"konusma": "Şirketin CEO'su da medyayı yaptığımız her şey için bir pazarlama yatırımı diye tanımlıyor.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("CEO", 540, 110, 80, Ac, 0.2),
              T("\"YAPTIĞIMIZ HER ŞEY İÇİN", 540, 330, 66, B, 0.9),
              T("BİR", 540, 450, 80, B, 2.2),
              T("PAZARLAMA", 540, 600, 120, A, 3.2), T("YATIRIMI\"", 540, 750, 120, A, 4.2)]}})
S.append({"konusma": "Mayıs 2026'da attığı bir tweette, 24 saat içinde tam 1 beğeni alırsa o kişiye 1 milyon dolar vaat etti. Sen eğlenmek için izlerken, aslında dev bir reklamın içindesin.",
          "pano": [P("tweet")]})
S.append({"konusma": "Milyonlarca izleyici, bir çikolata markasının müşterisine dönüşüyor. Kendisi ise ocak 2026'daki röportajlarda şu an eksi param var diyor. Çünkü servet nakit değil, şirketin değeri.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("İZLEYİCİ", 540, 130, 84, B, 0.2), T("↓", 540, 270, 100, A, 1.2),
              T("MÜŞTERİ", 540, 420, 100, A, 2.0),
              T("\"ŞU AN EKSİ PARAM VAR\"", 540, 650, 56, K, 5.0),
              T("SERVET ≠ NAKİT", 540, 860, 92, B, 8.0)]}})
S.append({"konusma": "Peki sizce MrBeast başarılı mı? Yorumlarda buluşalım!",
          "fx": [{"tip": "yorum", "satirlar": ["BAŞARILI MI?"], "an": "başarılı", "ofs": -0.1, "y": 900}],
          "cizim": {"zemin": "pano", "ogeler": [
              T("SİZCE", 540, 130, 100, B, 0.2), T("MRBEAST", 540, 290, 150, A, 0.5),
              T("BAŞARILI", 270, 830, 64, A, 3.4), T("BAŞARISIZ", 810, 830, 64, K, 4.0), T("VS", 540, 830, 70, B, 3.0)]}})
d = json.load(open("metinler.json", encoding="utf-8"))
d = [v for v in d if v.get("id") != "mrbeast"]
d.append({"id": "mrbeast", "kanal": "finans", "format": "v2", "muzik": "hareketli", "muzik_carpan": 2.0, "yapildi": False, "uyari_kabul": True,
  "baslik": "MrBeast Videolardan Para Kazanmıyor, Zarar Ediyor! Peki Neden 5 Milyar Dolar Değerinde? #shorts",
  "aciklama": "MrBeast'in şirketi Beast Industries: Bloomberg'e göre 2024'te video ve televizyon kolu yaklaşık 250 milyon dolar gelirle yaklaşık 80 milyon dolar zarar etti, Feastables ise yaklaşık 250 milyon dolar satış ve 20 milyon doların üzerinde kâr bildirdi. Servet rakamları kaynağa göre değişen tahminlerdir. Loss leader genel bir kavramdır; yorumlar bu kanala aittir, yatırım tavsiyesi değildir.",
  "etiketler": ["mrbeast", "beast industries", "feastables", "mrbeast serveti", "loss leader", "para psikolojisi", "youtuber", "ekonomi"],
  "kaynaklar": ["Bloomberg 11.03.2025 (Fortune/AOL aktarımı); Forbes 2026 yaratıcılar listesi (Fortune, Tubefilter); Celebrity Net Worth; kanal ve tweet ekran görüntüleri"],
  "kapak": {"satirlar": ["MRBEAST", "ZARAR EDİYOR!", "PEKİ NEDEN 5 MİLYAR $?"], "foto": "ozel/mrbeast_kapak.jpg", "karisim": 0.0, "yazi_merkez": 505, "karartma": 30},
  "seri": "PARA DERSİ #28", "sahneler": S})
json.dump(d, open("metinler.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
t = json.load(open("telaffuz.json", encoding="utf-8"))
t.update({"MrBeast": "mister bist", "MrBeast'in": "mister bist'in", "Feastables": "fistebıls", "Forbes'un": "forbs'un", "Bloomberg'e": "blumberg'e",
          "loss leader": "los lider", "CEO'su": "si i o'su"})
json.dump(t, open("telaffuz.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", len(S), "sahne", sum(len(s["konusma"].split()) for s in S), "kelime")
