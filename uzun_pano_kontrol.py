"""Plan JSON'undaki cizim ogelerinin kutularini cikarir; ust uste binme / altyazi alanina tasma / pano gorselleriyle cakisma arar."""
import json, sys
sys.path.insert(0, ".")
import cizim_lib as CL
import uzun_pano as P
from PIL import Image

def kutu(e):
    s = CL.Sahne(1.0, CL.YW, CL.YH, 1.0, CL.YW / 2, 430)
    e = dict(e); e["bas"] = 0.0
    try:
        CL.eleman_ciz(s, e, 9.0)
    except Exception as ex:
        return None
    a = s.im.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    return a.getbbox()

def kes(a, b, pay=8):
    return a[0] < b[2] - pay and b[0] < a[2] - pay and a[1] < b[3] - pay and b[1] < a[3] - pay

def main(yol):
    plan = json.load(open(yol, encoding="utf-8"))
    hata = 0; n = 0
    for si, sc in enumerate(plan["sahneler"]):
        for j, sh in enumerate(sc["plan"]):
            n += 1
            kb = []
            for e in (sh.get("cizim") or {}).get("ogeler", []):
                b = kutu(e)
                if b is None:
                    print(f"[{si+1}.{j+1}] ciz hata: {e.get('n')}"); hata += 1; continue
                kb.append((e.get("n"), e.get("metin", ""), b))
            pb = []
            if sh.get("pano"):
                for n_ in range(1, len(sh["pano"]) + 1):
                    pass
                for b in P.kutular(sh, plan, len(sh["pano"])):
                    pb.append(("FOTO", "", tuple(int(v) for v in b)))
                for n_, c in P.kontrol(sh, plan):
                    print(f"[{si+1}.{j+1}] pano gorselleri cakisiyor n={n_} {c}"); hata += 1
            tum = kb + pb
            for i in range(len(tum)):
                b = tum[i][2]
                if b[3] > 785 or b[0] < 50 or b[2] > 1870:
                    print(f"[{si+1}.{j+1}] sinir disi {tum[i][0]} {tum[i][1][:20]} {b}"); hata += 1
                for k in range(i + 1, len(tum)):
                    if kes(b, tum[k][2]):
                        print(f"[{si+1}.{j+1}] CAKISMA {tum[i][0]}:{tum[i][1][:18]} {b}  x  {tum[k][0]}:{tum[k][1][:18]} {tum[k][2]}"); hata += 1
    print("shot", n, "hata", hata)

main(sys.argv[1])
