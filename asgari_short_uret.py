"""Asgari ucret Short: kapagi hazirlar + metinler.json'a 'asgari_short' girdisini ekler (tekrar calistirilabilir)."""
import json
from PIL import Image, ImageFilter, ImageEnhance

# kapak: bulanik arka plan + keskin foto altta, baslik ustte
G, Y = 1080, 1920
f = Image.open("ozel/asgari_kapak_foto.jpg").convert("RGB")
bg = f.copy(); o = max(G / bg.width, Y / bg.height)
bg = bg.resize((int(bg.width * o) + 1, int(bg.height * o) + 1), Image.LANCZOS)
bg = bg.crop(((bg.width - G) // 2, 0, (bg.width - G) // 2 + G, Y)).filter(ImageFilter.GaussianBlur(40))
bg = ImageEnhance.Brightness(bg).enhance(0.7)
w = 1000; h = int(f.height * w / f.width)
fg = f.resize((w, h), Image.LANCZOS)
bg.paste(fg, ((G - w) // 2, Y - h - 120))
bg.save("ozel/asgari_short_kapak.jpg", quality=95)

def T(m, x, y, b, r, bas, son=None, g="fade"):
    d = {"n": "yazi", "metin": m, "x": x, "y": y, "boyut": b, "renk": r, "bas": bas, "giris": g}
    if son: d["son"] = son
    return d
B, A, K, Ac = [255, 255, 255], [227, 179, 65], [226, 72, 61], [120, 190, 255]
P = lambda d, bas=0.1: {"dosya": f"ozel/asgari_{d}.jpg", "bas": bas}
def FX(satir, an, y=1000, boyut=110, ofs=0.0):
    return {"tip": "yazi", "satirlar": [satir] if isinstance(satir, str) else satir, "an": an, "ofs": ofs, "y": y, "boyut": boyut}
S = []
S.append({"konusma": "Asgari ücret açıklandı: net 36 bin 521 lira!", "pano": [P("hesap")], "fx": [FX("AÇIKLANDI!", "açıklandı", 1000, 120)]})
S.append({"konusma": "Ama rakamlara yakından bakınca tablo değişiyor. Zam yüzde 30,08.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("ZAM ORANI", 540, 250, 80, B, 0.3),
              T("%30,08", 540, 560, 230, A, 3.2)]}})
S.append({"konusma": "Kasım ayı yıllık enflasyon da yüzde 30,08.", "pano": [P("pahalandi")], "fx": [FX("ENFLASYON %30,08", "enflasyon", 1000, 96)]})
S.append({"konusma": "Yani zam, fiyat artışına eşit çıktı.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("ZAM", 540, 300, 110, A, 0.2), T("=", 540, 560, 170, B, 1.0), T("ENFLASYON", 540, 840, 110, K, 1.6)]}})
S.append({"konusma": "Finans dilinde buna reel ücret denir: enflasyondan arındırılmış maaş. Reel ücret yerinde sayıyor.",
          "pano": [P("tl2")], "fx": [FX("REEL ÜCRET: YERİNDE SAYIYOR", "reel", 1000, 80)]})
S.append({"konusma": "Dolara bakınca daha da kötü. Asgari ücret geçen yıl yaklaşık 655 dolardı, şimdi yaklaşık 709 dolar.",
          "pano": [P("tablo10", 0.1), P("dolar", 4.6)]})
S.append({"konusma": "Liradan yüzde 30 görünen zam, dolarda yalnızca yüzde 8.",
          "cizim": {"zemin": "pano", "ogeler": [
              T("LİRADA", 270, 330, 66, B, 0.3), T("%30", 270, 520, 170, A, 0.8),
              T("DOLARDA", 810, 330, 66, B, 2.0), T("%8", 810, 520, 170, K, 2.5)]}})
S.append({"konusma": "Türk-İş'e göre dört kişilik ailenin sadece yemek masrafı, yani açlık sınırı, 39 bin 508 lira.",
          "pano": [P("turkis")], "fx": [FX("AÇIKLIK SINIRI".replace("AÇIKLIK", "AÇLIK") + " 39.508 ₺", "açlık", 1000, 90)]})
S.append({"konusma": "Yeni asgari ücret bunun yaklaşık 3 bin lira altında.", "pano": [P("tl1")],
          "cizim": {"zemin": "pano", "ogeler": [
              T("AÇLIK SINIRININ", 540, 130, 70, B, 0.3), T("ALTINDA", 540, 250, 110, K, 0.9),
              {"n": "sayi", "bas_deger": 0, "bit": 3000, "on": "-", "son_ek": " ₺", "x": 540, "y": 520, "boyut": 190, "renk": K, "sayma": 1.2, "bas": 1.4, "giris": "fade"}]}})
S.append({"konusma": "Bekâr bir çalışanın yaşama maliyeti ise 50 bin 999 lira. Aradaki fark yaklaşık 14 bin 500 lira.", "pano": [P("isci")],
          "cizim": {"zemin": "pano", "ogeler": [
              T("BEKÂR YAŞAM MALİYETİ", 540, 110, 60, B, 0.3), T("50.999 ₺", 540, 250, 130, A, 0.8),
              T("FARK", 540, 800, 70, B, 3.8),
              {"n": "sayi", "bas_deger": 0, "bit": 14500, "on": "-", "son_ek": " ₺", "x": 540, "y": 930, "boyut": 140, "renk": K, "sayma": 1.0, "bas": 4.2, "giris": "fade"}]}})
S.append({"konusma": "Daha detaylı ve şaşırtıcı verileri duymak ve detaylı 2027 analizi için",
          "pano": [P("market", 0.1), P("elektrik", 2.4), P("ekonomist", 4.6)], "fx": [FX("ŞAŞIRTICI VERİLER", "şaşırtıcı", 1000, 100)]})
S.append({"konusma": "kanalımdaki uzun videoyu izleyebilirsiniz.",
          "pano": [{"dosya": "ozel/asgari_short_uzun.jpg", "bas": 0.1}], "fx": [FX("TAM VİDEO KANALIMDA", "uzun", 1000, 100)]})
S.append({"konusma": "Peki sizce bu zam yeterli mi? Yorumlarda buluşalım!",
          "fx": [{"tip": "yorum", "satirlar": ["YETERLİ Mİ?"], "an": "yeterli", "ofs": -0.1, "y": 1000}],
          "cizim": {"zemin": "pano", "ogeler": [
              T("SİZCE", 540, 120, 100, B, 0.2), T("ZAM", 540, 270, 150, A, 0.5)]}})

# uzun videonun kapagi (16:9) - pano icin hazirla
Image.open("kapak_aday/uzun_asgari_kapak.jpg").convert("RGB").save("ozel/asgari_short_uzun.jpg", quality=95)

d = json.load(open("metinler.json", encoding="utf-8"))
d = [v for v in d if v.get("id") != "asgari_short"]
d.append({"id": "asgari_short", "kanal": "finans", "format": "v2", "muzik": "hareketli", "muzik_carpan": 2.0, "yapildi": False, "uyari_kabul": True,
  "baslik": "Asgari Ücret 2027 Açıklandı! Zam Enflasyona Eşit, Dolarda Sadece %8 #shorts",
  "aciklama": "2027 asgari ücreti: net 36.521 TL (brüt 42.966 TL), artış %30,08. TÜİK Kasım 2026 yıllık enflasyon %30,08. Dolar karşılığı yaklaşık 655 dolardan yaklaşık 709 dolara çıkıyor (51,49 TL kuruyla). Türk-İş Kasım 2026: dört kişilik aile açlık sınırı 39.508 TL, bekâr yaşam maliyeti 50.999 TL.\n\nTam video (market, kira, fatura, ara zam ve üç senaryo): https://youtu.be/BeVN0K5mduQ\n\nKapak görseli yapay zekâ ile üretilmiştir.",
  "etiketler": ["asgari ücret 2027", "asgari ücret zammı", "2027 asgari ücret ne kadar", "açlık sınırı", "enflasyon", "reel ücret", "asgari ücret dolar karşılığı", "ekonomi"],
  "kaynaklar": ["Çalışma ve Sosyal Güvenlik Bakanlığı asgari ücret açıklaması (22 Aralık 2026); TÜİK TÜFE Kasım 2026; Türk-İş Kasım 2026 açlık ve yoksulluk sınırı; dolar/TL 23 Aralık 2026"],
  "kapak": {"satirlar": ["ASGARİ ÜCRET 2027", "AÇIKLANDI!", "ZAM = ENFLASYON?"], "foto": "ozel/asgari_short_kapak.jpg", "karisim": 0.0, "yazi_merkez": 505, "karartma": 30},
  "seri": "PARA DERSİ #29", "sahneler": S})
json.dump(d, open("metinler.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
t = json.load(open("telaffuz.json", encoding="utf-8"))
t.update({"Türk-İş'e": "Türk İş'e", "Bekâr": "bekar"})
json.dump(t, open("telaffuz.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", len(S), "sahne", sum(len(s["konusma"].split()) for s in S), "kelime")
