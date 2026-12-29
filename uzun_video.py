# MGO "uzun video" bicimi: yatay 16:9, ~8-10 dk, konusma satir satir (ElevenLabs) uretilir, gorseller konusmadaki
# ifadelere baglanir, yavas kamera hareketi, hareketli klip, animasyonlu rakam/grafik, altyazi, muzik ve ses efektleri.
# Canli robota/kuyruga dokunmaz. Kullanim:
#   python uzun_video.py uzun_ronaldo.json            (gercek ses; ElevenLabs kullanir)
#   python uzun_video.py uzun_ronaldo.json --sahte    (sessiz, tahmini zamanlarla; sadece yerel deneme)
#   python uzun_video.py uzun_ronaldo.json --sahte --bas 0 --sn 60   (yalnizca ilk 60 sn'yi ciz)
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import wave

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFilter

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KLASOR)
import efektler as E          # noqa: E402
import muzik_uret             # noqa: E402

W, H, FPS = 1920, 1080, 30
SR = 44100
ONBELLEK = os.path.join(KLASOR, "ses_onbellek")
GECICI = os.path.join(KLASOR, "gecici", "uzun")
CIKTI = os.path.join(KLASOR, "efekt_testi", "cikti")
ALTIN, YAZI, SOLUK, KOYU, PANEL, CERCEVE = E.ALTIN, E.YAZI, E.SOLUK, E.KOYU, E.PANEL, E.CERCEVE
KIRMIZI, MAVI, YESIL = E.KIRMIZI, E.MAVI, E.YESIL
CROSS = 0.38                      # gorseller arasi gecis suresi (sn)


def mesaj(x):
    print(x, flush=True)


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


# ---------------------------------------------------------------- yardimcilar

def normalize(k):
    k = k.lower().replace("’", "'")
    return re.sub(r"[^\wçğıöşü']", "", k)


def an_bul(kelimeler, ifade, sonra=0.0):
    hedef = [normalize(x) for x in ifade.split()]
    n = len(hedef)
    norm = [normalize(w["yazi"]) for w in kelimeler]
    for i in range(len(norm) - n + 1):
        if norm[i:i + n] == hedef and kelimeler[i]["bas"] >= sonra - 1e-6:
            return kelimeler[i]["bas"]
    return None


def lerp(a, b, p):
    return a + (b - a) * p


def ease(p):
    p = E.sinir(p)
    return p * p * (3 - 2 * p)


def sayi_yaz(x, ondalik):
    s = f"{x:.{ondalik}f}"
    return s.replace(".", ",")


# ---------------------------------------------------------------- SES (ElevenLabs, parca parca, onbellekli)

def anahtar_oku():
    yol = os.path.join(KLASOR, "anahtar.txt")
    with open(yol, encoding="utf-8-sig") as f:
        return f.read().strip()


ETIKET_RE = re.compile(r"\[[^\]]*\]")


def etiketsiz(metin):
    return re.sub(r"\s+", " ", ETIKET_RE.sub("", metin)).strip()


def kredi_kontrol(gereken):
    try:
        r = requests.get("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": anahtar_oku()}, timeout=30)
        if r.status_code == 200:
            v = r.json()
            kalan = v["character_limit"] - v["character_count"]
            mesaj(f"ElevenLabs kredi: {v['character_count']}/{v['character_limit']} kullanildi, kalan {kalan}, gereken ~{gereken}")
            return kalan
        mesaj(f"Not: kredi bilgisi okunamadi ({r.status_code})")
    except Exception as e:
        mesaj(f"Not: kredi kontrolu yapilamadi ({e})")
    return None


def tts_parca(metin, kanal):
    """Bir metin parcasi icin ses + harf zamanlari. Ayni metin tekrar istenirse onbellekten gelir (kredi harcanmaz)."""
    os.makedirs(ONBELLEK, exist_ok=True)
    anahtar_metin = metin
    if "SPK" in metin and kanal.get("turkce"):      # SPK okunusu degisti: bu parcalar yeniden seslendirilir
        import robot as _R0
        anahtar_metin = _R0.telaffuz_uygula(metin)[0]
    h = hashlib.sha1((kanal["ses_id"] + kanal.get("model", "") + anahtar_metin).encode("utf-8")).hexdigest()[:20]
    mp3, js = os.path.join(ONBELLEK, h + ".mp3"), os.path.join(ONBELLEK, h + ".json")
    if os.path.exists(mp3) and os.path.exists(js):
        with open(js, encoding="utf-8") as f:
            return mp3, json.load(f)
    if os.environ.get("UZUN_SES_KILIT") == "1":
        mesaj("HATA: ses onbellekte yok ve kredi kilidi acik (ElevenLabs'e gidilmedi).")
        sys.exit(3)
    import robot as _R
    okunacak, _harita = (_R.telaffuz_uygula(metin) if kanal.get("turkce") else (metin, []))
    govde = {"text": okunacak, "model_id": kanal.get("model", "eleven_multilingual_v2")}
    if kanal.get("ayarlar"):
        govde["voice_settings"] = kanal["ayarlar"]
    bas = {"xi-api-key": anahtar_oku(), "Content-Type": "application/json"}
    import base64
    for deneme in range(4):
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{kanal['ses_id']}/with-timestamps",
                          params={"output_format": "mp3_44100_128"}, headers=bas, json=govde, timeout=240)
        if r.status_code == 200:
            v = r.json()
            hz = v.get("alignment") or v.get("normalized_alignment")
            if not hz or not hz.get("characters"):
                raise RuntimeError("zaman bilgisi yok")
            with open(mp3, "wb") as f:
                f.write(base64.b64decode(v["audio_base64"]))
            kayit = {"harfler": hz["characters"], "baslar": hz["character_start_times_seconds"],
                     "bitisler": hz["character_end_times_seconds"]}
            if _harita:
                try:
                    kayit = _R.telaffuz_geri(kayit, metin, okunacak, _harita)
                except Exception as ex:
                    mesaj(f"   Not: telaffuz zamanlari geri cevrilemedi ({ex})")
            with open(js, "w", encoding="utf-8") as f:
                json.dump(kayit, f)
            return mp3, kayit
        mesaj(f"   ses hatasi {r.status_code}: {r.text[:200]} (deneme {deneme + 1})")
        if r.status_code in (400, 401, 402, 403, 422):
            break
        import time
        time.sleep(4 * (deneme + 1))
    raise RuntimeError("ElevenLabs ses yapamadi")


