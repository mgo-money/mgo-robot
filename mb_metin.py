"""Altin / Ahmet Mert Basaran Short'u: yeni_metinler.json'a 'altin_mert' girdisini ekler (tekrar calistirilabilir)."""
import json
from PIL import Image
Image.open("ozel/altin_dikey.jpg").convert("RGB").resize((1080, 1920), Image.LANCZOS).save("ozel/mb_kapak.jpg", quality=95)

# --- klip altyazisi: konusmadan (kelime zamanlari) 
tr = json.load(open("mb/transkript.json", encoding="utf-8"))
kel = []
for s in tr:
    for w, b, e in s["kelimeler"]:
        kel.append([w.strip(), b, e])
duz = {"yapsı?": "yaptı?"}
yeni = []
i = 0
while i < len(kel):
    w, b, e = kel[i]
    if w == "art" and i + 1 < len(kel) and kel[i + 1][0] == "dışından":
        yeni.append(["artışından", b, kel[i + 1][2]]); i += 2; continue
    if w == "hem" and i + 1 < len(kel) and kel[i + 1][0] == "olsun":
        yeni.append(["hem de", b, kel[i + 1][2]]); i += 2; continue
    yeni.append([duz.get(w, w), b, e]); i += 1
kel = yeni
parcalar, cur = [], []
for w in kel:
    cur.append(w)
    metin = " ".join(x[0] for x in cur)
    son = w[0].endswith((".", "?")) or (w[0].endswith(",") and len(metin) >= 14)
    if len(metin) >= 40 or son:
        parcalar.append(cur); cur = []
if cur: parcalar.append(cur)
altyazi = []
for k, p in enumerate(parcalar):
    bas = p[0][1]; bit = p[-1][2] + 0.25
    if k + 1 < len(parcalar): bit = min(bit, parcalar[k + 1][0][1] - 0.02)
    yaz = " ".join(x[0] for x in p)
    altyazi.append({"bas": round(bas, 2), "bit": round(max(bit, bas + 0.5), 2), "yazi": yaz, "soru": yaz.endswith("?")})
altyazi[0]["bas"] = 0.0

def T(m, x, y, b, r, bas, son=None, g="fade"):
    d = {"n": "yazi", "metin": m, "x": x, "y": y, "boyut": b, "renk": r, "bas": bas, "giris": g}
    if son: d["son"] = son
    return d
YES, AMB, KIR = [64, 201, 120], [227, 179, 65], [226, 72, 61]
def YZ(satirlar, an, y=1690, boyut=88, renk=YES, sure=None, ofs=0.0):
    d = {"tip": "yazi", "satirlar": satirlar, "an": an, "ofs": ofs, "y": y, "boyut": boyut, "renkler": [renk, renk, renk, renk]}
    if sure: d["sure"] = sure
    return d
def VG(an, kutu, ofs=0.0): return {"tip": "vurgu", "an": an, "ofs": ofs, "kutu": kutu}
def KT(an, dosya, ofs=0.0, anim=0.8): return {"tip": "katman", "an": an, "ofs": ofs, "dosya": dosya, "anim": anim}

S = []
S.append({"konusma": "Bu sözler Ahmet Mert Başaran'a ait. Peki altın için söyledikleri doğru mu? Rakamlara bakalım.",
          "ozel": ["ozel/altin_dikey.jpg"],
          "fx": [{"tip": "kisi", "ad": "AHMET MERT BAŞARAN", "rol": "ALTIN İÇİN SÖYLEDİKLERİ DOĞRU MU?", "buyuk": "", "an": "Ahmet", "y": 900}]})
S.append({"konusma": "Harem'de gram altın alış 6 bin 23, satış 6 bin 117 lira.", "ozel": ["ozel/mb_hgram.mp4"],
          "fx": [VG("alış", [98, 910, 457, 1013], 0.0), VG("satış", [628, 910, 987, 1013], 0.0)]})
