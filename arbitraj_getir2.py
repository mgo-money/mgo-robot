import os, requests, io, subprocess, imageio_ffmpeg
from PIL import Image, ImageDraw
FF = imageio_ffmpeg.get_ffmpeg_exe()
o = "ozel/arbitraj"; a = o + "/aday"
for n, dosya in [("dubai_5783557", "dubai_hava1"), ("dubai_4044183", "dubai_hava2"), ("taki_3611277", "taki_yuzuk"), ("taki_665722", "taki_zincir"), ("taki_7403551", "taki_kolye")]:
    u = open(f"{a}/{n}.url").read().strip()
    Image.open(io.BytesIO(requests.get(u, timeout=60).content)).convert("RGB").save(f"{o}/{dosya}.jpg", quality=93)
rows = [l.split("\t") for l in open(a + "/videolar.tsv").read().splitlines()]
seen, tiles = set(), []
for vid, q, dur, url, page in rows:
    if vid in seen or int(dur) > 40: continue
    seen.add(vid)
    if len(seen) > 14: break
    p = f"{a}/v_{vid}.mp4"
    open(p, "wb").write(requests.get(url, timeout=120).content)
    subprocess.run([FF, "-y", "-loglevel", "error", "-ss", "2", "-i", p, "-frames:v", "1", "-vf", "scale=360:-1", f"/tmp/f_{vid}.png"])
    try: tiles.append((vid, dur, Image.open(f"/tmp/f_{vid}.png")))
    except Exception: pass
sh = Image.new("RGB", (360 * 5, 340 * ((len(tiles) + 4) // 5)), (20, 20, 20)); d = ImageDraw.Draw(sh)
for i, (v, du, im) in enumerate(tiles):
    x, y = (i % 5) * 360, (i // 5) * 340; sh.paste(im, (x, y)); d.text((x + 4, y + 322), f"{v} {du}s", fill=(255, 255, 255))
sh.save(a + "/sheet_video.jpg", quality=80)
