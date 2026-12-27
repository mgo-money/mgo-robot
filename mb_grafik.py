"""Mert Basaran altin Short'u: gercek veriden grafikler. Taban grafik + sirayla acilan katmanlar (ozel/mb_*)."""
import json, os, subprocess
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as mdates
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont

K = os.path.dirname(os.path.abspath(__file__))
fm.fontManager.addfont(os.path.join(K, "fontlar", "Anton-Regular.ttf"))
W, H = 1080, 1920
BG = (9, 17, 38); ALTIN = (227, 179, 65); KREM = (244, 241, 232); SOLUK = (150, 160, 175)
YESIL = (64, 201, 120); KIRMIZI = (226, 72, 61); TUR = (255, 170, 40)
AX = (0.125, 0.30, 0.83, 0.455)                       # sol, alt, genislik, yukseklik (figur orani)

d = json.load(open(os.path.join(K, "mb/altin_uzun.json")))
o = pd.Series(d["ons"]); k = pd.Series(d["kur"]); o.index = pd.to_datetime(o.index); k.index = pd.to_datetime(k.index)
df = pd.concat([o, k], axis=1, keys=["ons", "kur"], sort=True).ffill().dropna()
df["gram"] = df.ons * df.kur / 31.1035


def anton(b): return ImageFont.truetype(os.path.join(K, "fontlar", "Anton-Regular.ttf"), b)


class Grafik:
    def __init__(s, ad, seri, xlim, ylim, baslik, alt, yfmt, xfmt="%Y", xlocator=None, ytick=None, log=False):
        s.log = log; s.ad, s.xlim, s.ylim = ad, (mdates.date2num(pd.Timestamp(xlim[0])), mdates.date2num(pd.Timestamp(xlim[1]))), ylim
        fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=[c / 255 for c in BG])
        ax = fig.add_axes(AX, facecolor=[14 / 255, 27 / 255, 58 / 255])
        for sp in ax.spines.values(): sp.set_color([70 / 255, 88 / 255, 130 / 255])
        ax.set_xlim(*s.xlim); ax.set_ylim(*ylim)
        if log: ax.set_yscale('log'); ax.set_ylim(*ylim); ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        ax.plot(mdates.date2num(seri.index.to_pydatetime()), seri.values, color=[c / 255 for c in ALTIN], lw=3.6, solid_capstyle="round")
        ax.grid(color=[1, 1, 1, 0.07], lw=1)
        ax.xaxis.set_major_formatter(mdates.DateFormatter(xfmt))
        if xlocator: ax.xaxis.set_major_locator(xlocator)
        if ytick is not None: ax.set_yticks(ytick)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(yfmt))
        ax.tick_params(colors=[c / 255 for c in SOLUK], labelsize=19, length=0, pad=8)
        for lb in ax.get_xticklabels() + ax.get_yticklabels(): lb.set_fontfamily("DejaVu Sans")
        fig.text(0.5, 0.842, baslik, ha="center", va="center", color=[c / 255 for c in KREM], fontsize=50, fontfamily="Anton", linespacing=0.95)
        fig.text(0.5, 0.783, alt, ha="center", va="center", color=[c / 255 for c in ALTIN], fontsize=24, fontfamily="Anton")
        fig.savefig(os.path.join(K, f"ozel/mb_{ad}_taban.png"), facecolor=fig.get_facecolor())
        plt.close(fig)
        s.n = 0

    def px(s, x, y):                                    # veri -> piksel
        xi = mdates.date2num(pd.Timestamp(x)) if not isinstance(x, (int, float)) else x
        l, b, w, h = AX
        X = l * W + (xi - s.xlim[0]) / (s.xlim[1] - s.xlim[0]) * w * W
        fr = (np.log10(y) - np.log10(s.ylim[0])) / (np.log10(s.ylim[1]) - np.log10(s.ylim[0])) if s.log else (y - s.ylim[0]) / (s.ylim[1] - s.ylim[0])
        Y = H - (b * H + fr * h * H)
        return X, Y

    def katman(s):
        s.n += 1; s.im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); return s

    def _p(s, p): return (p[0] * 2, p[1] * 2)

    def cizgi(s, x0, x1, y, renk, kalin=5, kesik=False):
        a, b = s.px(x0, y), s.px(x1, y)
        if not kesik: s.d.line([s._p(a), s._p(b)], fill=renk + (255,), width=kalin * 2)
        else:
            x = a[0]
            while x < b[0]:
                s.d.line([s._p((x, a[1])), s._p((min(x + 26, b[0]), a[1]))], fill=renk + (255,), width=kalin * 2); x += 44
        return a, b

    def bant(s, x0, x1, y0, y1, renk, alfa=70):
        a, b = s.px(x0, y1), s.px(x1, y0)
        s.d.rectangle([s._p(a), s._p(b)], fill=renk + (alfa,))
        s.d.line([s._p(a), s._p((b[0], a[1]))], fill=renk + (255,), width=4); s.d.line([s._p((a[0], b[1])), s._p(b)], fill=renk + (255,), width=4)

    def dikbant(s, x0, x1, renk, alfa=45):
        a, b = s.px(x0, s.ylim[1]), s.px(x1, s.ylim[0])
        s.d.rectangle([s._p(a), s._p(b)], fill=renk + (alfa,))

    def etiket(s, xy, metin, renk, boyut=44, hiza="lm", zemin=True):
        f = anton(int(boyut * 2.5)); x, y = s._p(xy)
        bb = s.d.textbbox((x, y), metin, font=f, anchor=hiza)
        if zemin: s.d.rounded_rectangle((bb[0] - 18, bb[1] - 12, bb[2] + 18, bb[3] + 16), radius=22, fill=(9, 17, 38, 235), outline=renk + (255,), width=4)
        s.d.text((x, y), metin, font=f, fill=renk + (255,), anchor=hiza)

    def ok(s, p0, p1, renk, kalin=9):
        (x0, y0), (x1, y1) = s._p(p0), s._p(p1)
        s.d.line([(x0, y0), (x1, y1)], fill=renk + (255,), width=kalin * 2)
        ang = np.arctan2(y1 - y0, x1 - x0); L = 56
        for sg in (-1, 1):
            s.d.line([(x1, y1), (x1 - L * np.cos(ang + sg * 0.5), y1 - L * np.sin(ang + sg * 0.5))], fill=renk + (255,), width=kalin * 2)

    def nokta(s, x, y, renk, r=9):
        X, Y = s._p(s.px(x, y)); s.d.ellipse((X - r * 2, Y - r * 2, X + r * 2, Y + r * 2), fill=renk + (255,), outline=(255, 255, 255, 255), width=3)

    def kaydet(s, ad):
        s.im.resize((W, H), Image.LANCZOS).save(os.path.join(K, f"ozel/mb_{s.ad}_{ad}.png"))