S.append({"konusma": "Ons ise 3 bin 638 dolar.", "ozel": ["ozel/mb_hons.mp4"],
          "fx": [VG("Ons", [144, 906, 460, 1011], 0.1), VG("ise", [675, 906, 987, 1011], 0.1)]})
S.append({"konusma": "Birinci iddia: altın düşünce sonra kazandırır. 2015'ten beri ons yüzde 15'ten fazla dört kez düştü. "
                     "Dördünde de dipten bir yıl sonra yüzde 13 ile 22 arası yükseldi. Bu yönüyle haklı. Ama bugünkü düşüş yüzde 34, hepsinden büyük.",
          "ozel": ["ozel/mb_c1.mp4"],
          "fx": [KT("2015'ten", "ozel/mb_c1_b1.png"), KT("ons", "ozel/mb_c1_b2.png", 0.1), KT("yüzde", "ozel/mb_c1_b3.png", 0.1), KT("dört", "ozel/mb_c1_b4.png", 0.1),
                 KT("Dördünde", "ozel/mb_c1_o1.png"), KT("dipten", "ozel/mb_c1_o2.png"), KT("yıl", "ozel/mb_c1_o3.png"), KT("yüzde", "ozel/mb_c1_o4.png", 0.0),
                 YZ(["BU YÖNÜYLE HAKLI"], "haklı", 1760, 80, YES, 2.6),
                 KT("bugünkü", "ozel/mb_c1_k5.png", 0.0)]})
S.append({"konusma": "İkinci iddia: gram altın 6 bin liranın altına zor iniyor. 2026'da 256 günün sadece 15'inde indi, ama geçen hafta yine indi. "
                     "Destek 5 bin 700, direnç 6 bin 250 ile 6 bin 300, sonra 6 bin 700. 6 bin kesin zemin değil.",
          "ozel": ["ozel/mb_c2.mp4"],
          "fx": [KT("liranın", "ozel/mb_c2_k1.png"), KT("15'inde", "ozel/mb_c2_k2.png"), KT("Destek", "ozel/mb_c2_k3.png"),
                 KT("direnç", "ozel/mb_c2_k4.png"), KT("sonra", "ozel/mb_c2_k5.png"),
                 YZ(["BURASI ZEMİN DEĞİL,", "BÖLGE"], "kesin", 1700, 70, AMB, None)]})
S.append({"konusma": "Dolar tarafında ana destek 3 bin 500, direnç 4 bin 100 ve 4 bin 700.", "ozel": ["ozel/mb_c3.mp4"],
          "fx": [KT("Dolar", "ozel/mb_c3_k1.png"), KT("destek", "ozel/mb_c3_k2.png"), KT("direnç", "ozel/mb_c3_k3.png"), KT("ve", "ozel/mb_c3_k4.png")]})
S.append({"konusma": "Sonuç: Başaran kısmen haklı. Zirveye göre altın yüzde 34 ucuz, ama dip olduğunu kimse bilmiyor. "
                     "Bu yüzden kademeli alım, finans dilinde maliyet ortalaması, mantıklı olabilir.",
          "ozel": ["ozel/altin_sikke_kulce.jpg"],
          "fx": [YZ(["KISMEN", "HAKLI"], "kısmen", 520, 190, AMB, 4.6, -0.1), YZ(["MALİYET", "ORTALAMASI"], "maliyet", 520, 130, YES, None, 0.0)]})
S.append({"konusma": "2027'de ons 4 bin 100 üstünde kalıcı olursa, 4 bin 500 ile 4 bin 700 gündemde. 3 bin 500 ile 4 bin 100 arasında yatay gidebilir. "
                     "3 bin 500 kırılırsa 3 bin 300 görülebilir.",
          "ozel": ["ozel/mb_c4.mp4"],
          "fx": [KT("kalıcı", "ozel/mb_c4_k1.png"), KT("yatay", "ozel/mb_c4_k2.png", -0.3), KT("kırılırsa", "ozel/mb_c4_k3.png")]})