def sesi_coz(mp3):
    r = subprocess.run([ffmpeg(), "-loglevel", "error", "-i", mp3, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def kelimeler_cikar(kayit, etiketli):
    """Harf zamanlarindan kelime listesi (koseli parantezli ses etiketleri atilir). Etiket sesi sozle okundu mu da olculur."""
    ch, b, e = kayit["harfler"], kayit["baslar"], kayit["bitisler"]
    kel, mevcut, ic, etiket_sure = [], None, False, 0.0
    for i, c in enumerate(ch):
        if c == "[":
            ic = True
        if ic:
            etiket_sure += max(0.0, e[i] - b[i])
            if c == "]":
                ic = False
            continue
        if c.isspace():
            if mevcut:
                kel.append(mevcut)
                mevcut = None
            continue
        if mevcut is None:
            mevcut = {"yazi": "", "bas": b[i], "bit": e[i]}
        mevcut["yazi"] += c
        mevcut["bit"] = e[i]
    if mevcut:
        kel.append(mevcut)
    return kel, etiket_sure


def ses_hazirla(plan, kanal, sahte=False):
    if plan.get("ses_kilit"):
        os.environ["UZUN_SES_KILIT"] = "1"
    """Her sahne icin parcalar -> tek konusma izi. Doner: ses(np), kelimeler, sahne_baslari(gorsel), ses_bitis"""
    sahneler = plan["sahneler"]
    parcalar = []                       # (sahne_no, metin)
    for si, s in enumerate(sahneler):
        mevcut, uz = [], 0
        for satir in s["satirlar"]:
            if mevcut and uz + len(satir) > 400:
                parcalar.append((si, " ".join(mevcut)))
                mevcut, uz = [], 0
            mevcut.append(satir)
            uz += len(satir) + 1
        if mevcut:
            parcalar.append((si, " ".join(mevcut)))
    gereken = sum(len(m) for _, m in parcalar)
    mesaj(f"{len(parcalar)} ses parcasi, {gereken} karakter")
    if not sahte:
        kalan = kredi_kontrol(gereken)
        onbellekte = sum(len(m) for _, m in parcalar
                         if os.path.exists(os.path.join(ONBELLEK, hashlib.sha1((kanal["ses_id"] + kanal.get("model", "") + m).encode("utf-8")).hexdigest()[:20] + ".mp3")))
        if kalan is not None and kalan < gereken - onbellekte + 200:
            mesaj(f"HATA: ElevenLabs kredisi yetmiyor (kalan {kalan}, gereken {gereken - onbellekte}).")
            sys.exit(2)

    kelimeler, sahne_baslari = [], [None] * len(sahneler)
    ses = np.zeros(int(SR * 2.0), dtype=np.float32)
    imlec = 0.0
    onceki_son = ""
    for k, (si, metin) in enumerate(parcalar):
        yeni_sahne = sahne_baslari[si] is None
        bosluk = float(plan.get("sahne_bosluk", 0.9)) if yeni_sahne else float(plan.get("cumle_bosluk", 0.26))
        if k > 0 and onceki_son and onceki_son[-1] in "?…:":
            bosluk += float(plan.get("soru_bosluk", 0.18))
        if k == 0:
            bosluk = 0.25
        if sahte:
            kel, parca_ses = sahte_parca(etiketsiz(metin))
            lead, sure = 0.0, len(parca_ses) / SR
            kayit_kel = kel
        else:
            mp3, kayit = tts_parca(metin, kanal)
            kayit_kel, etiket_sure = kelimeler_cikar(kayit, metin)
            if ETIKET_RE.search(metin) and etiket_sure > 0.5 * len(ETIKET_RE.findall(metin)):
                mesaj(f"   UYARI: ses etiketi sesli okunmus olabilir ({etiket_sure:.1f} sn), etiketsiz yeniden uretiliyor")
                metin = etiketsiz(metin)
                mp3, kayit = tts_parca(metin, kanal)
                kayit_kel, _ = kelimeler_cikar(kayit, metin)
            tam = sesi_coz(mp3)
            esik = 0.015
            guclu = np.where(np.abs(tam) > esik)[0]
            if len(guclu) == 0:
                continue
            bas_i = max(0, guclu[0] - int(0.05 * SR))
            son_i = min(len(tam), guclu[-1] + int(0.12 * SR))
            parca_ses = tam[bas_i:son_i].copy()
            f = int(0.006 * SR)
            parca_ses[:f] *= np.linspace(0, 1, f)
            parca_ses[-f:] *= np.linspace(1, 0, f)
            lead = bas_i / SR
            sure = len(parca_ses) / SR
        bas_t = imlec + bosluk
        if yeni_sahne:
            sahne_baslari[si] = max(0.0, imlec + 0.05 if k > 0 else 0.0)
        for w in kayit_kel:
            kelimeler.append({"yazi": w["yazi"], "bas": bas_t + w["bas"] - lead, "bit": bas_t + w["bit"] - lead, "sahne": si})
        b0 = int(bas_t * SR)
        if len(ses) < b0 + len(parca_ses) + SR:
            ses = np.concatenate([ses, np.zeros(b0 + len(parca_ses) + SR * 3 - len(ses), dtype=np.float32)])
        ses[b0:b0 + len(parca_ses)] += parca_ses
        imlec = bas_t + sure
        onceki_son = metin.rstrip()
    son = imlec + 0.5
    ses = ses[:int(son * SR) + 1]
    return ses, kelimeler, sahne_baslari, son


def sahte_parca(metin):
    """Yerel deneme icin: sessiz ses + harf sayisina gore tahmini kelime zamanlari."""
    t, kel = 0.0, []
    for w in metin.split():
        d = 0.042 * len(w) + 0.07 + (0.25 if w[-1] in ".?!…:" else (0.1 if w[-1] == "," else 0))
        kel.append({"yazi": w, "bas": t, "bit": t + d * 0.85})
        t += d
    return kel, np.zeros(int(t * SR) + 1, dtype=np.float32)


# ---------------------------------------------------------------- ZAMANLAMA: gorseller ifadelere baglanir

def zaman_cizelgesi(plan, kelimeler, sahne_baslari, ses_bitis, toplam):
    sahneler = plan["sahneler"]
    cizelge = []        # dict: bas, bit, spec, sahne
    uyarilar = []
    for si, s in enumerate(sahneler):
        s_bas = sahne_baslari[si]
        s_bit = sahne_baslari[si + 1] if si + 1 < len(sahneler) else toplam
        ilk_kelime = next((w["bas"] for w in kelimeler if w["sahne"] == si), s_bas)
        shots = s["plan"]
        zamanlar = [None] * len(shots)
        for j, sh in enumerate(shots):
            if sh.get("an"):
                a = an_bul(kelimeler, sh["an"], ilk_kelime)
                if a is None:
                    uyarilar.append(f"sahne {si + 1}: ifade bulunamadi: {sh['an']}")
                else:
                    zamanlar[j] = a + sh.get("ofs", 0.0) - 0.12
        if shots[0].get("an") is None or zamanlar[0] is None:
            zamanlar[0] = s_bas
        # bilinmeyenleri komsular arasinda esit dagit
        j = 0
        while j < len(shots):
            if zamanlar[j] is None:
                k = j
                while k < len(shots) and zamanlar[k] is None:
                    k += 1
                sol = zamanlar[j - 1]
                sag = zamanlar[k] if k < len(shots) else s_bit
                n = k - j + 1
                for m in range(j, k):
                    zamanlar[m] = lerp(sol, sag, (m - j + 1) / n)
                j = k
            else:
                j += 1
        for j in range(1, len(shots)):
            mn = float(plan.get("min_plan", 1.0))
            if zamanlar[j] < zamanlar[j - 1] + mn:
                uyarilar.append(f"sahne {si + 1}: plan {j + 1} cok yakin/sirasi bozuk ({zamanlar[j]:.1f} <- {zamanlar[j - 1]:.1f})")
                zamanlar[j] = zamanlar[j - 1] + mn
        for j, sh in enumerate(shots):
            bas = zamanlar[j]
            bit = zamanlar[j + 1] if j + 1 < len(shots) else s_bit
            g = None
            if sh.get("graf"):
                g = dict(sh["graf"])
                gb = bas + 0.5
                if g.get("an"):
                    a = an_bul(kelimeler, g["an"], max(ilk_kelime, bas - 1))
                    if a is None:
                        uyarilar.append(f"sahne {si + 1}: grafik ifadesi bulunamadi: {g['an']}")
                    else:
                        gb = a - 0.1
                g["bas"] = gb
                g["bit"] = bit + CROSS * 0.5
                g["alt_zamanlar"] = []
                for ifade in g.get("alt_an", []):
                    a = an_bul(kelimeler, ifade, max(ilk_kelime, bas - 1))
                    if a is None:
                        uyarilar.append(f"sahne {si + 1}: grafik alt ifadesi bulunamadi: {ifade}")
                        a = gb + 1.0
                    g["alt_zamanlar"].append(a - 0.1)
            if sh.get("pano") or sh.get("not"):
                sh = dict(sh)
                for anah in ("pano", "not"):
                    yeni_liste = []
                    for it in sh.get(anah) or []:
                        it = dict(it)
                        if it.get("an"):
                            a = an_bul(kelimeler, it["an"], max(ilk_kelime, bas - 1))
                            if a is None:
                                uyarilar.append(f"sahne {si + 1}: pano ifadesi bulunamadi: {it['an']}")
                            else:
                                it["t"] = max(0.3, a - 0.1 - bas)
                        yeni_liste.append(it)
                    if yeni_liste:
                        sh[anah] = yeni_liste
            for anah in ("zoom", "arama"):
                if sh.get(anah) and sh[anah].get("hedefler"):
                    sh = dict(sh)
                    zz = dict(sh[anah])
                    yl = []
                    for it in zz["hedefler"]:
                        it = dict(it)
                        if it.get("an"):
                            a = an_bul(kelimeler, it["an"], max(ilk_kelime, bas - 1))
                            if a is None:
                                uyarilar.append(f"sahne {si + 1}: zoom ifadesi bulunamadi: {it['an']}")
                                it["t"] = 1.0 + 2.5 * len(yl)
                            else:
                                it["t"] = max(0.3, a + it.get("ofs", 0.0) - 0.15 - bas)
                        yl.append(it)
                    zz["hedefler"] = yl
                    sh[anah] = zz
            cizelge.append({"bas": bas, "bit": bit, "spec": sh, "sahne": si, "graf": g})
    return cizelge, uyarilar


# ---------------------------------------------------------------- GORSEL KAYNAKLARI

GORSEL_ZOOM = 0.14


class Gorsel:
    """Fotograf: 16:9'u kaplayan tabana cevrilir, kare basina kayan/yakinlasan pencere kesilir."""
    _onb = {}

    def __init__(self, yol):
        self.yol = yol
        if yol not in Gorsel._onb:
            im = Image.open(yol).convert("RGB")
            o = max(W / im.width, H / im.height)
            bw, bh = int(math.ceil(im.width * o)), int(math.ceil(im.height * o))
            Gorsel._onb[yol] = im.resize((bw, bh), Image.LANCZOS)
        self.im = Gorsel._onb[yol]

    def kare(self, p, hareket="zi", odak=(0.5, 0.5)):
        bw, bh = self.im.size
        Z = GORSEL_ZOOM
        z0, z1, c0, c1 = 1.0, 1.0 + Z, list(odak), list(odak)
        if hareket == "zo":
            z0, z1 = 1.0 + Z, 1.0
        elif hareket == "sol":
            z0 = z1 = 1.0 + Z * 0.86
            c0, c1 = [0.62, odak[1]], [0.38, odak[1]]
        elif hareket == "sag":
            z0 = z1 = 1.0 + Z * 0.86
            c0, c1 = [0.38, odak[1]], [0.62, odak[1]]
        e = ease(p)
        z = lerp(z0, z1, e)
        ww, hh = W / z, H / z
        cx = lerp(c0[0], c1[0], e) * bw
        cy = lerp(c0[1], c1[1], e) * bh
        x0 = min(max(cx - ww / 2, 0), bw - ww)
        y0 = min(max(cy - hh / 2, 0), bh - hh)
        return self.im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + ww, y0 + hh))