def statik_mp4(ad, sure=45):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", os.path.join(K, f"ozel/mb_{ad}_taban.png"), "-t", str(sure), "-r", "30",
                    "-vf", "eq=brightness=0.10:saturation=1.18:contrast=1.04", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(K, f"ozel/mb_{ad}.mp4")], check=True)


bin_ = lambda v, p=None: f"{int(v):,}".replace(",", ".")
HAF = df.ons.resample("W").last()
sonuc = {}

# ---------------- C1: tarihsel dususler (ons, haftalik)
dususler = [("2015-01-25", "2015-11-29"), ("2016-07-10", "2016-12-25"), ("2020-08-09", "2021-03-07"), ("2022-03-13", "2022-10-30")]
c1 = Grafik("c1", HAF["2015-01":], ("2015-01-01", "2027-03-31"), (900, 6200), "ALTIN DÜŞTÜKTEN\nSONRA NE OLDU?", "ONS ALTIN · HAFTALIK · ABD DOLARI · LOG ÖLÇEK", bin_, ytick=[1000, 1500, 2000, 3000, 4000, 5000],
            xlocator=mdates.YearLocator(2), log=True)
sonuc["c1"] = []
for pk, lo in dususler:
    v0 = df.ons[:lo].iloc[-1]; v1 = df.ons[:pd.Timestamp(lo) + pd.Timedelta(days=365)].iloc[-1]; pct = round((v1 / v0 - 1) * 100); dr = round((v0 / df.ons[:pk].iloc[-1] - 1) * 100)
    sonuc["c1"].append((pk, lo, dr, pct))
    n_ = len(sonuc["c1"])
    L = c1.katman(); L.dikbant(pk, lo, KIRMIZI, 60)
    L.etiket((L.px(lo, 900)[0] + [-30, 40, 0, 0][n_ - 1], L.px(lo, 900)[1] - 70), f"{dr}%", KIRMIZI, 40, "mm"); L.kaydet(f"b{n_}")
    L = c1.katman()
    a = L.px(lo, v0); b = L.px(pd.Timestamp(lo) + pd.Timedelta(days=365), v1)
    L.ok((a[0], a[1] - 6), (b[0], b[1] + 8), YESIL)
    ox, oy = [(-40, -130), (70, -60), (0, -70), (40, -70)][n_ - 1]
    L.etiket((min(b[0] + ox, 990), b[1] + oy), f"+%{pct}", YESIL, 50, "mm"); L.kaydet(f"o{n_}")
