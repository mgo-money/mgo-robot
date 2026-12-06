"""Plan ogelerini olcup cakismalari otomatik giderir: nesneyi kucultur, yaziyi nesnenin altina oturtur, oku kisaltir."""
import cizim_lib as CL
import uzun_pano as P

YASAK_ALT = 775
SOL, SAG = 60, 1860


def kutu(e):
    s = CL.Sahne(1.0, CL.YW, CL.YH, 1.0, CL.YW / 2, 430)
    e = dict(e); e["bas"] = 0.0
    try:
        CL.eleman_ciz(s, e, 9.0)
    except Exception:
        return None
    a = s.im.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    return a.getbbox()


def kes(a, b, pay=14):
    return a[0] < b[2] + pay and b[0] < a[2] + pay and a[1] < b[3] + pay and b[1] < a[3] + pay


def tasma(b):
    return b[3] > YASAK_ALT or b[0] < SOL or b[2] > SAG or b[1] < 50


def duzelt_shot(sh, plan, uyar, etiket=""):
    ogeler = (sh.get("cizim") or {}).get("ogeler")
    if not ogeler:
        return
    engel = []
    if sh.get("pano"):
        n = len(sh["pano"])
        engel += [tuple(b) for b in P.kutular({"pano": sh["pano"], "cizim": sh["cizim"]}, plan, n)]
        # gecis asamalarinin birlesim kutulari da engeldir
        for m in range(1, n):
            engel += [tuple(b) for b in P.kutular({"pano": sh["pano"], "cizim": sh["cizim"]}, plan, m)]
    for e in ogeler:                      # once nesneler (yazi ve ok disinda)
        if e["n"] in ("yazi", "ok"):
            continue
        b = kutu(e)
        k = 0
        while b and (tasma(b) or any(kes(b, x) for x in engel)) and e.get("b", 1.0) > 0.42 and k < 14:
            e["b"] = round(e.get("b", 1.0) * 0.92, 3)
            b = kutu(e)
            k += 1
        if b:
            engel.append(b)
            e["_kb"] = b
    for e in ogeler:                      # yazilar: nesnenin altina otur
        if e["n"] != "yazi":
            continue
        b = kutu(e)
        if not b:
            continue
        # ayni sutundaki ustteki nesne
        ust = None
        for o in ogeler:
            kb = o.get("_kb")
            if kb and abs((kb[0] + kb[2]) / 2 - e["x"]) < 60 and kb[3] > 0 and (kb[1] + kb[3]) / 2 < e["y"]:
                if ust is None or kb[3] > ust[3]:
                    ust = kb
        if ust is not None and e["n"] == "yazi":
            dy = (ust[3] + 16) - b[1]
            e["y"] = round(e["y"] + dy)
            b = kutu(e)
        k = 0
        while b and (tasma(b) or any(kes(b, x) for x in engel)) and k < 30:
            e["y"] = e["y"] + (10 if b[3] < YASAK_ALT - 12 else -10)
            nb = kutu(e)
            if nb and nb[3] > YASAK_ALT:
                e["y"] -= 20
                nb = kutu(e)
            b = nb
            k += 1
        if b and any(kes(b, x) for x in engel):
            uyar.append(f"{etiket} yazi cakisiyor: {e.get('metin', '')[:20]}")
        if b:
            engel.append(b)
            e["_kb"] = b
    for e in ogeler:                      # oklar
        if e["n"] != "ok":
            continue
        diger = [o["_kb"] for o in ogeler if o.get("_kb") and o is not e]
        diger += [tuple(b) for b in engel[:0]]
        yy = (e["y"] + e["y2"]) / 2
        yatay = [b for b in diger if b[1] - 25 < yy < b[3] + 25]
        x, x2 = e["x"], e["x2"]
        sol = [b for b in yatay if b[2] > x and b[0] < (x + x2) / 2]
        sag = [b for b in yatay if b[0] < x2 and b[2] > (x + x2) / 2]
        if sol:
            x = max(b[2] for b in sol) + 22
        if sag:
            x2 = min(b[0] for b in sag) - 22
        if x2 - x < 90:
            e["n"] = "yazi"; e["metin"] = " "; e["boyut"] = 10  # ok icin yer yok: sessizce kaldir
            uyar.append(f"{etiket} ok kaldirildi")
        else:
            e["x"], e["x2"] = round(x), round(x2)
    for e in ogeler:
        e.pop("_kb", None)


def duzelt_plan(plan):
    uyar = []
    for si, sc in enumerate(plan["sahneler"]):
        for j, sh in enumerate(sc["plan"]):
            duzelt_shot(sh, plan, uyar, f"[{si+1}.{j+1}]")
    return uyar
