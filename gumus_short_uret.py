import sys, subprocess, datetime as dt
sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, imageio_ffmpeg
import gumus_grafik as G
FF = imageio_ffmpeg.get_ffmpeg_exe()
s = G.veri(); n = len(s)
def fr(d): return min(range(n), key=lambda q: abs((s[q][0]-d).days))/(n-1)
FZ, FS = fr(dt.date(2026,1,26)), fr(dt.date(2026,2,3))
bg = Image.open("ozel/gumus_kulce1.jpg").convert("RGB")
o = max(1080/bg.width, 1920/bg.height); bg = bg.resize((int(bg.width*o)+1, int(bg.height*o)+1))
bg = bg.crop(((bg.width-1080)//2, (bg.height-1920)//2, (bg.width-1080)//2+1080, (bg.height-1920)//2+1920)).filter(ImageFilter.GaussianBlur(18))
bg = Image.blend(bg, Image.new("RGB", (1080,1920), (6,10,22)), 0.38)
def dikey(spec, tl):
    f = G.kare(spec, tl).crop((90,170,830,830)).resize((1080,963), Image.LANCZOS)
    from PIL import ImageEnhance
    f = ImageEnhance.Brightness(f).enhance(1.9)
    c = bg.copy(); c.paste(f, (0, 560)); return c
def video(ad, spec, sure=14, fps=30):
    p = subprocess.Popen([FF,"-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r",str(fps),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast","-crf","20",f"ozel/gumus_short/{ad}.mp4"],stdin=subprocess.PIPE)
    for i in range(int(sure*fps)):
        p.stdin.write(np.asarray(dikey(spec, i/fps)).tobytes())
    p.stdin.close(); p.wait()
video("g_zirve", {"arka":"kulce1","ciz":[0,fr(dt.date(2026,1,29))],"goster":[],"yeni":[["zirve",4.0]]})
video("g_cokus", {"arka":"kulce1","ciz":[0,FS],"goster":["zirve"],"yeni":[["cokus",3.6]]})