L = c1.katman(); pk = df.ons.idxmax(); lo = df.ons["2026-01-29":].idxmin()
L.dikbant(pk, lo, KIRMIZI, 75); a = L.px(lo, df.ons[lo]); L.nokta(lo, df.ons[lo], KIRMIZI, 11)
dd = round((df.ons[lo] / df.ons[pk] - 1) * 100); sonuc["c1_simdi"] = (str(pk.date()), float(df.ons[pk]), str(lo.date()), float(df.ons[lo]), dd)
L.etiket(L.px("2018-06-01", 4600), f"ŞİMDİKİ DÜŞÜŞ %{abs(dd)}", KIRMIZI, 52, "mm"); L.kaydet("k5")
L = c1.katman(); L.etiket(L.px("2019-03-01", 3000), "BU YÖNÜYLE HAKLI", YESIL, 50, "mm"); L.kaydet("k6")
statik_mp4("c1")

# ---------------- C2: gram altin TL (2026)
g26 = df.gram["2026-01-01":]
c2 = Grafik("c2", g26, ("2026-01-01", "2026-12-31"), (5000, 7800), "GRAM ALTIN\n6.000 TL'YE TUTUNUYOR MU?", "GRAM ALTIN · GÜNLÜK · TL (HESAPLANAN)", bin_, xfmt="%b", xlocator=mdates.MonthLocator(interval=2), ytick=[5500, 6000, 6500, 7000, 7500])
L = c2.katman(); L.cizgi("2026-01-01", "2026-12-31", 6000, (255, 255, 255), 5, True); L.etiket((c2.px("2026-01-08", 6000)[0], c2.px("2026-01-08", 6000)[1] + 54), "6.000 TL", KREM, 44, "lm"); L.kaydet("k1")
alti = g26[g26 < 6000]; sonuc["c2_alti"] = (int(len(alti)), int(len(g26)))
L = c2.katman()
for t, v in alti.items(): L.nokta(t, v, KIRMIZI, 8)
L.etiket(c2.px("2026-03-02", 5230), f"{len(alti)} GÜN ALTINA İNDİ", KIRMIZI, 42, "mm"); L.kaydet("k2")
mn = g26.min(); mnd = g26.idxmin(); sonuc["c2_min"] = (float(mn), str(mnd.date()))
L = c2.katman(); L.bant("2026-01-01", "2026-12-31", 5650, 5800, YESIL, 85); L.etiket((c2.px("2026-01-20", 5725)[0], c2.px("2026-01-20", 5725)[1] + 50), "DESTEK ~5.700", YESIL, 40, "lm"); L.nokta(mnd, mn, YESIL, 10); L.kaydet("k3")
L = c2.katman(); L.bant("2026-01-01", "2026-12-31", 6240, 6320, KIRMIZI, 80); L.etiket((c2.px("2026-04-10", 6280)[0], c2.px("2026-04-10", 6280)[1] + 46), "DİRENÇ ~6.250-6.300", KIRMIZI, 38, "lm"); L.kaydet("k4")
L = c2.katman(); L.bant("2026-01-01", "2026-12-31", 6600, 6700, KIRMIZI, 70); L.etiket((c2.px("2026-04-25", 6650)[0], c2.px("2026-04-25", 6650)[1] - 50), "DİRENÇ ~6.600-6.700", KIRMIZI, 38, "lm")
pk2 = g26.idxmax(); L.cizgi("2026-01-01", "2026-12-31", float(g26.max()), TUR, 4, True); L.nokta(pk2, g26.max(), TUR, 10)
L.etiket((c2.px("2026-05-20", g26.max())[0], c2.px("2026-05-20", g26.max())[1] - 52), f"ZİRVE {bin_(g26.max())}", TUR, 38, "lm"); L.kaydet("k5")
L = c2.katman(); L.etiket(c2.px("2026-09-22", 5230), "ZEMİN DEĞİL, BÖLGE", TUR, 44, "mm"); L.kaydet("k6")
statik_mp4("c2")

