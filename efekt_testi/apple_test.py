# TEST VIDEOSU: "Apple neden her yil iPhone cikariyor?"
# Canli robota dokunmaz: robot.py'nin fonksiyonlarini sadece okuyup kullanir, kuyruga/metinler.json'a/YouTube'a yazmaz.
# Calistirma:  python efekt_testi/apple_test.py            (gercek ses, ElevenLabs anahtari gerekir)
#              SAHTE=1 python efekt_testi/apple_test.py     (ses yok, sadece gorunum denemesi)

import html
import json
import os
import re
import subprocess
import sys
import time

import numpy as np
import requests
from PIL import Image, ImageDraw

KLASOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KLASOR)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robot as R          # noqa: E402  (sadece okuma amacli)
import efektler as E       # noqa: E402

R._kullanilan_ekle = lambda *a, **k: None   # test, "kullanilan gorsel" kaydini degistirmesin

CIKTI = os.path.join(KLASOR, "efekt_testi", "cikti")
GECICI = os.path.join(KLASOR, "efekt_testi", "gecici")
os.makedirs(CIKTI, exist_ok=True)
os.makedirs(GECICI, exist_ok=True)
os.makedirs(R.GECICI_KLASOR, exist_ok=True)
SAHTE = os.environ.get("SAHTE") == "1"
FPS = R.FPS
G, Y = R.G, R.Y

SAHNELER = [
    {"k": "Apple'ın parasının yarısı tek bir üründen geliyor.",
     "ara": ["smartphone close up", "mobile phone screen"]},
    {"k": "O ürün iPhone. Bir çeyrekte yaklaşık yüz dokuz milyar dolarlık gelirin elli dört milyar doları sadece ondan.",
     "ara": ["stock market chart", "money dollars"]},
    {"k": "Şöyle düşünün: dükkânın cirosunun yarısı tek bir ürün. O ürünü yılda bir yenilemezseniz ne olur?",
     "ara": ["shop customer", "cash register"]},
    {"k": "Müşteri eski telefonla yetinir, satış düşer, şirketin yarısı sallanır.",
     "ara": ["falling stock chart", "worried businessman"]},
    {"k": "O yüzden Apple genellikle her yıl eylülde yeni model çıkarıyor. Mesele sadece yenilik değil, düzenli satış.",
     "ara": ["calendar", "hand holding smartphone"]},
    {"k": "Bu şirketi bin dokuz yüz yetmiş altıda kuran isimlerden biri Steve Jobs'tı.",
     "ara": ["old computer", "garage workshop"]},
    {"k": "Hatta bir iddiaya göre bu takvim bile bölünüyor: Pro modeller sonbaharda, standart model baharda.",
     "ara": ["smartphone factory", "technology"]},
    {"k": "Sen telefonunu her yıl yeniler misin, yoksa bozulana kadar mı kullanırsın? "
          "Cevap ne olursa olsun, Apple'ın parasının yarısı hâlâ o telefondan geliyor.",
     "ara": ["person using smartphone", "people phones street"]},
]


def mesaj(x):
    print(x, flush=True)


# ---------------------------------------------------------------- Wikimedia Commons (acik lisansli foto)

def commons_foto(sorgu, cikis):
    """Commons'ta sorguyu arar, acik lisansli ilk uygun fotografi indirir. (yol, kaynak_yazisi) ya da None."""
    try:
        p = {"action": "query", "generator": "search", "gsrnamespace": 6, "gsrsearch": sorgu + " filetype:bitmap",
             "gsrlimit": 20, "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1500,
             "format": "json"}
        r = requests.get("https://commons.wikimedia.org/w/api.php", params=p, timeout=30,
                         headers={"User-Agent": "MGOFinansTest/1.0 (https://github.com/mgo-money/mgo-robot)"})
        sayfalar = sorted((r.json().get("query") or {}).get("pages", {}).values(), key=lambda s: s.get("index", 99))
        for s in sayfalar:
            bilgi = (s.get("imageinfo") or [{}])[0]
            if bilgi.get("mime") != "image/jpeg" or bilgi.get("width", 0) < 1200:
                continue
            meta = bilgi.get("extmetadata", {})
            lisans = (meta.get("LicenseShortName", {}).get("value") or "")
            if not re.search(r"CC0|Public domain|CC BY", lisans, re.I) or re.search(r"\bND\b|\bNC\b", lisans):
                continue
            sanatci = re.sub(r"<[^>]+>", "", html.unescape(meta.get("Artist", {}).get("value") or "")).strip()
            sanatci = (sanatci[:34] + "…") if len(sanatci) > 35 else sanatci
            url = bilgi.get("thumburl") or bilgi.get("url")
            d = requests.get(url, timeout=60, headers={"User-Agent": "MGOFinansTest/1.0"})
            if d.status_code != 200:
                continue
            with open(cikis, "wb") as f:
                f.write(d.content)
            return cikis, f"Foto: {sanatci or 'bilinmiyor'} · {lisans} · Wikimedia Commons"
    except Exception as e:
        mesaj(f"Commons hatasi: {e}")
    return None


