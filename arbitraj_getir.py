import os, sys, requests, io
from PIL import Image, ImageDraw
import robot as R
key = R.pixabay_anahtari() or os.environ.get("PIXABAY_API_KEY")
out = "ozel/arbitraj/aday"; os.makedirs(out, exist_ok=True)
Q = {"dubai": ["dubai aerial", "dubai skyline aerial view", "dubai drone"],
     "taki": ["gold jewelry", "gold necklace", "gold bracelet jewellery"],
     "klip": ["gold bars", "gold bullion", "gold coins"]}
for ad, qs in Q.items():
    tiles = []
    for q in qs:
        for h in R._pixabay_ara("foto", q, key)[:6]:
            try:
                r = requests.get(h["webformatURL"], timeout=30); im = Image.open(io.BytesIO(r.content)).convert("RGB")
                im.thumbnail((360, 360)); n = f"{ad}_{h['id']}"
                open(f"{out}/{n}.url", "w").write(h.get("largeImageURL", ""))
                tiles.append((n, im))
            except Exception as e: print(e)
    sheet = Image.new("RGB", (360 * 6, 380 * ((len(tiles) + 5) // 6)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
    for i, (n, im) in enumerate(tiles):
        x, y = (i % 6) * 360, (i // 6) * 380; sheet.paste(im, (x, y)); d.text((x + 4, y + 362), n, fill=(255, 255, 255))
    sheet.save(f"{out}/sheet_{ad}.jpg", quality=80)
vids = []
for q in ["gold bars", "gold bullion", "gold coins", "gold jewelry"]:
    for h in R._pixabay_ara("video", q, key)[:8]:
        v = h["videos"]; vids.append(f"{h['id']}\t{q}\t{h.get('duration')}\t{(v.get('medium') or v.get('small'))['url']}\t{h.get('pageURL')}")
open(f"{out}/videolar.tsv", "w").write("\n".join(vids))