class KlipOkuyucu:
    def __init__(self, yol, sure):
        self.yol = yol
        self.p = subprocess.Popen(
            [ffmpeg(), "-loglevel", "error", "-stream_loop", "-1", "-i", yol, "-t", f"{sure + 2:.2f}",
             "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=rgb24",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 3 * 3)
        self.n = 0
        self.son = None

    def sonraki(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            return self.son
        self.n += 1
        self.son = Image.frombytes("RGB", (W, H), b)
        return self.son

    def kapat(self):
        try:
            self.p.stdout.close()
            self.p.kill()
            self.p.wait(timeout=5)
        except Exception:
            pass


_SON_KLIP = []


def klip_bul(sorgular, kullanilan):
    """Pixabay'dan hareketli klip (yeni_video.serbest_video ile ayni mantik). Bulunamazsa None.
    Yeni klip kalmadiysa en az kullanilani (son 3 sahnedekiler haric) tekrar kullanir: duragan gorsel yerine hareket."""
    try:
        import robot as R
        import yeni_video as YV
        yol = YV.serbest_video(R, sorgular, kullanilan, genis=True)
        if not yol:
            yol = YV.serbest_video(R, sorgular, set(_SON_KLIP[-3:]), genis=True)
        if yol:
            try:
                _SON_KLIP.append(int(os.path.basename(yol).split(".")[0]))
            except Exception:
                pass
        return yol
    except Exception as e:
        mesaj(f"   klip aranamadi {sorgular}: {str(e)[:100]}")
        return None


# ---------------------------------------------------------------- GRAFIKLER (hepsi RGBA, 1920x1080)

def kart(katman, merkez, boyut, dolgu=(10, 18, 40, 232), cerceve=ALTIN + (255,)):
    cx, cy = merkez
    w, h = boyut
    E.golge_kutu(katman, [cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], 38, dolgu, cerceve, 4)


def metin(d, xy, s, f, renk=YAZI, anchor="mm", kontur=0):
    E.yazi(d, xy, s, f, renk, anchor, kontur)


def graf_ciz(g, y, sure):
    """g: grafik tanimi, y: grafigin basindan beri sn, sure: toplam gorunme suresi. RGBA katman + 'dim' orani doner."""
    kat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gir = ease(y / 0.45)
    cik = 1.0 - ease((y - (sure - 0.4)) / 0.4)
    a = min(gir, cik)
    if a <= 0.01:
        return None, 0.0
    d = ImageDraw.Draw(kat)
    tip = g["tip"]
    cy = g.get("y", 470)
    if tip == "sayac":
        kart(kat, (W // 2, cy), (1240, 560))
        metin(d, (W // 2, cy - 190), g["baslik"], E.anton(52), ALTIN)
        v = g["hedef"] * ease(y / 1.6)
        d2 = g.get("ondalik", 1)
        s = g.get("on", "") + sayi_yaz(v, d2) + g.get("son", "")
        f = E.anton(230)
        while d.textlength(s, font=f) > 1120:
            f = E.anton(f.size - 10)
        metin(d, (W // 2, cy + 10), s, f, YAZI, kontur=6)
        if g.get("kaynak"):
            metin(d, (W // 2, cy + 200), g["kaynak"], E.kalin(34), SOLUK)
    elif tip == "cubuk":
        kart(kat, (W // 2, cy), (1400, 600))
        metin(d, (W // 2, cy - 215), g["baslik"], E.anton(50), ALTIN)
        toplam = sum(p[1] for p in g["parcalar"])
        x0, gen = W // 2 - 600, 1200
        d.rounded_rectangle([x0 - 4, cy - 100, x0 + gen + 4, cy + 20], radius=24, fill=(255, 255, 255, 30))
        x = x0
        renkler = [ALTIN, MAVI, YESIL]
        for i, (ad, deger, dis) in enumerate(g["parcalar"]):
            oran = ease((y - 0.5 - i * 0.6) / 0.9)
            wp = int(gen * deger / toplam * oran)
            if wp > 4:
                d.rounded_rectangle([x, cy - 96, x + wp, cy + 16], radius=22, fill=renkler[i % 3] + (255,))
            metin(d, (x + int(gen * deger / toplam) // 2, cy + 90), ad, E.anton(44), renkler[i % 3])
            metin(d, (x + int(gen * deger / toplam) // 2, cy + 150), dis, E.kalin(40), YAZI)
            x += int(gen * deger / toplam)
        if y > 0.7:
            metin(d, (W // 2, cy - 140), g.get("toplam", ""), E.anton(46), YAZI)
        if g.get("kaynak"):
            metin(d, (W // 2, cy + 225), g["kaynak"], E.kalin(30), SOLUK)
    elif tip == "zaman":
        m = g["maddeler"]
        kart(kat, (W // 2, cy), (1760, 420))
        metin(d, (W // 2, cy - 155), g.get("baslik", "KARİYER DURAKLARI"), E.anton(46), ALTIN)
        x0, x1 = 210, W - 210
        d.line([(x0, cy + 10), (x1, cy + 10)], fill=(255, 255, 255, 60), width=6)
        n = len(m)
        ilerle = ease(y / (0.5 + 0.55 * n))
        d.line([(x0, cy + 10), (x0 + int((x1 - x0) * ilerle), cy + 10)], fill=ALTIN + (255,), width=8)
        for i, (yil, ad) in enumerate(m):
            px = x0 + (x1 - x0) * i / (n - 1)
            gor = ease((y - 0.3 - i * 0.55) / 0.35)
            if gor <= 0:
                continue
            r = int(16 * gor)
            d.ellipse([px - r, cy + 10 - r, px + r, cy + 10 + r], fill=ALTIN + (255,))
            fy = E.anton(52)
            a2 = int(255 * gor)
            d.text((px, cy - 55), yil, font=fy, fill=YAZI + (a2,), anchor="mm")
            d.text((px, cy + 85), ad, font=E.kalin(30), fill=SOLUK + (a2,), anchor="mm")
    elif tip == "oteller":
        m = g["maddeler"]
        kart(kat, (W // 2, cy), (1200, 170 + 96 * len(m)))
        top = cy - (96 * len(m)) // 2 + 20
        metin(d, (W // 2, cy - (170 + 96 * len(m)) // 2 + 62), g.get("baslik", "PESTANA CR7 OTELLERİ"), E.anton(48), ALTIN)
        for i, s in enumerate(m):
            gor = E.geri((y - 0.3 - i * 0.4) / 0.35)
            if gor <= 0:
                continue
            yy = top + 62 + i * 92
            d.ellipse([W // 2 - 420, yy - 16, W // 2 - 388, yy + 16], fill=ALTIN + (int(255 * min(1, gor)),))
            d.text((W // 2 - 350, yy), s, font=E.anton(58), fill=YAZI + (int(255 * min(1, gor)),), anchor="lm")
    elif tip == "nike":
        kart(kat, (W // 2, cy), (1300, 460))
        metin(d, (W // 2, cy - 105), g.get("ust", "NIKE"), E.anton(190), YAZI, kontur=6)
        d.rounded_rectangle([W // 2 - 520, cy + 40, W // 2 + 520, cy + 150], radius=40, fill=ALTIN + (255,))
        metin(d, (W // 2, cy + 98), g.get("alt", "ÖMÜR BOYU ANLAŞMA"), E.anton(72), KOYU)
        if g.get("kaynak"):
            metin(d, (W // 2, cy + 190), g["kaynak"], E.kalin(30), SOLUK)
    elif tip == "takipci":
        m = g["maddeler"]
        kart(kat, (W // 2, cy), (1500, 640))
        metin(d, (W // 2, cy - 250), g.get("baslik", "TAKİPÇİ SAYISI"), E.anton(50), ALTIN)
        mx = max(v for _, v in m)
        for i, (ad, v) in enumerate(m):
            yy = cy - 150 + i * 105
            oran = ease((y - 0.4 - i * 0.3) / 1.1)
            d.text((W // 2 - 640, yy), ad, font=E.anton(50), fill=YAZI, anchor="lm")
            d.rounded_rectangle([W // 2 - 360, yy - 28, W // 2 + 340, yy + 28], radius=26, fill=(255, 255, 255, 28))
            wp = int(700 * v / mx * oran)
            if wp > 8:
                d.rounded_rectangle([W // 2 - 360, yy - 28, W // 2 - 360 + wp, yy + 28], radius=26, fill=ALTIN + (255,))
            d.text((W // 2 + 380, yy), f"{int(v * oran)} milyon", font=E.anton(46), fill=YAZI, anchor="lm")
        if g.get("kaynak"):
            metin(d, (W // 2, cy + 285), g["kaynak"], E.kalin(30), SOLUK)
    elif tip == "iki":
        m = g["maddeler"]
        for i, (ad, alt, yil) in enumerate(m):
            gor = E.geri((y - 0.2 - i * 0.7) / 0.45)
            if gor <= 0:
                continue
            cx = W // 2 + (-1 if i == 0 else 1) * 440
            k2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            kart(k2, (cx, cy), (780, 480))
            dd = ImageDraw.Draw(k2)
            metin(dd, (cx, cy - 135), ad, E.anton(100), YAZI, kontur=5)
            metin(dd, (cx, cy - 30), alt, E.kalin(40), SOLUK)
            dd.rounded_rectangle([cx - 260, cy + 40, cx + 260, cy + 150], radius=40, fill=ALTIN + (255,))
            metin(dd, (cx, cy + 96), yil, E.anton(70), KOYU)
            E.yapistir(kat, k2, (W // 2, H // 2), olcek=1.0, alfa=min(1, gor))
    elif tip == "halka":
        kart(kat, (W // 2, cy), (1100, 600))
        metin(d, (W // 2, cy - 225), g["baslik"], E.anton(54), ALTIN)
        r = 150
        cx, cyy = W // 2 - 230, cy + 30
        d.ellipse([cx - r, cyy - r, cx + r, cyy + r], outline=(255, 255, 255, 40), width=34)
        sweep = 360 * g["oran"] * ease((y - 0.4) / 1.3)
        if sweep > 1:
            d.arc([cx - r, cyy - r, cx + r, cyy + r], -90, -90 + sweep, fill=ALTIN + (255,), width=34)
        metin(d, (cx, cyy), f"%{int(g['oran'] * 100 * ease((y - 0.4) / 1.3))}", E.anton(110), YAZI, kontur=4)
        for i, s in enumerate(g["satirlar"]):
            metin(d, (W // 2 + 290, cy - 40 + i * 100), s, E.anton(62), YAZI if i == 0 else SOLUK, "mm")
    elif tip == "kavram":
        for i, (ust, ad, alt) in enumerate(g["kartlar"]):
            t0 = g["alt_zamanlar"][i] - g["bas"] if i < len(g.get("alt_zamanlar", [])) else 0.5 + i
            gor = E.geri((y - t0) / 0.45)
            if gor <= 0:
                continue
            cx = W // 2 + (-1 if i == 0 else 1) * 440
            k2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            kart(k2, (cx, cy), (780, 480), cerceve=(ALTIN if i == 0 else MAVI) + (255,))
            dd = ImageDraw.Draw(k2)
            metin(dd, (cx, cy - 150), ust, E.anton(48), ALTIN if i == 0 else MAVI)
            metin(dd, (cx, cy - 30), ad, E.anton(104), YAZI, kontur=5)
            metin(dd, (cx, cy + 105), alt, E.kalin(40), SOLUK)
            E.yapistir(kat, k2, (W // 2, H // 2), olcek=1.0, alfa=min(1, gor))
    elif tip == "soru":
        s = g["secenekler"]
        kart(kat, (W // 2, cy), (1500, 700))
        metin(d, (W // 2, cy - 270), g["baslik"], E.anton(78), ALTIN)
        for i, ad in enumerate(s):
            t0 = g["alt_zamanlar"][i] - g["bas"] if i < len(g.get("alt_zamanlar", [])) else 0.7 + i * 0.8
            gor = E.geri((y - t0) / 0.4)
            if gor <= 0:
                continue
            yy = cy - 130 + i * 118
            k2 = Image.new("RGBA", (1100, 100), (0, 0, 0, 0))
            dd = ImageDraw.Draw(k2)
            dd.rounded_rectangle([0, 0, 1099, 99], radius=50, fill=(255, 255, 255, 34), outline=ALTIN + (255,), width=3)
            dd.ellipse([14, 14, 86, 86], fill=ALTIN + (255,))
            dd.text((50, 50), str(i + 1), font=E.anton(56), fill=KOYU, anchor="mm")
            dd.text((120, 50), ad, font=E.anton(60), fill=YAZI, anchor="lm")
            E.yapistir(kat, k2, (W // 2, yy), olcek=min(1.05, 0.8 + 0.2 * gor), alfa=min(1, gor))
    elif tip == "yazi":
        kart(kat, (W // 2, cy), (1300, 360))
        metin(d, (W // 2, cy - 60), g["ust"], E.anton(110), YAZI, kontur=5)
        metin(d, (W // 2, cy + 70), g.get("alt", ""), E.anton(60), ALTIN)
    return E.alfa_uygula(kat, a) if a < 0.999 else kat, 0.5 * a


def etiket_katmani(metin_s):
    f = E.anton(44)
    tmp = Image.new("RGBA", (10, 10))
    gen = int(ImageDraw.Draw(tmp).textlength(metin_s, font=f)) + 70
    k = Image.new("RGBA", (gen, 84), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    d.rounded_rectangle([0, 0, gen - 1, 83], radius=42, fill=(9, 17, 38, 220), outline=ALTIN + (255,), width=3)
    d.text((gen // 2, 44), metin_s, font=f, fill=ALTIN, anchor="mm")
    return k


_MAVI_ETIKET = [False]


def ad_etiketi(metin_s):
    """Kisi/yer adi etiketi (sol alt): koyu seritli, ince altin cizgili (plan 'etiket_stil': 'mavi' ise mavi etiket)."""
    f = E.anton(40)
    tmp = Image.new("RGBA", (10, 10))
    gen = int(ImageDraw.Draw(tmp).textlength(metin_s, font=f)) + 64
    k = Image.new("RGBA", (gen, 76), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    if _MAVI_ETIKET[0]:
        d.rounded_rectangle([0, 0, gen - 1, 75], radius=10, fill=(28, 94, 214, 240))
        d.rounded_rectangle([0, 0, gen - 1, 75], radius=10, outline=(255, 255, 255, 120), width=2)
        d.text((gen // 2, 40), metin_s, font=f, fill=(255, 255, 255), anchor="mm")
    else:
        d.rectangle([0, 0, gen - 1, 75], fill=(9, 17, 38, 215))
        d.rectangle([0, 0, 8, 75], fill=ALTIN + (255,))
        d.text((34, 40), metin_s, font=f, fill=(244, 241, 232), anchor="lm")
    return k


def abone_katmani(y, tikla=1.8):
    k = Image.new("RGBA", (520, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    bastim = y >= tikla
    d.rounded_rectangle([0, 20, 519, 129], radius=55, fill=(110, 110, 120, 255) if bastim else (225, 38, 38, 255))
    d.text((260, 75), "ABONE OLDUN" if bastim else "ABONE OL", font=E.anton(60), fill=YAZI, anchor="mm")
    if bastim:
        d.ellipse([20, 40, 90, 110], fill=YESIL + (255,))
        d.line([(36, 76), (50, 90), (76, 58)], fill=(255, 255, 255, 255), width=8, joint="curve")
    return k


# ---------------------------------------------------------------- ALTYAZI

def altyazi_gruplari(kelimeler):
    gruplar, mevcut = [], []
    for w in kelimeler:
        mevcut.append(w)
        uz = sum(len(x["yazi"]) + 1 for x in mevcut)
        if len(mevcut) >= 7 or uz >= 44 or w["yazi"][-1] in ".?!…:;":
            gruplar.append(mevcut)
            mevcut = []
        elif w["yazi"][-1] == "," and len(mevcut) >= 4:
            gruplar.append(mevcut)
            mevcut = []
    if mevcut:
        gruplar.append(mevcut)
    cikti = []
    for i, g in enumerate(gruplar):
        bas = g[0]["bas"] - 0.06
        sonraki = gruplar[i + 1][0]["bas"] - 0.06 if i + 1 < len(gruplar) else g[-1]["bit"] + 0.4
        bit = sonraki if sonraki - g[-1]["bit"] < 0.45 else g[-1]["bit"] + 0.3
        cikti.append({"kel": g, "bas": bas, "bit": bit})
    return cikti


_ALT_ONB = {}


def altyazi_katmani(grup, gi, aktif):
    k = (gi, aktif)
    if k in _ALT_ONB:
        return _ALT_ONB[k]
    if len(_ALT_ONB) > 300:
        _ALT_ONB.clear()
    f = E.anton(62)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    kelimeler = [w["yazi"] for w in grup["kel"]]
    bos = tmp.textlength(" ", font=f)
    genlik = [tmp.textlength(x, font=f) for x in kelimeler]
    satirlar, cur, gen = [], [], 0.0
    toplam = sum(genlik) + bos * (len(genlik) - 1)
    if toplam <= 1500:
        satirlar = [list(range(len(kelimeler)))]
    else:
        yarim, acc = toplam / 2, 0.0
        for i, gw in enumerate(genlik):
            cur.append(i)
            acc += gw + bos
            if acc >= yarim and i < len(genlik) - 1 and len(satirlar) == 0:
                satirlar.append(cur)
                cur = []
        satirlar.append(cur)
    kat = Image.new("RGBA", (W, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    sy = 115 - (len(satirlar) - 1) * 40
    for sat in satirlar:
        tg = sum(genlik[i] for i in sat) + bos * (len(sat) - 1)
        x = (W - tg) / 2
        for i in sat:
            renk = ALTIN if i == aktif else (255, 255, 255)
            d.text((x, sy), kelimeler[i], font=f, fill=renk, anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0))
            x += genlik[i] + bos
        sy += 82
    _ALT_ONB[k] = kat
    return kat


# ---------------------------------------------------------------- VIDEO

def alt_gradyan():
    k = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    for i in range(420):
        d.line([(0, i), (W, i)], fill=(2, 6, 16, int(185 * (i / 420) ** 1.5)))
    return k


def filigran(ad):
    k = Image.new("RGBA", (330, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    d.text((165, 35), ad, font=E.anton(38), fill=(255, 255, 255, 150), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, 110))
    return k


def planla_gorseller(plan, cizelge, sahte, hv_kayit):
    """Her plan ogesi icin gorsel kaynagini hazirla (foto yolu ya da klip yolu)."""
    kullanilan = set()
    for c in cizelge:
        sh = c["spec"]
        c["klip"] = None
        c["foto"] = None
        if sh.get("klip_dosya"):
            c["klip"] = os.path.join(KLASOR, sh["klip_dosya"])
            if not os.path.exists(c["klip"]):
                raise SystemExit(f"klip yok: {c['klip']}")
            continue
        if sh.get("yat") or sh.get("zoom") or sh.get("arama") or sh.get("tel") or sh.get("kanal"):
            c["foto"] = None
            continue
        if sh.get("hv") and not sahte:
            if plan.get("klip_serbest"):
                import uzun_v3 as _V3c
                yol = _V3c.klip_serbest(sh["hv"], kullanilan)
            else:
                yol = klip_bul(sh["hv"], kullanilan)
            if yol:
                c["klip"] = yol
                hv_kayit.append({"sorgu": sh["hv"], "dosya": os.path.basename(yol)})
            else:
                mesaj(f"   klip bulunamadi {sh['hv']}, yedek gorsel kullaniliyor")
        ad = sh.get("g") or sh.get("yedek")
        if sh.get("pano") or sh.get("tam") or sh.get("fgraf") or (plan.get("pano_arka") and sh.get("cizim") and not (sh.get("g") or sh.get("hv"))):
            c["foto"] = None
            continue
        if sh.get("cizim") and not (sh.get("g") or sh.get("hv")):
            c["foto"] = None
            continue
        if c["klip"] is None:
            if not ad:
                ad = "kapak"
            c["foto"] = os.path.join(KLASOR, "ozel", f"{plan.get('foto_on', 'ron_')}{ad}.jpg")
            if not os.path.exists(c["foto"]):
                raise SystemExit(f"gorsel yok: {c['foto']}")


_KART_ONBELLEK = {}


def kart_yapistir(fr, kt, plan, p):
    """Beyaz kenarlikli, golgeli gazete karti: ekranin bir yanina (sol/sag/orta) fotograf yapistirir."""
    from PIL import ImageFilter
    ad = kt["g"]
    anah = (ad, kt.get("yuk", 760))
    if anah not in _KART_ONBELLEK:
        im = Image.open(os.path.join(KLASOR, "ozel", f"{plan.get('foto_on', 'ron_')}{ad}.jpg")).convert("RGB")
        yuk = int(kt.get("yuk", 760))
        w = max(200, int(im.width * yuk / im.height))
        oran = yuk / im.height
        im = im.resize((w, yuk), Image.LANCZOS)
        if oran > 1.2:
            im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=2))
        b = 16
        kart = Image.new("RGB", (w + 2 * b, yuk + 2 * b), (246, 243, 234))
        kart.paste(im, (b, b))
        _KART_ONBELLEK[anah] = kart
    kart = _KART_ONBELLEK[anah]
    z = 1.0 + 0.035 * p
    kw, kh = int(kart.width * z), int(kart.height * z)
    k2 = kart.resize((kw, kh), Image.BICUBIC).convert("RGBA")
    aci = float(kt.get("aci", 0))
    gol = Image.new("RGBA", k2.size, (0, 0, 0, 0))
    gol.paste((0, 0, 0, 150), (0, 0, kw, kh))
    if aci:
        k2 = k2.rotate(aci, expand=True, resample=Image.BICUBIC)
        gol = gol.rotate(aci, expand=True, resample=Image.BICUBIC)
    gol = gol.filter(ImageFilter.GaussianBlur(18))
    yan = kt.get("yan", "sol")
    cx = {"sol": 470, "sag": W - 470, "orta": W // 2}[yan]
    cx = int(kt.get("x", cx))
    cy = int(kt.get("y", H // 2))
    fr = fr.convert("RGBA")
    fr.alpha_composite(gol, (cx - gol.width // 2 + 12, cy - gol.height // 2 + 16))
    fr.alpha_composite(k2, (cx - k2.width // 2, cy - k2.height // 2))
    return fr.convert("RGB")



def render(plan, kelimeler, cizelge, ses, toplam, sahne_baslari, cikis_mp4, bas_sn=0.0, sure_sn=None):
    kanal_ad = plan.get("kanal_ad", "MGO FİNANS")
    gruplar = altyazi_gruplari(kelimeler)
    abone_ler = plan.get("abone_zamanlari", [])
    outro_bas = plan["_ses_bitis"]
    gradyan = alt_gradyan()
    fl = filigran(kanal_ad)
    etiketler = []
    for si, s in enumerate(plan["sahneler"]):
        if s.get("etiket") and plan.get("etiket_goster", True):
            etiketler.append((sahne_baslari[si] + 0.25, etiket_katmani(s["etiket"])))

    # ses katmanlari
    os.makedirs(GECICI, exist_ok=True)
    ses_yolu = os.path.join(GECICI, "konusma.wav")
    with wave.open(ses_yolu, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(ses, -1, 1) * 32767).astype("<i2").tobytes())
    if plan.get("_ses_filtresi"):
        import robot as _R
        suzulen = ses_yolu + ".f.wav"
        r = subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", ses_yolu, "-af", _R.SES_FILTRESI, "-ar", str(SR), suzulen],
                           capture_output=True, text=True)
        try:
            with wave.open(suzulen) as w2, wave.open(ses_yolu) as w1:
                fark = abs(w2.getnframes() / w2.getframerate() - w1.getnframes() / w1.getframerate())
            if r.returncode == 0 and fark < 1.0:
                os.replace(suzulen, ses_yolu)
                mesaj("   ses filtresi uygulandi (temizleme)")
            else:
                mesaj("Not: ses filtresi uygulanamadi, ham ses kullaniliyor")
        except Exception as ex:
            mesaj(f"Not: ses filtresi kontrolu basarisiz ({ex}), ham ses kullaniliyor")
    sfx = [(0.2, "vurus", 0.9)]
    for si in range(1, len(plan["sahneler"])):
        if float(plan.get("whoosh", 0.6)) > 0:
            sfx.append((sahne_baslari[si] - 0.1, "whoosh", float(plan.get("whoosh", 0.6))))
    for c in cizelge:
        g = c["graf"]
        if g:
            sfx.append((g["bas"], "pop", 0.8))
            if g["tip"] == "sayac":
                for k in range(int(1.6 / 0.09)):
                    sfx.append((g["bas"] + 0.2 + k * 0.09, "tik", 0.35))
                sfx.append((g["bas"] + 1.9, "ding", 0.8))
            if g["tip"] in ("soru", "kavram"):
                for a in g.get("alt_zamanlar", []):
                    sfx.append((a, "pop", 0.7))
    import uzun_zoom as _UZ
    for c in cizelge:
        if c["spec"].get("arama"):
            sfx += _UZ.sfx_olaylari(c["spec"], c["bas"])
    import uzun_v3 as _V3s
    for c in cizelge:
        if c["spec"].get("tel"):
            sfx += _V3s.tel_sfx(c["spec"], c["bas"])
        if c["spec"].get("kanal"):
            sfx += _V3s.kanal_sfx(c["spec"], c["bas"])
    if plan.get("flas", False):
        for si in range(1, len(plan["sahneler"])):
            sfx.append((sahne_baslari[si] - 0.05, "whoosh", 0.8))
    for ab in abone_ler:
        sfx += [(ab + 0.2, "pop", 0.6), (ab + 1.8, "zil", 0.9)]
    dizi = E.sfx_izi([x for x in sfx if 0 <= x[0] < toplam], toplam)
    sfx_yolu = os.path.join(GECICI, "sfx.wav")
    with wave.open(sfx_yolu, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((dizi * 32767).astype("<i2").tobytes())
    muzik_yolu = os.path.join(GECICI, "muzik.wav")
    try:
        import robot as _R
        gercek = _R.muzik_sec(plan.get("muzik", "merak"))
        if plan.get("muzik_dosya"):
            _md = os.path.join(KLASOR, "muzik", plan["muzik_dosya"])
            if os.path.exists(_md):
                gercek = _md
    except Exception:
        gercek = None
    if gercek:
        mesaj(f"   muzik: {os.path.basename(gercek)}")
        muzik_yolu = gercek
    else:
        mesaj("   muzik: uretilen (kutuphane bos)")
        muzik_uret.muzik_uret(muzik_yolu, 100)

    kopya = [dict(c) for c in cizelge]
    okuyucular = {}
    acik = {}
    n_kare = int(toplam * FPS)
    ilk = int(bas_sn * FPS)
    son = n_kare if sure_sn is None else min(n_kare, ilk + int(sure_sn * FPS))
    sure_cikti = (son - ilk) / FPS

    def gorunur(t):
        return [i for i, c in enumerate(cizelge) if c["bas"] - 0.001 <= t < c["bit"] + CROSS]

    _KOSE = {}

    def kose_yapistir(fr, i, t):
        lst = plan.get("kose")
        sh = cizelge[i]["spec"]
        if not lst or sh.get("kose") == "yok":
            return fr
        ad = sh.get("kose") or lst[i % len(lst)]
        if ad not in _KOSE:
            im = Image.open(os.path.join(KLASOR, "ozel", f"{plan.get('foto_on', '')}{ad}.jpg")).convert("RGB")
            tw, th = 250, 170
            o = max(tw / im.width, th / im.height)
            im = im.resize((int(im.width * o) + 1, int(im.height * o) + 1), Image.LANCZOS)
            im = im.crop(((im.width - tw) // 2, (im.height - th) // 2, (im.width - tw) // 2 + tw, (im.height - th) // 2 + th))
            b = 7
            k = Image.new("RGB", (tw + 2 * b, th + 2 * b), (226, 232, 244))
            k.paste(im, (b, b))
            k = k.convert("RGBA")
            _KOSE[ad] = k
        k = _KOSE[ad]
        tl = t - cizelge[i]["bas"]
        a = E.sinir(tl / 0.5) * E.sinir((cizelge[i]["bit"] + CROSS - t) / 0.4)
        if a <= 0.02:
            return fr
        import math as _m
        dy = int(5 * _m.sin(t * 1.6))
        k2 = E.alfa_uygula(k.copy(), a)
        fr = fr.copy()
        fr.paste(k2, (1632, 128 + dy + int((1 - a) * -30)), k2)
        return fr

    def shot_kare(i, t):
        fr = kose_yapistir(_shot_kare_ic(i, t), i, t)
        et = cizelge[i]["spec"].get("ad_etiket")
        if et:
            tl = t - cizelge[i]["bas"]
            sp = cizelge[i]["spec"]
            ust = bool(sp.get("zoom") or sp.get("arama"))
            sure = 3.6 if ust else 1e9
            a = E.sinir(tl / 0.5) * E.sinir((cizelge[i]["bit"] + CROSS - t) / 0.4) * E.sinir((sure - tl) / 0.4)
            if a > 0.02:
                k = ad_etiketi(et)
                k = E.alfa_uygula(k, a)
                fr = fr.copy()
                fr.paste(k, (64 + int((1 - a) * -40), 22 if ust else 690), k)
        return fr

    def _shot_kare_ic(i, t):
        c = cizelge[i]
        p = E.sinir((t - c["bas"]) / max(0.5, c["bit"] + CROSS - c["bas"]))
        sh = c["spec"]
        cz = sh.get("cizim")
        if sh.get("fgraf"):
            import importlib as _IL
            _AG = _IL.import_module(plan.get('grafik_modul', 'altin_grafik'))
            tl = max(0.0, t - c["bas"])
            fr = _AG.kare(sh["fgraf"], tl)
            if cz:
                import cizim_lib as _CL
                lay = _CL.cizim_katman_yatay(cz, tl, c["bit"] + CROSS - c["bas"])
                fr = fr.convert("RGBA")
                fr.alpha_composite(lay)
                fr = fr.convert("RGB")
            return fr
        if sh.get("kanal"):
            import uzun_v3 as _V3k
            return _V3k.kanal_kare(sh, max(0.0, t - c["bas"]), plan)
        if sh.get("tel"):
            import uzun_v3 as _V3
            tl = max(0.0, t - c["bas"])
            fr = _V3.tel_kare(sh, tl, plan)
            if cz:
                import cizim_lib as _CL
                lay = _CL.cizim_katman_yatay(cz, tl, c["bit"] + CROSS - c["bas"])
                fr = fr.convert("RGBA")
                fr.alpha_composite(lay)
                fr = fr.convert("RGB")
            return fr
        if sh.get("zoom") or sh.get("arama"):
            import uzun_zoom as _UZ
            tl = max(0.0, t - c["bas"])
            fr = _UZ.zoom_kare(sh, tl, plan)
            if cz:
                import cizim_lib as _CL
                lay = _CL.cizim_katman_yatay(cz, tl, c["bit"] + CROSS - c["bas"])
                fr = fr.convert("RGBA")
                fr.alpha_composite(lay)
                fr = fr.convert("RGB")
            return fr
        if sh.get("pano") or sh.get("tam") or sh.get("yat") or (plan.get("pano_arka") and cz and not c["klip"] and not c["foto"]):
            import uzun_pano as _PN
            tl = max(0.0, t - c["bas"])
            if sh.get("tam"):
                fr = _PN.tam_kare(sh["tam"], p, plan)
            elif sh.get("yat"):
                fr = _PN.yat_kare(sh["yat"], p, plan, sh.get("h", "zi"))
                kr = float(sh.get("karart", 0.30 if cz else 0.0))
                if kr > 0:
                    fr = Image.blend(fr, Image.new("RGB", (W, H), (0, 0, 0)), kr)
            else:
                fr = _PN.pano_kare(sh, tl, p, plan)
            if cz:
                import cizim_lib as _CL
                lay = _CL.cizim_katman_yatay(cz, tl, c["bit"] + CROSS - c["bas"])
                fr = fr.convert("RGBA")
                fr.alpha_composite(lay)
                fr = fr.convert("RGB")
            return fr
        if c["klip"]:
            if i not in okuyucular:
                okuyucular[i] = KlipOkuyucu(c["klip"], c["bit"] - c["bas"] + CROSS + 1)
            fr = okuyucular[i].sonraki()
            fr = fr if fr is not None else Image.new("RGB", (W, H), (8, 12, 26))
        elif cz and not c["foto"]:
            import cizim_lib as _CL
            tl = max(0.0, t - c["bas"])
            return _CL.cizim_kare_yatay(cz, tl, c["bit"] + CROSS - c["bas"])
        else:
            if i not in acik:
                acik[i] = Gorsel(c["foto"])
            fr = acik[i].kare(p, sh.get("h", "zi"), tuple(sh.get("odak", (0.5, 0.5))))
        if cz:                      # fotograf / klip ustune hareketli cizim bindir
            import cizim_lib as _CL
            tl = max(0.0, t - c["bas"])
            kr = float(sh.get("karart", 0.14))
            if kr > 0:
                fr = Image.blend(fr, Image.new("RGB", (W, H), (0, 0, 0)), kr)
            kt = sh.get("kart")
            if kt:
                for _k in (kt if isinstance(kt, list) else [kt]):
                    fr = kart_yapistir(fr, _k, plan, p)
            lay = _CL.cizim_katman_yatay(cz, tl, c["bit"] + CROSS - c["bas"])
            fr = fr.convert("RGBA")
            fr.alpha_composite(lay)
            fr = fr.convert("RGB")
        return fr

    kanal_hex = "0x091126"
    ses_f = ("[1:a]aformat=sample_rates=44100:channel_layouts=stereo,loudnorm=I=-16.5:TP=-2:LRA=7,aresample=44100,"
             "aformat=sample_rates=44100:channel_layouts=stereo,apad,asplit=2[ses][yan];"
             "[2:a]aformat=sample_rates=44100:channel_layouts=stereo,loudnorm=I=-34:TP=-3:LRA=7,afade=t=in:d=1.5,"
             f"afade=t=out:st={max(0, toplam - 3.0):.2f}:d=3.0[m0];"
             "[m0][yan]sidechaincompress=threshold=0.03:ratio=2.5:attack=20:release=1200[muzik];"
             "[3:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=0.7[sfx];"
             "[ses][muzik][sfx]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=9,"
             "aresample=44100,alimiter=limit=0.95[a]")
    onizleme = os.environ.get("UZUN_KALITE", "") == "onizleme"
    vf = "vignette=angle=PI/5,eq=contrast=1.05:saturation=1.1:gamma=0.97"
    if onizleme:
        vf += ",scale=1280:720"
    vf += ",format=yuv420p"
    enc = (["-crf", "29", "-maxrate", "1000k", "-bufsize", "2000k", "-b:a", "96k"] if onizleme
           else ["-crf", "22", "-maxrate", "9M", "-bufsize", "18M", "-b:a", "192k"])
    komut = [ffmpeg(), "-y", "-loglevel", "error",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-ss", f"{bas_sn:.3f}", "-i", ses_yolu, "-ss", f"{bas_sn:.3f}", "-stream_loop", "-1", "-i", muzik_yolu,
             "-ss", f"{bas_sn:.3f}", "-i", sfx_yolu,
             "-filter_complex", f"[0:v]{vf}[v];" + ses_f, "-map", "[v]", "-map", "[a]",
             "-c:v", "libx264", "-preset", "veryfast", *enc, "-c:a", "aac",
             "-t", f"{sure_cikti:.3f}", "-movflags", "+faststart", cikis_mp4]
    hata = os.path.join(GECICI, "ffmpeg_hata.txt")
    kayit = []
    with open(hata, "wb") as hf:
        islem = subprocess.Popen(komut, stdin=subprocess.PIPE, stderr=hf)
        try:
            for k in range(ilk, son):
                t = k / FPS
                # klip okuyuculari sirayla ilerlesin: gorunmeyenleri kapat
                gor = gorunur(t)
                for i in list(okuyucular):
                    if i not in gor:
                        okuyucular.pop(i).kapat()
                for i in list(acik):
                    if i not in gor and cizelge[i]["bit"] + CROSS < t - 2:
                        acik.pop(i)
                if not gor:
                    gor = [max(0, min(len(cizelge) - 1, next((i for i, c in enumerate(cizelge) if c["bas"] > t), len(cizelge)) - 1))]
                fr = shot_kare(gor[0], t)
                if len(gor) > 1:
                    i2 = gor[-1]
                    alfa = E.sinir((t - cizelge[i2]["bas"]) / CROSS)
                    f2 = shot_kare(i2, t)
                    fr = Image.blend(fr, f2, ease(alfa))
                img = fr.copy()
                if plan.get("flas", False):
                    import uzun_v3 as _V3f
                    img = _V3f.flas(img, t, sahne_baslari[1:], float(plan.get("flas_guc", 0.7)))
                # grafik varsa arka plani karart
                grf = None
                for c in cizelge:
                    g = c["graf"]
                    if g and g["bas"] <= t < g["bit"]:
                        grf = g
                        break
                dim = 0.0
                kat = None
                if grf:
                    kat, dim = graf_ciz(grf, t - grf["bas"], grf["bit"] - grf["bas"])
                if dim > 0.01:
                    img = Image.blend(img, Image.new("RGB", (W, H), (4, 8, 20)), dim)
                img.paste(gradyan, (0, H - 420), gradyan)
                img.paste(fl, (W - 360, 34), fl)
                if kat is not None:
                    img.paste(kat, (0, 0), kat)
                for eb, ek in etiketler:
                    if eb <= t < eb + 3.6:
                        yy = t - eb
                        gir = ease(yy / 0.4)
                        cik = ease((3.6 - yy) / 0.4)
                        x = int(-ek.width + (60 + ek.width) * min(gir, cik))
                        img.paste(ek, (x, 56), ek)
                for ab in abone_ler:
                    if ab <= t < ab + 4.2:
                        yy = t - ab
                        kk = abone_katmani(yy)
                        o = E.geri(yy / 0.45) * ease((4.2 - yy) / 0.4)
                        if o > 0.02:
                            kk2 = kk.resize((max(1, int(kk.width * (0.85 + 0.15 * min(1, o)) * 0.9)), max(1, int(kk.height * (0.85 + 0.15 * min(1, o)) * 0.9))))
                            kk2 = E.alfa_uygula(kk2, min(1, o))
                            img.paste(kk2, (W - kk2.width - 70, 760), kk2)
                # altyazi
                for gi, gr in enumerate(gruplar):
                    if gr["bas"] <= t < gr["bit"]:
                        aktif = max((j for j, w in enumerate(gr["kel"]) if w["bas"] - 0.02 <= t), default=0)
                        ak = altyazi_katmani(gr, gi, aktif)
                        img.paste(ak, (0, H - 280), ak)
                        break
                # ilerleme cubugu
                if plan.get("ilerleme_cubugu", True):
                    d = ImageDraw.Draw(img)
                    d.rectangle([0, H - 6, int(W * t / toplam), H], fill=ALTIN)
                islem.stdin.write(img.tobytes())
                if (k - ilk) % (FPS * 10) == 0:
                    mesaj(f"   video %{int(100 * (k - ilk) / max(1, son - ilk))}  ({t:.0f} / {toplam:.0f} sn)")
                    if os.environ.get("KARE_KAYDET") and (k - ilk) % (FPS * 20) == 0:
                        kayit.append(img.resize((480, 270)))
        except BrokenPipeError:
            mesaj("HATA: ffmpeg beklenmedik sekilde kapandi")
        islem.stdin.close()
        donus = islem.wait()
    for o in okuyucular.values():
        o.kapat()
    if donus != 0:
        mesaj("HATA: video birlestirilemedi:")
        print(open(hata, encoding="utf-8", errors="ignore").read()[-1500:])
        sys.exit(1)
    return kayit


def kalite_kontrol(video, beklenen_sure):
    sorunlar = []
    r = subprocess.run([ffmpeg(), "-i", video], capture_output=True, text=True, errors="ignore")
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    sure = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0
    if abs(sure - beklenen_sure) > 3:
        sorunlar.append(f"sure beklenenden farkli ({sure:.1f} / {beklenen_sure:.1f})")
    karanlik = 0
    for i in range(0, int(sure), 2):
        r = subprocess.run([ffmpeg(), "-loglevel", "error", "-ss", str(i), "-i", video, "-frames:v", "1", "-vf", "scale=64:36,format=gray",
                            "-f", "rawvideo", "-"], capture_output=True)
        if len(r.stdout) == 64 * 36 and np.frombuffer(r.stdout, dtype=np.uint8).mean() < 22:
            karanlik += 1
            if karanlik >= 2:
                sorunlar.append(f"karanlik kare {i} sn civarinda")
                break
        else:
            karanlik = 0
    return sorunlar, sure


def ana():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--sahte", action="store_true")
    ap.add_argument("--bas", type=float, default=0.0)
    ap.add_argument("--sn", type=float, default=None)
    a = ap.parse_args()
    with open(os.path.join(KLASOR, a.plan), encoding="utf-8") as f:
        plan = json.load(f)
    global GORSEL_ZOOM
    GORSEL_ZOOM = float(plan.get("foto_zoom", GORSEL_ZOOM))
    _MAVI_ETIKET[0] = plan.get("etiket_stil") == "mavi"
    import robot as R
    kanal = R.KANALLAR[plan.get("kanal", "finans")]
    plan["kanal_ad"] = kanal["ad"]
    plan["_ses_filtresi"] = bool(kanal.get("ses_filtresi"))
    os.makedirs(CIKTI, exist_ok=True)
    os.makedirs(GECICI, exist_ok=True)
    ses, kelimeler, sahne_baslari, ses_bitis = ses_hazirla(plan, kanal, a.sahte)
    plan["_ses_bitis"] = ses_bitis
    toplam = ses_bitis + plan.get("outro_sn", 8)
    mesaj(f"konusma {ses_bitis:.1f} sn, toplam {toplam:.1f} sn, {len(kelimeler)} kelime")
    cizelge, uyarilar = zaman_cizelgesi(plan, kelimeler, sahne_baslari, ses_bitis, toplam)
    for u in uyarilar:
        mesaj("UYARI: " + u)
    # abone animasyonlari: ilk ~1 dk sonrasi + sondaki cumle
    ab = [60.0] if (plan.get("abone", True) and plan.get("abone_ilk", True)) else []
    son_ab = an_bul(kelimeler, plan.get("abone_ifadesi", "MGO Finans’a abone"), 0.0) if plan.get("abone", True) else None
    if son_ab:
        ab.append(son_ab)
    plan["abone_zamanlari"] = ab
    ids = plan["id"]
    hv_kayit = []
    planla_gorseller(plan, cizelge, a.sahte, hv_kayit)
    with open(os.path.join(CIKTI, f"uzun_{ids}_plan.json"), "w", encoding="utf-8") as f:
        json.dump({"toplam": toplam, "ses_bitis": ses_bitis, "klipler": hv_kayit,
                   "plan": [{"bas": round(c["bas"], 2), "bit": round(c["bit"], 2), "sahne": c["sahne"] + 1,
                             "g": c["spec"].get("g"), "hv": c["spec"].get("hv"), "klip": os.path.basename(c["klip"]) if c["klip"] else None,
                             "graf": (c["graf"] or {}).get("tip")} for c in cizelge],
                   "uyarilar": uyarilar}, f, ensure_ascii=False, indent=1)
    cikis = os.path.join(CIKTI, f"uzun_{ids}.mp4")
    kareler = render(plan, kelimeler, cizelge, ses, toplam, sahne_baslari, cikis, a.bas, a.sn)
    if not a.sahte and a.sn is None:
        sorunlar, sure = kalite_kontrol(cikis, toplam)
        mesaj("KALITE: " + (" | ".join(sorunlar) or "sorun yok") + f"  (sure {sure:.1f} sn)")
        for i, oran in enumerate([0.03, 0.08, 0.14, 0.2, 0.26, 0.32, 0.38, 0.44, 0.5, 0.56, 0.62, 0.68, 0.74, 0.8, 0.86, 0.92, 0.985]):
            subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-ss", f"{sure * oran:.2f}", "-i", cikis, "-frames:v", "1",
                            "-vf", "scale=480:-1", os.path.join(CIKTI, f"uzun_{ids}_k{i:02d}.jpg")])
        # sesli kisim sadece konusma: anlatici hizi
        kel = len(kelimeler)
        mesaj(f"anlatim hizi: {kel / ses_bitis * 60:.0f} kelime/dk")
        # basliga/aciklamaya yardimci dosya
        with open(os.path.join(CIKTI, f"uzun_{ids}_youtube.json"), "w", encoding="utf-8") as f:
            aciklama = plan.get("aciklama") or ""
            bolumler = []
            for si, sh in enumerate(plan["sahneler"]):
                b = sahne_baslari[si] if si < len(sahne_baslari) else None
                if b is None or not (sh.get("bolum") or sh.get("etiket")):
                    continue
                ad = sh.get("bolum") or sh["etiket"]
                dk, sn = divmod(int(0 if si == 0 else b), 60)
                bolumler.append(f"{dk}:{sn:02d} {ad}")
            if len(bolumler) >= 3:
                aciklama = re.sub(r"Bölümler:\n0:00 Açılış", "Bölümler:\n" + "\n".join(bolumler), aciklama)
            json.dump({"baslik": plan.get("baslik"), "aciklama": aciklama, "etiketler": plan.get("etiketler"),
                       "yorum": plan.get("yorum"), "sure": round(toplam, 1)},
                      f, ensure_ascii=False, indent=1)
    mesaj("BITTI: " + cikis)


if __name__ == "__main__":
    ana()