# ---------------------------------------------------------------- zamanlama yardimcilari

def normalize(k):
    k = k.lower().replace("’", "'")
    return re.sub(r"[^\wçğıöşü']", "", k)


def an_bul(kelimeler, ifade, sonra=0.0, bitis=False):
    hedef = [normalize(x) for x in ifade.split()]
    n = len(hedef)
    norm = [normalize(w["yazi"]) for w in kelimeler]
    for i in range(len(norm) - n + 1):
        if norm[i:i + n] == hedef and kelimeler[i]["bas"] >= sonra - 1e-6:
            return kelimeler[i + n - 1]["bit"] if bitis else kelimeler[i]["bas"]
    raise ValueError("ifade bulunamadi: " + ifade)


def sahte_ses(metin, yol):
    """Sadece gorunum denemesi: ses yok, zamanlar karakter sayisindan tahmin edilir."""
    sure = len(metin) * 0.062
    subprocess.run([R.ffmpeg_yolu(), "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono",
                    "-t", f"{sure:.2f}", "-b:a", "128k", yol], check=True)
    agirlik = [0.4 if h.isspace() else (3.0 if h in ".?!:" else (1.8 if h in ",;" else 1.0)) for h in metin]
    toplam = sum(agirlik)
    baslar, bitisler, t = [], [], 0.05
    for a in agirlik:
        d = (sure - 0.1) * a / toplam
        baslar.append(t)
        bitisler.append(t + d)
        t += d
    return {"harfler": list(metin), "baslar": baslar, "bitisler": bitisler}


# ---------------------------------------------------------------- ana akis

