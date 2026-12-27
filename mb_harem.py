"""Harem ekrani: tam ekran -> satira yaklasma (onceden cizilmis mp4). Sari kalem FX ile konusmaya bagli cizilir."""
import cv2, numpy as np, subprocess, os
K = os.path.dirname(os.path.abspath(__file__))
src = cv2.imread(os.path.join(K, "ozel/mb_harem.jpg")); H0, W0 = src.shape[:2]       # 1320x2263
FULL = (24, 0, 1272, 2263)                                                           # 9:16 kapsayan pencere (x0,y0,w,h)


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def yap(ad, cy, z=1.7, sure=25.0, fps=30):
    w = 1272 / z; h = 2263 / z
    x1 = W0 - w; y1 = min(max(cy - h / 2, 0), H0 - h)                                # saga dayali (degerler sagda)
    hedef = (x1, y1, w, h)
    cikis = os.path.join(K, f"ozel/mb_{ad}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", cikis], stdin=subprocess.PIPE)
    for i in range(int(sure * fps)):
        t = i / fps; g = ease((t - 0.45) / 0.95)
        x0, y0, ww, hh = [FULL[j] + (hedef[j] - FULL[j]) * g for j in range(4)]
        M = np.float32([[1080 / ww, 0, -x0 * 1080 / ww], [0, 1920 / hh, -y0 * 1920 / hh]])
        p.stdin.write(cv2.warpAffine(src, M, (1080, 1920), flags=cv2.INTER_CUBIC).tobytes())
    p.stdin.close(); p.wait()
    # kutu koordinatlari (cikis pikseli) yazdir
    for ad2, (a, b, c, d) in {"alis": ACIK[ad][0], "satis": ACIK[ad][1]}.items():
        print(ad, ad2, [round((a - x1) / w * 1080 - 12), round((b - y1) / h * 1920 - 8), round((c - x1) / w * 1080 + 12), round((d - y1) / h * 1920 + 8)])


ACIK = {"hgram": [(648, 1398, 880, 1458), (1015, 1398, 1247, 1458)], "hons": [(680, 660, 882, 722), (1048, 660, 1247, 722)]}
yap("hgram", 1427); yap("hons", 692)
