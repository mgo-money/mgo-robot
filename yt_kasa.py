"""YouTube izin dosyalarini sifreli olarak depoda saklar (GitHub gizli kasasina gerek kalmaz).
PC'de:     python yt_kasa.py sifrele   -> yt_money.enc, yt_finans.enc
GitHub'da: python yt_kasa.py coz       -> youtube_izin_<kanal>.json (varsa eskisinin yerine)
Sifre anahtari ElevenLabs anahtarindan turetilir (anahtar.txt); sadece standart Python kullanir."""
import base64
import hashlib
import hmac
import os
import secrets
import sys

KLASOR = os.path.dirname(os.path.abspath(__file__))
KANALLAR = ("money", "finans")


def _anahtar():
    with open(os.path.join(KLASOR, "anahtar.txt"), encoding="utf-8-sig") as f:
        return hashlib.sha256((f.read().strip() + "|mgo-yt").encode()).digest()


def _akis(anahtar, nonce, uzunluk):
    cikti = b""
    sayac = 0
    while len(cikti) < uzunluk:
        cikti += hashlib.sha256(anahtar + nonce + sayac.to_bytes(8, "big")).digest()
        sayac += 1
    return cikti[:uzunluk]


def sifrele_veri(veri):
    k = _anahtar()
    nonce = secrets.token_bytes(16)
    govde = bytes(a ^ b for a, b in zip(veri, _akis(k, nonce, len(veri))))
    etiket = hmac.new(k, nonce + govde, hashlib.sha256).digest()
    return base64.b64encode(nonce + etiket + govde)


def coz_veri(paket):
    k = _anahtar()
    ham = base64.b64decode(paket)
    nonce, etiket, govde = ham[:16], ham[16:48], ham[48:]
    if not hmac.compare_digest(etiket, hmac.new(k, nonce + govde, hashlib.sha256).digest()):
        raise ValueError("sifreli dosya bozuk ya da anahtar farkli")
    return bytes(a ^ b for a, b in zip(govde, _akis(k, nonce, len(govde))))


def sifrele():
    for kanal in KANALLAR:
        js = os.path.join(KLASOR, f"youtube_izin_{kanal}.json")
        if not os.path.exists(js):
            print(f">> {kanal}: izin dosyasi yok")
            continue
        with open(js, "rb") as f:
            veri = f.read()
        with open(os.path.join(KLASOR, f"yt_{kanal}.enc"), "wb") as f:
            f.write(sifrele_veri(veri))
        print(f">> {kanal}: yt_{kanal}.enc hazir")


def coz():
    for kanal in KANALLAR:
        enc = os.path.join(KLASOR, f"yt_{kanal}.enc")
        if not os.path.exists(enc):
            continue
        try:
            with open(enc, "rb") as f:
                veri = coz_veri(f.read())
            with open(os.path.join(KLASOR, f"youtube_izin_{kanal}.json"), "wb") as f:
                f.write(veri)
            print(f">> {kanal}: YouTube izni sifreli dosyadan yuklendi")
        except Exception as e:
            print(f"::notice::>> {kanal}: sifreli YouTube izni okunamadi, eski izin kullaniliyor: {e}")


if __name__ == "__main__":
    {"sifrele": sifrele, "coz": coz}[sys.argv[1] if len(sys.argv) > 1 else "coz"]()