def main():
    bas_zamani = time.time()
    metin = " ".join(s["k"] for s in SAHNELER)
    ses_yolu = os.path.join(GECICI, "ses.mp3")
    mesaj("1/4 Ses hazirlaniyor...")
    if SAHTE:
        hiza = sahte_ses(metin, ses_yolu)
    else:
        hiza = R.sesi_olustur(metin, R.KANALLAR["finans"], ses_yolu)
        hiza = R.sesi_sikilastir(ses_yolu, hiza)
    toplam = R.ses_suresi(ses_yolu) + 0.9
    # robot fonksiyonu "konusma" anahtari bekler
    sahne_listesi = [{"konusma": s["k"]} for s in SAHNELER]
    baslar, bitisler, parcalar = R.zamanlamayi_hesapla(sahne_listesi, hiza, toplam)
    kelimeler = [w for p in parcalar for w in p["kelimeler"]]
    sureler = [b - a for a, b in zip(baslar, bitisler)]
    mesaj(f"   toplam sure {toplam:.1f} sn, sahne sureleri: " + ", ".join(f"{s:.1f}" for s in sureler))

    # --- olay zamanlari (kelimelere bagli)
    A = lambda ifade, sonra=0.0, bitis=False: an_bul(kelimeler, ifade, sonra, bitis)
    t_s1, t_s2, t_s3, t_s4, t_s5, t_s6, t_s7, t_s8 = baslar
    e_kaynak = t_s2 + 0.15
    e_vs = A("elli dört", t_s2) - 0.1
    e_kaynak_son = e_vs
    e_balon = A("şöyle", t_s3) - 0.05
    e_balon_son = bitisler[2] - 0.05
    e_dus = A("satış düşer", t_s4) - 0.05
    e_sallanir = A("sallanır", t_s4)
    e_takvim = A("eylülde", t_s5) - 1.1
    e_kisi = A("steve", t_s6) - 1.0
    e_iddia = A("iddiaya", t_s7) - 0.2
    e_soru = t_s8 + 0.1
    e_hala = A("hâlâ", t_s8) - 0.1
    e_abone2 = toplam - 3.7
    e_teaser = 3.9

    # --- ses efektleri
    sfx = [(0.05, "vurus", 0.8), (0.30, "whoosh", 0.7), (0.30 + 0.45, "pop", 0.5), (1.35 + 0.3, "zil", 0.9)]
    for i in range(20):                                  # sayac "tik tik"
        sfx.append((0.2 + i * 0.075, "tik", 0.45))
    sfx.append((0.2 + 1.55, "ding", 0.9))
    sfx.append((e_teaser, "pop", 0.5))
    for b in baslar[1:]:
        sfx.append((b - 0.12, "whoosh", 0.55))
    sfx += [(e_kaynak, "pop", 0.8), (e_vs, "whoosh", 0.7), (e_vs + 1.2, "ding", 0.6)]
    sfx += [(e_balon, "pop", 0.9)]
    sfx += [(e_dus, "vurus", 0.7), (e_sallanir - 0.05, "vurus", 1.0)]
    for i in range(4):                                   # takvim: tik-tak
        sfx.append((e_takvim + 0.1 + i * 0.55 + 0.1, "tiktak" if i % 2 == 0 else "taktuk", 0.9))
    sfx += [(e_kisi, "pop", 0.9)]
    sfx += [(e_iddia, "pop", 0.8), (e_soru, "pop", 0.7), (e_soru + 0.5, "tik", 0.7), (e_soru + 0.75, "tik", 0.7)]
    sfx += [(e_hala, "konfeti", 0.7), (e_hala, "ding", 0.8), (e_abone2 + 0.3, "pop", 0.5), (e_abone2 + 1.35 + 0.3, "zil", 0.9)]
    sfx_dizi = E.sfx_izi([x for x in sfx if x[1] in E.SFX], toplam)
    sfx_yolu = os.path.join(GECICI, "sfx.wav")
    import wave
    with wave.open(sfx_yolu, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(E.SR)
        w.writeframes((sfx_dizi * 32767).astype("<i2").tobytes())

    # --- arka plan: Commons fotosu (S1) + Pixabay klipleri (digerleri)
    mesaj("2/4 Arka plan goruntuleri araniyor...")
    foto = commons_foto("iPhone smartphone", os.path.join(GECICI, "commons.jpg"))
    commons_yazi = None
    parca_yollari = []
    bu_videoda = set()
    for i, s in enumerate(SAHNELER):
        klip = None
        if i == 0 and foto:
            klip_yolu = os.path.join(GECICI, "commons.mp4")
            if R.foto_klibi_yap(foto[0], sureler[0] + 0.3, klip_yolu, 0):
                klip, commons_yazi = klip_yolu, foto[1]
        if klip is None and R.pixabay_anahtari():
            try:
                klip = R.arka_plan_bul_liste(s["ara"], sureler[i], bu_videoda)
            except Exception as e:
                mesaj(f"   arka plan hatasi: {e}")
        parca_yollari.append(klip)
    arka = R.arka_plan_videosu_yap(parca_yollari, sureler, os.path.join(GECICI, "arka.mp4"), "finans")
    mesaj(f"   arka plan: {'tamam' if arka else 'sade zemin'} ({sum(1 for p in parca_yollari if p)}/{len(parca_yollari)} klip)")

    # --- muzik
    muzik = R.muzik_sec("merak")

    # --- kare cizici
    kanal = R.KANALLAR["finans"]
    c = R.Cizici(kanal, "finans")
    ana_baslik = "APPLE'IN PARASININ|YARISI TEK ÜRÜNDEN"

    def sahne_no(t):
        n = 0
        for i, b in enumerate(baslar):
            if t >= b:
                n = i
        return n

    sarsinti_son = e_sallanir + 0.9

    def kare(t):
        img = c.golge.copy()
        img.alpha_composite(c.ust, (0, 0))
        fx = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
        n = sahne_no(t)
        yerel = t - baslar[n]

        # S1: sayac (yari)
        if n == 0:
            E.ciz_sayac(fx, t, 0, 49.6, on="%", ondalik=1, baslik=ana_baslik, etiket="APPLE GELİRİNİN PAYI: iPHONE",
                        merkez_y=800)
        # S2
        if n == 1:
            if e_kaynak <= t < e_kaynak_son:
                E.ciz_kaynak(fx, t - e_kaynak, "Webrazzi", "31 Temmuz 2026 · Apple mali yıl 3. çeyrek",
                             "iPhone geliri (Nisan-Haziran)", "54,25 milyar $", "KESİN",
                             merkez=(G // 2, 820), sure=e_kaynak_son - e_kaynak)
            if t >= e_vs:
                E.ciz_vs(fx, t - e_vs, 54.25 / 55.15, 1.0,
                         "iPHONE", "DİĞER HER ŞEY", "54,25 mlr $", "55,15 mlr $", ust=420)
                E.ciz_etiket(fx, "Kaynak: Webrazzi · diğer = toplam 109,4 − iPhone", (60, 1340))
        # S3
        if n == 2 and t >= e_balon:
            E.ciz_balon(fx, t - e_balon, ["Cironun yarısı", "= TEK ürün"], sure=e_balon_son - e_balon, merkez=(G // 2, 800))
        # S4
        if n == 3:
            yer = t - t_s4
            d = ImageDraw.Draw(fx)
            gir = E.geri((t - t_s4) / 0.4)
            E.yazi(d, (G // 2 - 90, 560), "SATIŞ", E.anton(190), E.YAZI, "mm", 9)
            E.yazi(d, (G // 2 - 90, 790), "DÜŞER", E.anton(230), E.KIRMIZI, "mm", 9)
            if t >= e_dus:
                E.ciz_cember(fx, t - e_dus, (G // 2 - 90, 795), (400, 150))
                E.ciz_ok_rakam(fx, t - e_dus, False, "", (935, 545))
        # S5
        if n == 4:
            d = ImageDraw.Draw(fx)
            E.yazi(d, (G // 2, 520), "HER YIL EYLÜL", E.anton(140), E.ALTIN, "mm", 8)
            E.yazi(d, (G // 2, 650), "DÜZENLİ SATIŞ", E.anton(100), E.YAZI, "mm", 7)
            if t >= e_takvim:
                E.ciz_takvim(fx, t - e_takvim, [2023, 2024, 2025, 2026], merkez_y=1000)
        # S6
        if n == 5 and t >= e_kisi:
            E.ciz_kisi_karti(fx, t - e_kisi, "STEVE JOBS", "Apple'ın kurucu ortaklarından biri", "1976",
                             sure=bitisler[5] - e_kisi, merkez=(G // 2, 860))
        # S7
        if n == 6 and t >= e_iddia:
            E.ciz_kaynak(fx, t - e_iddia, "9to5Mac (aktaran DonanımHaber)", "Temmuz 2026 · söylenti",
                         "iPhone 18 takvimi ikiye bölünebilir", "Apple onaylamadı", "İDDİA EDİLEN",
                         merkez=(G // 2, 840), sure=bitisler[6] - e_iddia)
        # S8
        if n == 7:
            if t < e_hala:
                E.ciz_soru(fx, t - e_soru, ["TELEFONU", "HER YIL YENİLER MİSİN?"],
                           [("A", "HER YIL", E.ALTIN), ("B", "BOZULANA KADAR", E.MAVI)], merkez_y=760)
            else:
                E.ciz_sayac(fx, t - e_hala, 0, 49.6, on="%", ondalik=1, baslik="APPLE'IN PARASININ|YARISI HÂLÂ iPHONE'DAN",
                            etiket="", sure_sayma=0.6, merkez_y=850)
                E.ciz_konfeti(fx, t - e_hala, 2.2)
        # abone kutulari (basta ve sonda)
        if 0.3 <= t <= 0.3 + 3.4:
            _abone(fx, t - 0.3)
        if e_abone2 <= t <= e_abone2 + 3.4:
            _abone(fx, t - e_abone2)
        # teaser (sonunu kacirma)
        E.ciz_teaser(fx, t - e_teaser, 3.2)
        # ilerleme cubugu ve kaynak etiketi
        E.ciz_ilerleme(fx, t / toplam)
        if commons_yazi and n == 0 and t > 1.0:
            E.ciz_etiket(fx, commons_yazi, (60, 1340))

        # sarsinti / zoom (S4 sonu)
        if e_sallanir <= t < sarsinti_son:
            p = (t - e_sallanir) / (sarsinti_son - e_sallanir)
            sal = int(26 * (1 - p))
            dx = int(np.sin(t * 90) * sal)
            dy = int(np.cos(t * 77) * sal)
            zoom = 1 + 0.07 * np.sin(np.pi * min(1, p * 1.6))
            w2, h2 = int(G * zoom), int(Y * zoom)
            z = fx.resize((w2, h2), Image.BILINEAR)
            fx = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
            fx.alpha_composite(z.crop(((w2 - G) // 2 + dx, (h2 - Y) // 2 + dy, (w2 - G) // 2 + dx + G, (h2 - Y) // 2 + dy + Y)), (0, 0))
        img.alpha_composite(fx)

        # altyazi (konusulan kelime vurgulanir)
        parca = None
        for p in parcalar:
            if p["bas"] <= t:
                parca = p
        if parca:
            c._altyazi_ciz(ImageDraw.Draw(img), parca, t)
        return img

    def _abone(fx, tl):
        E.ciz_abone(fx, tl, sure=3.4)

    # abone kutusu sabit konum: asagi (1130-1330) -> ciz_abone icinde y ayari
    mesaj("3/4 Video cizliyor...")
    video_yolu = os.path.join(CIKTI, "apple_efekt_testi.mp4")
    ses_f = (f"[2:a]loudnorm=I=-16:TP=-2:LRA=7,aresample=44100,aformat=sample_rates=44100:channel_layouts=stereo,apad,asplit=2[ses][yan];")
    if muzik:
        ses_f += (f"[3:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={R.MUZIK_SESI},afade=t=in:d=0.8,"
                  f"afade=t=out:st={max(0, toplam - 1.6):.2f}:d=1.6[m0];"
                  "[m0][yan]sidechaincompress=threshold=0.02:ratio=6:attack=10:release=450[muzik];")
    else:
        ses_f += "[yan]anullsink;"
    ses_f += "[4:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=0.9[sfx];"
    girdi = "[ses]" + ("[muzik]" if muzik else "") + "[sfx]"
    ses_f += (girdi + f"amix=inputs={3 if muzik else 2}:duration=first:normalize=0,"
              "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100,alimiter=limit=0.95[a]")
    arka_girdi = ["-i", arka] if arka else ["-f", "lavfi", "-i", f"color=c={R.PALET['finans']['hex']}:s={G}x{Y}:r={FPS}:d={toplam:.3f}"]
    komut = [R.ffmpeg_yolu(), "-y", "-loglevel", "error"] + arka_girdi + [
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{G}x{Y}", "-r", str(FPS), "-i", "-",
        "-i", ses_yolu,
    ] + (["-stream_loop", "-1", "-i", muzik] if muzik else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]) + [
        "-i", sfx_yolu,
        "-filter_complex", "[0:v][1:v]overlay=format=auto:shortest=1,format=yuv420p[v];" + ses_f,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
        "-t", f"{toplam:.3f}", "-movflags", "+faststart", video_yolu]
    hata = os.path.join(GECICI, "ffmpeg_hata.txt")
    with open(hata, "wb") as hf:
        islem = subprocess.Popen(komut, stdin=subprocess.PIPE, stderr=hf)
        kare_sayisi = int(toplam * FPS)
        try:
            for k in range(kare_sayisi):
                islem.stdin.write(kare(k / FPS).tobytes())
                if k % (FPS * 5) == 0:
                    mesaj(f"   %{int(100 * k / kare_sayisi)}")
        except BrokenPipeError:
            pass
        islem.stdin.close()
        donus = islem.wait()
    if donus != 0:
        mesaj("HATA: video birlestirilemedi")
        print(open(hata, encoding="utf-8", errors="ignore").read()[-1500:])
        sys.exit(1)
    # onizleme kareleri
    mesaj("4/4 Onizleme kareleri...")
    for ad, sn in [("a_abone", 1.8), ("b_hook", 3.0), ("c_kaynak", e_kaynak + 1.0), ("d_vs", e_vs + 1.6),
                   ("e_balon", e_balon + 1.8), ("f_dus", e_sallanir + 0.15), ("g_takvim", e_takvim + 2.2),
                   ("h_kisi", e_kisi + 1.4), ("i_iddia", e_iddia + 1.4), ("j_soru", e_soru + 1.6),
                   ("k_son", e_hala + 0.9), ("l_abone2", e_abone2 + 2.0)]:
        subprocess.run([R.ffmpeg_yolu(), "-y", "-loglevel", "error", "-ss", f"{sn:.2f}", "-i", video_yolu,
                        "-frames:v", "1", "-vf", "scale=360:-1", os.path.join(CIKTI, f"kare_{ad}.jpg")])
    mesaj(f"BITTI ({int(time.time() - bas_zamani)} sn): {video_yolu}")


if __name__ == "__main__":
    main()
