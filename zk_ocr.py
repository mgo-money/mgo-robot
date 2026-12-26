"""ozel/zk_*.jpg gorsellerindeki kelimelerin konumunu bulur -> ozel/ocr_<ad>.json (kesirli koordinat)."""
import glob, json, os
import pytesseract
from PIL import Image
for f in sorted(glob.glob("ozel/zk_*.jpg")):
    ad = os.path.basename(f)[3:-4]
    im = Image.open(f).convert("RGB")
    if im.width * im.height < 600000 or ad in ("telefon",):
        continue
    # kucuk yazilari daha iyi okumak icin 1.5x
    big = im.resize((int(im.width * 1.5), int(im.height * 1.5)), Image.LANCZOS)
    d = pytesseract.image_to_data(big, lang="eng", output_type=pytesseract.Output.DICT, config="--psm 6")
    out = []
    for i, t in enumerate(d["text"]):
        t = t.strip()
        if not t or int(float(d["conf"][i])) < 20:
            continue
        x, y, w, h = d["left"][i] / 1.5, d["top"][i] / 1.5, d["width"][i] / 1.5, d["height"][i] / 1.5
        out.append({"t": t, "b": [x / im.width, y / im.height, (x + w) / im.width, (y + h) / im.height], "s": d["line_num"][i] + 1000 * d["block_num"][i]})
    json.dump(out, open(f"ozel/ocr_{ad}.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(ad, len(out))