S.append({"konusma": "Sizce altın 2027'de toparlanır mı? Yorumlarda buluşalım!", "ozel": ["ozel/altin_dikey.jpg"],
          "fx": [{"tip": "yorum", "satirlar": ["TOPARLAR MI?"], "an": "toparlanır", "ofs": -0.1, "y": 1000}],
          "cizim": {"zemin": "pano", "ogeler": [T("SİZCE", 540, 120, 100, [244, 241, 232], 0.2), T("ALTIN 2027", 540, 270, 130, AMB, 0.5)]}})
# son sahnede 'cizim' + 'ozel' birlikte: cizim sahnesi 'ozel' klibi arkada kullanir
d = json.load(open("yeni_metinler.json", encoding="utf-8"))
d = [v for v in d if v.get("id") != "altin_mert"]
d.append({"id": "altin_mert", "kanal": "finans", "format": "v2", "muzik": "hareketli", "muzik_carpan": 2.0, "yapildi": False, "uyari_kabul": True,
  "baslik": "Ahmet Mert Başaran Altın İçin Haklı mı? Gram Altın 6.000 TL, Destek Direnç ve 2027 Analizi #shorts",
  "aciklama": "Ahmet Mert Başaran'ın CNN Türk röportajındaki sözleri: altın düştüğünde sonraki yıllarda çok kazandırmış, 6 bin lira gram altın uzun süredir söylediği bir rakam. Bu videoda sözleri geçmiş fiyatlarla karşılaştırıyoruz. "
              "2015'ten bugüne ons altında yüzde 15'ten fazla düşen dört dönemin ardından bir yıl içinde yükseliş yüzde 13 ile 22 arasında gerçekleşti. Ons altın 29 Ocak 2026'daki 5.318 dolardan 20 Kasım'da 3.515 dolara indi (yaklaşık yüzde 34). "
              "Gram altın 2026'da 256 günün 15'inde 6.000 TL'nin altına indi; yılın en düşük seviyesi 20 Kasım'da 5.715 TL. Destek ve direnç bölgeleri geçmiş fiyat hareketlerinden çıkarılmıştır. Gram altın fiyatı ons ve dolar/TL kurundan hesaplanmıştır. Genel bilgidir; yatırım tavsiyesi değildir.",
  "etiketler": ["altın", "gram altın", "ons altın", "altın yorum", "altın 2027", "altın teknik analiz", "altın destek direnç", "ahmet mert başaran", "mert başaran altın", "altın alınır mı", "gram altın 6000", "altın ucuz mu", "ekonomi"],
  "kaynaklar": ["CNN Türk röportajı (Ahmet Mert Başaran, kayıt)", "Harem Altın güncel fiyat ekranı", "Altın (GC=F) ve USD/TRY geçmiş fiyat verisi, Yahoo Finance; gram fiyatı hesaplanmıştır"],
  "kapak": {"satirlar": ["MERT BAŞARAN", "ALTIN İÇİN", "HAKLI MI?"], "foto": "ozel/mb_kapak.jpg", "karisim": 0.0, "yazi_merkez": 505, "karartma": 30},
  "seri": "ALTIN ANALİZİ",
  "klip_basi": {"dosya": "ozel/mb_klip.mp4", "sure": 29.9, "w": 1000, "h": 1240, "merkez_y": 905, "egim": 0.0, "igne": False,
                "baslik": "AHMET MERT BAŞARAN ANLATIYOR", "baslik_y": 250, "altyazi": altyazi, "kaynak": "Kaynak: CNN Türk", "kaynak_boyut": 22, "kaynak_aralik": 28, "alt_y": 1745},
  "sahneler": S})
json.dump(d, open("yeni_metinler.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", len(S), sum(len(s["konusma"].split()) for s in S), "kelime"); print(json.dumps(altyazi, ensure_ascii=False))
