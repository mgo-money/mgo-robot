# Hareketli, telifsiz muzik: kodla uretilir (kick, hi-hat, klap, bas, arp). Lisans sorunu yok.
import wave
import numpy as np

SR = 44100


def _env(n, ac=0.002, tau=0.15):
    t = np.arange(n) / SR
    return np.minimum(1, t / ac) * np.exp(-t / tau)


def muzik_uret(yol, saniye=70, bpm=116, tohum=3):
    rng = np.random.default_rng(tohum)
    n = int(saniye * SR)
    mix = np.zeros(n)
    beat = 60 / bpm
    adim = beat / 4                                     # 16'lik
    # Am - F - C - G (her akor 1 olcu = 4 vurus)
    akorlar = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def ekle(ses, bas, gain):
        i = int(bas * SR)
        if i >= n:
            return
        j = min(n, i + len(ses))
        mix[i:j] += gain * ses[:j - i]

    toplam_adim = int(saniye / adim)
    for k in range(toplam_adim):
        t0 = k * adim
        olcu = (k // 16) % 4
        ad = k % 16
        kok, uclu = akorlar[olcu]
        # kick: her vurus
        if ad % 4 == 0:
            m = int(0.28 * SR)
            tt = np.arange(m) / SR
            f = 45 + 90 * np.exp(-tt * 28)
            kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(m, 0.001, 0.11)
            ekle(kick, t0, 1.0)
        # klap: 2. ve 4. vurus
        if ad in (4, 12):
            m = int(0.16 * SR)
            g = rng.standard_normal(m)
            g = g - np.convolve(g, np.ones(8) / 8, "same")        # yuksek frekans
            ekle(g * _env(m, 0.001, 0.05), t0, 0.35)
        # hi-hat: sekizlik aralar + 16'lik hafif
        if ad % 4 == 2:
            m = int(0.07 * SR)
            g = rng.standard_normal(m)
            g = g - np.convolve(g, np.ones(4) / 4, "same")
            ekle(g * _env(m, 0.001, 0.025), t0, 0.28)
        elif ad % 2 == 1:
            m = int(0.04 * SR)
            g = rng.standard_normal(m)
            g = g - np.convolve(g, np.ones(4) / 4, "same")
            ekle(g * _env(m, 0.001, 0.015), t0, 0.1)
        # bas: sekizlik, kick'in arasinda
        if ad % 4 == 2 or ad in (0, 8):
            m = int(adim * 2 * SR)
            tt = np.array(np.arange(m)) / SR
            f = hz(kok - 12)
            b = (2 * ((tt * f) % 1) - 1) * 0.6 + np.sin(2 * np.pi * f * tt) * 0.6
            b = np.convolve(b, np.ones(10) / 10, "same")               # yumusat (low-pass)
            ekle(b * _env(m, 0.004, 0.18), t0, 0.55)
        # arp: 16'lik akor tonlari (pluck)
        nota = uclu[[0, 1, 2, 1][ad % 4]] + (12 if (ad // 4) % 2 else 0)
        m = int(0.22 * SR)
        tt = np.arange(m) / SR
        f = hz(nota + 12)
        p = (np.sign(np.sin(2 * np.pi * f * tt)) * 0.35 + np.sin(2 * np.pi * f * tt) * 0.65)
        p = np.convolve(p, np.ones(5) / 5, "same")
        ekle(p * _env(m, 0.002, 0.07), t0, 0.22)
        # pad: her olcu basinda uzun akor
        if ad == 0:
            m = int(4 * beat * SR)
            tt = np.arange(m) / SR
            pad = sum(np.sin(2 * np.pi * hz(x) * tt) for x in uclu) / 3
            zarf = np.minimum(1, tt / 0.2) * np.minimum(1, (m / SR - tt) / 0.3)
            ekle(pad * zarf, t0, 0.18)
    mix = np.tanh(mix * 1.2)
    mix = mix / np.max(np.abs(mix)) * 0.9
    st = np.stack([mix, mix], axis=1)
    with wave.open(yol, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())
    return yol


if __name__ == "__main__":
    import sys
    muzik_uret(sys.argv[1] if len(sys.argv) > 1 else "muzik.wav", 20)


def trap_uret(yol, saniye=70, bpm=140, tohum=5):
    """Hareketli trap/hip-hop beat'i: 808 bas, tok klap, hizli hi-hat, zil gibi melodi. Kodla uretilir, telifsizdir."""
    rng = np.random.default_rng(tohum)
    n = int(saniye * SR)
    mix = np.zeros(n)
    adim = 60 / bpm / 4
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    # Am - F - G - Em (kok notalar, 808 icin dusuk oktav)
    koklar = [33, 29, 31, 28]
    akor = [[69, 72, 76], [65, 69, 72], [67, 71, 74], [64, 67, 71]]
    nota_dizi = [0, 2, 1, 2, 0, 1, 2, 1]

    def ekle(ses, bas, gain):
        i = int(bas * SR)
        if i >= n:
            return
        j = min(n, i + len(ses))
        mix[i:j] += gain * ses[:j - i]

    def gurultu(m, kalin):
        g = rng.standard_normal(m)
        return g - np.convolve(g, np.ones(kalin) / kalin, "same")

    for k in range(int(saniye / adim)):
        t0 = k * adim
        bar = (k // 16) % 4
        ad = k % 16
        # 808: kick ile birlikte, akorun kokunu calar
        if ad in (0, 3, 7, 10, 14) and not (ad == 14 and bar % 2 == 0):
            m = int((adim * 3.2 if ad in (0, 7) else adim * 2) * SR)
            tt = np.arange(m) / SR
            f0 = hz(koklar[bar])
            f = f0 * (1 + 1.6 * np.exp(-tt * 30))
            s = np.sin(2 * np.pi * np.cumsum(f) / SR)
            s = np.tanh(s * 1.8)
            ekle(s * _env(m, 0.002, 0.35), t0, 0.95 if ad == 0 else 0.7)
        # klap + snare: yarim tempo, 9. adim
        if ad == 8:
            m = int(0.2 * SR)
            klap = gurultu(m, 6) * _env(m, 0.001, 0.07)
            tt = np.arange(m) / SR
            govde = np.sin(2 * np.pi * (190 - 60 * tt * 5) * tt) * _env(m, 0.001, 0.05)
            ekle(klap * 0.8 + govde * 0.4, t0, 0.8)
            ekle(klap * 0.4, t0 + 0.012, 0.4)
        # hi-hat: 16'lik, bazi adimlarda 32'lik roll
        vel = 0.22 if ad % 2 == 0 else 0.13
        m = int(0.045 * SR)
        ekle(gurultu(m, 3) * _env(m, 0.0005, 0.014), t0, vel)
        if ad in (6, 15) or (ad == 11 and bar % 2 == 1):
            ekle(gurultu(m, 3) * _env(m, 0.0005, 0.012), t0 + adim / 2, 0.14)
        if ad == 13 and bar == 3:
            for q in range(4):
                ekle(gurultu(m, 3) * _env(m, 0.0005, 0.01), t0 + q * adim / 4, 0.16)
        # melodi: zil/pluck, 8'lik
        if ad % 2 == 0:
            nota = akor[bar][nota_dizi[(k // 2) % 8] % 3] + (12 if (k // 16) % 2 else 0)
            m = int(0.38 * SR)
            tt = np.arange(m) / SR
            f = hz(nota)
            s = np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * 2 * f * tt) + 0.25 * np.sin(2 * np.pi * 3.01 * f * tt)
            p = s * _env(m, 0.002, 0.16)
            ekle(p, t0, 0.2)
            ekle(p, t0 + adim * 3, 0.08)       # yankı
        # karanlik pad
        if ad == 0:
            m = int(adim * 16 * SR)
            tt = np.arange(m) / SR
            pad = sum(np.sin(2 * np.pi * hz(x - 12) * tt) for x in akor[bar]) / 3
            zarf = np.minimum(1, tt / 0.3) * np.minimum(1, (m / SR - tt) / 0.3)
            ekle(pad * zarf, t0, 0.14)
    mix = np.tanh(mix * 1.3)
    mix = mix / np.max(np.abs(mix)) * 0.9
    st = np.stack([mix, mix], axis=1)
    with wave.open(yol, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())
    return yol