# ---------------- C3: ons son 18 ay
o18 = df.ons["2025-06-01":]
c3 = Grafik("c3", o18, ("2025-06-01", "2026-12-31"), (3000, 5700), "ONS ALTIN\nNEREDE DURUYOR?", "ONS ALTIN · GÜNLÜK · ABD DOLARI", bin_, xfmt="%b %y", xlocator=mdates.MonthLocator(interval=3), ytick=[3000, 3500, 4000, 4500, 5000, 5500])
pk3 = o18.idxmax(); lo3 = o18["2026-01-29":].idxmin()
L = c3.katman(); L.nokta(pk3, o18.max(), TUR, 11); a = c3.px(pk3, o18.max()); L.etiket((a[0] - 14, a[1] - 6), f"ZİRVE {bin_(o18.max())} $", TUR, 40, "rm")
L.nokta(lo3, o18[lo3], KIRMIZI, 11); b = c3.px(lo3, o18[lo3]); L.etiket((b[0] - 30, b[1] - 10), f"DİP {bin_(o18[lo3])} $", KIRMIZI, 40, "rm"); L.kaydet("k1")
L = c3.katman(); L.cizgi("2025-06-01", "2026-12-31", 3500, YESIL, 6); L.etiket((c3.px("2025-06-10", 3500)[0], c3.px("2025-06-10", 3500)[1] + 52), "DESTEK 3.500", YESIL, 40, "lm")
L.cizgi("2025-06-01", "2026-12-31", 3300, YESIL, 4, True); L.etiket((c3.px("2025-06-10", 3300)[0], c3.px("2025-06-10", 3300)[1] + 52), "ALT DESTEK 3.300", YESIL, 36, "lm"); L.kaydet("k2")
L = c3.katman(); L.bant("2025-06-01", "2026-12-31", 4000, 4100, KIRMIZI, 85); L.etiket((c3.px("2025-06-10", 4050)[0], c3.px("2025-06-10", 4050)[1] - 50), "DİRENÇ 4.000-4.100", KIRMIZI, 38, "lm"); L.kaydet("k3")
L = c3.katman(); L.bant("2025-06-01", "2026-12-31", 4500, 4700, KIRMIZI, 70); L.etiket((c3.px("2025-06-10", 4600)[0], c3.px("2025-06-10", 4600)[1] - 50), "DİRENÇ 4.500-4.700", KIRMIZI, 38, "lm"); L.kaydet("k4")
statik_mp4("c3")

# ---------------- C4: 2027 ihtimalleri (son 9 ay + bos gelecek)
o9 = df.ons["2026-04-01":]
c4 = Grafik("c4", o9, ("2026-04-01", "2027-12-31"), (3000, 5000), "2027'DE\nALTIN NE YAPAR?", "ONS ALTIN · ABD DOLARI · İHTİMALLER", bin_, xfmt="%b %y", xlocator=mdates.MonthLocator(interval=3), ytick=[3000, 3500, 4000, 4500, 5000])
su = c4.px(o9.index[-1], o9.iloc[-1])
L = c4.katman(); L.ok(su, c4.px("2027-09-15", 4600), YESIL); L.bant("2027-06-15", "2027-12-31", 4500, 4700, YESIL, 70)
L.etiket((c4.px("2027-02-01", 4350)[0], c4.px("2027-02-01", 4350)[1]), "4.100 ÜSTÜ KALICI:\n4.500-4.700", YESIL, 36, "mm"); L.kaydet("k1")
L = c4.katman(); L.bant("2027-01-01", "2027-12-31", 3500, 4100, ALTIN, 60); L.ok(su, c4.px("2027-01-01", 3800), ALTIN)
L.etiket((c4.px("2027-07-01", 3800)[0], c4.px("2027-07-01", 3800)[1]), "YATAY: 3.500-4.100", ALTIN, 38, "mm"); L.kaydet("k2")
L = c4.katman(); L.ok(su, c4.px("2027-09-15", 3300), KIRMIZI); L.etiket((c4.px("2027-06-01", 3220)[0], c4.px("2027-06-01", 3220)[1]), "3.500 ALTI: 3.300", KIRMIZI, 38, "mm"); L.kaydet("k3")
statik_mp4("c4")
json.dump(sonuc, open(os.path.join(K, "mb/sonuc.json"), "w"), ensure_ascii=False, indent=1, default=str)
print(json.dumps(sonuc, ensure_ascii=False, default=str))
