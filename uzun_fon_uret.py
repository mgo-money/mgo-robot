"""Uzun video 'fon': Turkiye tarihinin en buyuk fon skandali. uzun_fon.json uretir.
Kural: her sey tam ekran (klip/16:9 gorsel), uzerinde hareketli cizim; sigmayan dikey gorseller gazete karti."""
import json, re, sys
sys.path.insert(0, ".")
GOLD = [255, 196, 46]; RED = [226, 72, 61]; GRN = [64, 160, 100]; BLU = [96, 140, 230]; WH = [244, 241, 232]; GRI = [160, 170, 185]
IST = [28.97, 41.0]
L, R_ = 470, 1450      # kart merkezleri
LZ, RZ = 1290, 640     # cizim bolgesi: kart solda ise cizim sagda (1290), kart sagda ise cizim solda (640)


def Y(m, x, y, bo=90, r=None, bas=0.3, g="fade"):
    d = {"n": "yazi", "metin": m, "x": x, "y": y, "boyut": bo, "bas": bas, "giris": g}
    if r: d["renk"] = r
    return d

def O(n, x, y, b=1.2, bas=0.2, g="pop", dg="bob", **k):
    d = {"n": n, "x": x, "y": y, "b": b, "bas": bas, "giris": g}
    if dg: d["dongu"] = dg
    d.update(k); return d

def T(m, x, y, r, bas=0.3, b=1.2, g="pop"):
    return {"n": "etiket", "metin": m, "x": x, "y": y, "b": b, "renk": r, "bas": bas, "giris": g}

def N(bit, x, y, bo=170, son="", bas=0.3, say=1.8, r=None, on="", ond=0):
    d = {"n": "sayi", "bas_deger": 0, "bit": bit, "son_ek": son, "on": on, "x": x, "y": y, "boyut": bo, "sayma": say, "bas": bas, "giris": "fade", "ondalik": ond}
    if r: d["renk"] = r
    return d

def A(x, y, x2, y2, bas=0.5, k=18, r=None):
    d = {"n": "ok", "x": x, "y": y, "x2": x2, "y2": y2, "bas": bas, "kalinlik": k}
    if r: d["renk"] = r
    return d

def HARITA(bolge, vurgu, rotalar, kutu=(130, 110, 1660, 640)):
    return {"n": "harita", "kutu": list(kutu), "bolge": bolge, "vurgu": vurgu, "rotalar": rotalar, "bas": 0.0}

def TR(bas=0.1):
    return {"ulke": "792", "renk": GOLD, "bas": bas, "etiket": "TÜRKİYE", "yer": [34, 39.3], "boyut": 24}

def ZAMAN(olaylar, y=420, gen=1300):
    return {"n": "zaman", "x": 960, "y": y, "gen": gen, "olaylar": olaylar}


def V(an, hv=None, g=None, o=(), kart=None, karart=None, h="zi", odak=None):
    d = {"an": an}
    if hv: d["hv"] = hv; d["yedek"] = "genel"
    if g: d["g"] = g
    d["cizim"] = {"ogeler": list(o), "kamera": [1.0, 1.03]}
    if kart: d["kart"] = kart; d["karart"] = 0.45 if karart is None else karart
    elif karart is not None: d["karart"] = karart
    if not (hv or g): d["g"] = "kapak_kasa"
    if h != "zi": d["h"] = h
    if odak: d["odak"] = odak
    return d

def KS(g, yuk=760, aci=-2, **k):   # kart solda
    d = {"g": g, "yan": "sol", "x": L, "yuk": yuk, "aci": aci}; d.update(k); return d
def KR(g, yuk=760, aci=2, **k):    # kart sagda
    d = {"g": g, "yan": "sag", "x": R_, "yuk": yuk, "aci": aci}; d.update(k); return d


def cumleler(metin):
    t = re.sub(r"\s+", " ", metin.strip())
    return [x for x in re.split(r"(?<=[.?!])\s+", t) if x]

def satirlar(metin, maks=420):
    out, cur = [], ""
    for c in cumleler(metin):
        if cur and len(cur) + len(c) > maks:
            out.append(cur); cur = c
        else:
            cur = (cur + " " + c).strip()
    if cur: out.append(cur)
    return out

def norm(k):
    k = k.lower().replace("’", "'")
    return re.sub(r"[^\wçğıöşü']", "", k)

sahneler = []

def SAHNE(bolum, metin, plan):
    kel = [norm(w) for w in metin.split()]
    kel = [k for k in kel if k]
    pos = 0
    for sh in plan:
        a = [norm(x) for x in sh["an"].split()]
        for i in range(pos, len(kel) - len(a) + 1):
            if kel[i:i + len(a)] == a:
                pos = i + 1; break
        else:
            raise SystemExit(f"anchor bulunamadi: {sh['an']} ({bolum})")
    sat = satirlar(metin)
    if bolum == "Kapanış":   # son soru ayri parca: yeniden seslendirilir (sondaki takilma duzelsin)
        son = sat[-1]; i = son.find("Şimdi asıl soruyu")
        if i > 0: sat[-1:] = [son[:i].strip(), son[i:].strip()]
    sahneler.append({"bolum": bolum, "etiket": bolum.upper(), "satirlar": sat, "plan": plan})

M = {}
MP = {}
cur = None
for ln in open("uzun_fon_metin.md", encoding="utf-8"):
    if ln.startswith("## Kaynaklar"):
        break
    m = re.match(r"## (\d)\. ", ln)
    if m:
        cur = int(m.group(1)); M[cur] = ""; MP[cur] = []; continue
    if cur and ln.strip() and not ln.startswith("#") and not ln.startswith("Durum"):
        M[cur] += ln.strip() + " "; MP[cur].append(ln.strip())

# ---------------------------------------------------------------- 1 ACILIS
SAHNE("Açılış", M[1], [
 V("Bir sabah telefonuna", g="telefon", o=[T("HER AY BİRAZ DAHA", 1400, 230, GRN, b=1.3), Y("BANKADAN DAHA ÇOK", 1400, 330, bo=56, r=WH, bas=0.9)], karart=0.18),
 V("Fonun her ay", hv=["money counting", "counting dollar bills"], o=[O("grafik_yukari", 960, 380, b=1.7), Y("KAZANDIRIYOR", 960, 660, bo=110, r=GRN, bas=0.7)]),
 V("Sonra bir gün", g="kapak_kasa", o=[Y("“FONUNUZ ALIM SATIMA", 960, 560, bo=70, r=WH, bas=0.5), Y("KAPATILDI”", 960, 660, bo=100, r=RED, bas=1.2)], karart=0.28),
 V("Bu, Eylül'de", hv=["worried man phone", "stressed man"], o=[N(455758, 960, 250, bo=200, son=" KİŞİ", r=GOLD), Y("EYLÜL 2026", 960, 460, bo=70, r=WH, bas=1.2)], karart=0.38),
 V("Bir ekonomi yazarı", hv=["newspaper", "press printing"], kart={"g": "gazete", "yan": "orta", "x": 960, "y": 330, "yuk": 440, "aci": -1.5},
   o=[T("BİR EKONOMİ YAZARINA GÖRE", 960, 640, GOLD, b=1.0), Y("“CUMHURİYET TARİHİNİN EN BÜYÜĞÜ”", 960, 720, bo=48, r=WH, bas=0.9)]),
 V("Para nerede", hv=["money", "dollar banknotes"], o=[O("soru", 560, 410, b=1.5), Y("PARA NEREDE?", 1330, 360, bo=100, r=GOLD, bas=0.5), Y("KİM SORUMLU?", 1330, 500, bo=100, r=RED, bas=1.2)]),
 V("Lüks arabalar", hv=["luxury car", "sports car"], kart=KS("araclar"), o=[Y("LÜKS ARABALAR", LZ, 260, bo=70, r=WH), Y("ÖZEL JETLER", LZ, 400, bo=70, r=GOLD, bas=0.9), Y("YURT DIŞI İDDİALARI", LZ, 540, bo=62, r=RED, bas=1.6)]),
 V("Şimdi başından", g="banka_dis", o=[Y("ŞİMDİ BAŞINDAN", 960, 340, bo=110, r=WH), Y("ÇOK BASİT", 960, 500, bo=140, r=GOLD, bas=0.8)], karart=0.35),
])

# ---------------------------------------------------------------- 2 FON NEDIR
SAHNE("Fon nedir", M[2], [
 V("Yatırım fonu bir", g="havuz", o=[T("FON = HAVUZ", 960, 260, GOLD, b=1.6)], karart=0.22),
 V("Sen, komşun", hv=["people crowd", "crowd walking"], o=[O("kullanici_kalabalik", 560, 420, b=1.3), A(780, 420, 1120, 420, bas=0.7), O("kasa", 1360, 420, b=1.2, bas=1.1), Y("ORTAK HAVUZ", 960, 690, bo=76, r=GOLD, bas=1.5)]),
 V("Havuzu bir uzman", g="elsikisma", o=[T("UZMAN YÖNETİR", 960, 250, GOLD, b=1.3), Y("HİSSE • TAHVİL", 960, 660, bo=80, r=WH, bas=0.9)], karart=0.25),
 V("Devlet denetimi var", g="borsa_bina", o=[O("kalkan", 560, 400, b=1.3), T("SPK İZLİYOR", 1340, 400, GOLD, b=1.4, bas=0.7)], karart=0.3),
 V("Bu yüzden milyonlarca", hv=["people walking city", "crowd"], o=[Y("MİLYONLARCA KİŞİ", 960, 330, bo=110, r=WH), Y("FONA GÜVENDİ", 960, 490, bo=120, r=GOLD, bas=0.8), O("tik", 960, 640, b=0.8, bas=1.4)]),
])

# ---------------------------------------------------------------- 3 MEKANIZMA
SAHNE("Mekanizma", M[3], [
 V("Şimdi iddia edilene", g="adalet", o=[T("İDDİA", 960, 300, GOLD, b=1.8)], karart=0.3),
 V("Hüküm mahkemeden", hv=["court gavel", "documents paperwork"], o=[O("tokmak", 560, 410, b=1.2), Y("HÜKÜM MAHKEMEDEN ÇIKACAK", 1340, 340, bo=52, r=WH, bas=0.5), T("SPK VE HABERLERE GÖRE", 1340, 520, GOLD, bas=1.1, b=1.0)]),
 V("Anlatılana göre bazı", hv=["stock market chart", "trading screen"], o=[T("KÜÇÜK HİSSELER", 960, 260, GOLD, b=1.4), Y("AZ İŞLEM GÖRÜR", 960, 640, bo=90, r=WH, bas=0.8)]),
 V("Satan az olduğu", hv=["stock exchange", "trader screen"], o=[Y("SATAN AZ", 560, 380, bo=80, r=WH), A(760, 380, 1100, 380, bas=0.8), Y("FİYAT HIZLA ÇIKAR", 1400, 380, bo=60, r=GRN, bas=1.3)]),
 V("Hisse yükselince", g="pano", o=[O("grafik_yukari", 560, 400, b=1.3), Y("HİSSE YÜKSELİR", 1340, 340, bo=64, r=GRN, bas=0.5), Y("FON DEĞERİ YÜKSELİR", 1340, 470, bo=64, r=GOLD, bas=1.2)], karart=0.35),
 V("Fon çok kazandırıyor", hv=["people queue", "crowd rush"], o=[Y("“ÇOK KAZANDIRIYOR”", 960, 300, bo=80, r=WH), O("kullanici_kalabalik", 960, 520, b=1.3, bas=0.8), Y("YENİ YATIRIMCI GELİR", 960, 700, bo=60, r=GOLD, bas=1.3)]),
 V("Yeni para gelince", hv=["money rain", "cash flow"], o=[O("para_yigini", 480, 420, b=1.0), A(650, 420, 850, 420, bas=0.6), O("grafik_yukari", 1060, 420, b=1.0, bas=1.0), A(1230, 420, 1400, 420, bas=1.4), O("kullanici_kalabalik", 1560, 420, b=0.8, bas=1.8)]),
 V("Bir döngü", hv=["spinning wheel", "loop circle"], o=[Y("DÖNGÜ", 960, 360, bo=190, r=GOLD), Y("PARA GİRDİKÇE DÖNER", 960, 560, bo=70, r=WH, bas=0.9)]),
 V("Burada küçük ama", g="pano", o=[Y("FON FİYATI =", 960, 300, bo=90, r=WH), Y("İÇİNDEKİ HİSSELERİN DEĞERİ", 960, 440, bo=76, r=GOLD, bas=0.9)], karart=0.45),
 V("Hisse fiyatı şişerse", hv=["balloon inflate", "red balloon"], kart=KS("balon"), o=[T("ŞİŞEN FİYAT", LZ, 330, RED, b=1.5), Y("KÂĞIT ÜZERİNDE KÂR", LZ, 540, bo=56, r=WH, bas=0.9)]),
 V("Ama bu kâr", hv=["bank vault", "safe lock"], o=[Y("KÂR, ANCAK BİRİ", 960, 300, bo=86, r=WH), Y("SATIN ALIRSA GERÇEK OLUR", 960, 460, bo=86, r=GOLD, bas=1.0), O("kasa", 960, 640, b=0.8, bas=1.8)]),
 V("Bir yazıda buna", hv=["newspaper headlines", "newspaper"], o=[T("“PONZİ BENZERİ”", 960, 300, RED, b=1.6), Y("ADALET BAKANI DA AYNI İFADEYİ KULLANDI", 960, 560, bo=48, r=WH, bas=1.0)]),
 V("SPK'nın suç duyurusuna", hv=["stock chart rising", "stock market green"], o=[N(300, 960, 300, bo=200, on="%+", r=GRN), Y("YIL BAŞINDAN BERİ — İKİ HİSSE", 960, 560, bo=56, r=WH, bas=1.0), O("grafik_yukari", 960, 660, b=0.7, bas=1.4)]),
])

# ---------------------------------------------------------------- 4 DONGU TERS
SAHNE("Döngü tersine", M[4], [
 V("Bu döngü, para", hv=["time lapse city", "clock"], o=[Y("DÖNGÜ PARA GİRDİKÇE DÖNER", 960, 400, bo=84, r=GOLD)]),
 V("28 Ağustos'ta SPK", g="borsa_bina", o=[O("takvim", 560, 400, b=1.3, metin="28", ay="AĞUSTOS"), T("SPK YENİ KURAL", 1340, 340, GOLD, b=1.3, bas=0.7), Y("AZ DOLAŞAN HİSSEDE PAY SINIRI", 1340, 520, bo=44, r=WH, bas=1.3)], karart=0.38),
 V("Fonlar büyük", hv=["crowd rush", "people running"], o=[Y("SATMAK ZORUNDA", 960, 330, bo=100, r=RED), Y("KALDILAR", 960, 480, bo=100, r=RED, bas=0.7)]),
 V("Herkes aynı anda", hv=["stock market crash", "red chart falling"], kart=KS("ofis_kirmizi"), o=[O("grafik_asagi", LZ, 380, b=1.5), Y("SERT DÜŞÜŞ", LZ, 620, bo=84, r=RED, bas=0.8)]),
 V("Hisse düşünce", hv=["falling chart", "market crash"], o=[Y("HİSSE DÜŞTÜ", 560, 400, bo=76, r=RED), A(780, 400, 1060, 400, bas=0.7, r=RED), Y("FONLAR DEĞER KAYBETTİ", 1380, 400, bo=56, r=WH, bas=1.2)]),
 V("Yatırımcı parasını", g="telefon", o=[Y("“PARAMI ÇEKMEK İSTİYORUM”", 1400, 250, bo=46, r=RED, bas=0.4)], karart=0.3),
 V("15 Eylül'de Pusula", hv=["alert warning", "red alert"], o=[ZAMAN([{"t": "15 EYLÜL", "m": "PUSULA ÖDEYEMEDİ", "bas": 0.3, "renk": RED}, {"t": "15 EYLÜL", "m": "TERA DA", "bas": 1.4, "renk": RED}, {"t": "16 EYLÜL", "m": "BORSA %5+ DÜŞTÜ", "bas": 2.6, "renk": RED}], y=420)]),
])

# ---------------------------------------------------------------- 5 17 EYLUL
SAHNE("17 Eylül", M[5], [
 V("17 Eylül Perşembe", g="kasa_el", o=[O("takvim", 560, 400, b=1.3, metin="17", ay="EYLÜL"), T("ALIM SATIM KAPANDI", 1340, 400, RED, b=1.3, bas=0.7)], karart=0.35),
 V("Aralarında Tera", hv=["office building", "skyscraper"], o=[Y("TERA", 560, 330, bo=100, r=WH), Y("PUSULA", 1360, 330, bo=100, r=WH, bas=0.5), Y("ATLAS", 560, 520, bo=100, r=WH, bas=1.0), Y("HEDEF", 1360, 520, bo=100, r=WH, bas=1.5)]),
 V("Aynı gün Tera'nın", hv=["handcuffs", "police arrest"], kart=KR("kelepce"), o=[T("TERA YÖNETİCİSİ", RZ, 330, GOLD, b=1.3), Y("GÖZALTINA ALINDI", RZ, 520, bo=60, r=RED, bas=0.8)]),
 V("SPK'nın açıkladığı rakam", g="panik", o=[N(455758, 960, 250, bo=200, son=" KİŞİ", r=GOLD), Y("SPK'NIN AÇIKLADIĞI RAKAM", 960, 470, bo=54, r=WH, bas=1.2)], karart=0.42),
 V("Tasfiye edilen fonlar", hv=["money pile", "stack of money"], o=[Y("800 MİLYAR – 1 TRİLYON TL", 960, 290, bo=96, r=GOLD), Y("≈ 17–20 MİLYAR DOLAR", 960, 460, bo=84, r=WH, bas=1.3), O("para_yigini", 960, 640, b=0.8, bas=1.8)]),
 V("Peki, bu Türkiye'nin", hv=["thinking", "question mark"], o=[O("soru", 560, 410, b=1.4), Y("DAHA ÖNCEKİLERLE", 1340, 340, bo=64, r=WH, bas=0.5), Y("KIYAS?", 1340, 470, bo=110, r=GOLD, bas=1.0)]),
 V("1982'de Banker", hv=["old city", "vintage stock"], o=[ZAMAN([{"t": "1982", "m": "BANKER KASTELLİ", "bas": 0.3}], y=330), Y("YÜZ BİNLERCE KİŞİ", 960, 520, bo=70, r=WH, bas=1.0), Y("SPK'NIN KURULMASINA YOL AÇTI", 960, 640, bo=48, r=GOLD, bas=1.8)]),
 V("2018'de Çiftlik", hv=["farm", "countryside"], o=[ZAMAN([{"t": "2018", "m": "ÇİFTLİK BANK", "bas": 0.3, "renk": RED}], y=290), N(132000, 960, 520, bo=110, son=" KİŞİ", bas=0.8), Y("1 MİLYAR 130 MİLYON TL", 960, 680, bo=58, r=GOLD, bas=1.6)]),
 V("2021'de Thodex", hv=["bitcoin", "cryptocurrency"], o=[ZAMAN([{"t": "2021", "m": "THODEX", "bas": 0.3, "renk": BLU}], y=290), N(400000, 960, 520, bo=110, son=" KULLANICI", bas=0.8), Y("≈ 2 MİLYAR DOLAR", 960, 680, bo=60, r=GOLD, bas=1.6)]),
 V("Kurucusu Arnavutluk'ta", hv=["world map", "globe"], o=[HARITA([8, 33, 48, 49], [TR(0.1), {"ulke": "008", "renk": RED, "bas": 1.0}], [{"a": IST, "b": [19.82, 41.33], "bas": 1.0, "sure": 1.6, "etiket": "ARNAVUTLUK", "kavis": 0.22}])]),
 V("Bu fon krizinde ise", hv=["finance graph", "stock market"], o=[Y("455 BİN KİŞİ", 560, 340, bo=84, r=GOLD), Y("800 MİLYAR – 1 TRİLYON TL", 1330, 340, bo=52, r=WH, bas=0.7), O("terazi", 960, 600, b=1.1, bas=1.2)]),
 V("Kişi sayısı olarak", hv=["balance scale", "scales"], o=[Y("KİŞİ SAYISI: THODEX'E YAKIN", 960, 300, bo=62, r=WH), Y("PARA: ÇOK DAHA BÜYÜK", 960, 470, bo=80, r=GOLD, bas=1.2)]),
 V("Tabii bu büyüklüğün", hv=["fog", "mystery"], o=[Y("NE KADARI GERÇEK KAYIP?", 960, 330, bo=84, r=WH), Y("HENÜZ BELLİ DEĞİL", 960, 500, bo=100, r=RED, bas=1.0), Y("ÖDEMELER SÜRÜYOR", 960, 660, bo=56, r=GOLD, bas=1.8)]),
 V("Farklı yıllardaki liralar", hv=["newspaper press", "newspaper"], kart={"g": "gazete", "yan": "orta", "x": 960, "y": 330, "yuk": 400, "aci": 1.5}, o=[T("ENFLASYON: BİREBİR KIYAS YOK", 960, 600, GRI, b=1.0), T("“CUMHURİYET TARİHİNİN EN BÜYÜĞÜ”", 960, 690, GOLD, b=1.0, bas=1.0)]),
])

# ---------------------------------------------------------------- 6 SORUSTURMA
T6 = " ".join(MP[6][:3])
SAHNE("Soruşturma", T6, [
 V("Soruşturma büyüdükçe", g="adalet", o=[Y("FİLM SENARYOSU GİBİ", 960, 300, bo=110, r=WH)], karart=0.4),
 V("Haberlere göre tutuklu", hv=["police handcuffs", "arrest"], o=[N(40, 960, 300, bo=220, son="+ TUTUKLU", r=RED), Y("HABERLERE GÖRE", 960, 520, bo=54, r=WH, bas=1.0)]),
 V("Aralarında holding", hv=["business men suits", "businessmen walking"], kart=KS("kelepce"), o=[Y("HOLDİNG BAŞKANLARI", LZ, 270, bo=54, r=WH), Y("FON YÖNETİCİLERİ", LZ, 390, bo=54, r=WH, bas=0.8), Y("MERKEZ BANKASI ESKİ", LZ, 510, bo=48, r=GOLD, bas=1.6), Y("BAŞKAN YARDIMCISI", LZ, 580, bo=48, r=GOLD, bas=1.9)]),
 V("Bunlar tutuklama kararı", hv=["gavel", "court"], o=[O("terazi", 560, 410, b=1.3), Y("TUTUKLAMA KARARI", 1340, 330, bo=60, r=WH, bas=0.5), Y("HÜKÜM DEĞİL", 1340, 460, bo=90, r=GOLD, bas=1.1)]),
 V("Bir fon şirketi", hv=["luxury cars", "supercar"], kart=KS("araclar"), o=[T("5 LÜKS ARAÇ", LZ, 250, RED, b=1.4), Y("McLAREN • BENTLEY", LZ, 420, bo=48, r=WH, bas=0.9), Y("ROLLS-ROYCE • MAYBACH", LZ, 500, bo=48, r=WH, bas=1.4), Y("AUDI", LZ, 580, bo=48, r=WH, bas=1.9)]),
 V("Toplam değeri yaklaşık", hv=["expensive car", "car showroom"], o=[N(200, 960, 330, bo=230, son=" MİLYON TL", r=GOLD), Y("ARAÇLARIN TOPLAM DEĞERİ", 960, 560, bo=56, r=WH, bas=1.0)]),
 V("Haberlere göre bu", hv=["car keys", "car sale"], o=[N(26000, 960, 300, bo=200, son=" TL", r=RED), Y("OPERASYONDAN KISA SÜRE ÖNCE", 960, 520, bo=56, r=WH, bas=1.0), Y("DEVREDİLDİ", 960, 620, bo=84, r=RED, bas=1.6)]),
 V("Başka bir şüphelinin", hv=["private jet", "yacht sea"], kart=[{"g": "jet", "yan": "sol", "x": 400, "yuk": 600, "aci": -2}, {"g": "yat", "yan": "sag", "x": 1520, "yuk": 600, "aci": 2}], o=[Y("2 ÖZEL JET + 1 YAT", 960, 290, bo=52, r=WH), N(1.8, 960, 480, bo=110, son=" MİLYAR TL", ond=1, r=GOLD, bas=0.8)]),
 V("Bir yöneticinin tekneyle", hv=["boat sea", "yacht sailing"], o=[HARITA([18, 33, 36, 45], [TR(0.1), {"ulke": "300", "renk": RED, "bas": 1.0}], [{"a": IST, "b": [23.7, 37.98], "bas": 1.0, "sure": 1.8, "etiket": "YUNANİSTAN?", "kavis": 0.2}]), T("İDDİA", 1500, 180, GOLD, bas=0.4)]),
 V("Kendisi bunu reddetti", hv=["man speaking", "interview"], o=[T("KENDİSİ REDDETTİ", 960, 330, GRN, b=1.5), Y("İSTANBUL'A DÖNECEĞİNİ SÖYLEDİ", 960, 540, bo=56, r=WH, bas=0.9)]),
 V("Bir gazete yazarı", hv=["world map", "globe"], o=[HARITA([-80, 8, 65, 58], [TR(0.1), {"ulke": "756", "renk": RED, "bas": 1.0}, {"ulke": "826", "renk": RED, "bas": 2.2}, {"ulke": "784", "renk": RED, "bas": 3.2}],
   [{"a": IST, "b": [-64.6, 18.4], "bas": 0.6, "sure": 1.8, "etiket": "VİRGİN ADALARI", "kavis": 0.25, "boyut": 22}, {"a": IST, "b": [8.2, 46.8], "bas": 1.0, "sure": 1.2, "etiket": "İSVİÇRE", "kavis": 0.2, "boyut": 22},
    {"a": IST, "b": [55.3, 25.2], "bas": 2.9, "sure": 1.4, "etiket": "DUBAİ", "kavis": 0.2, "boyut": 22}, {"a": IST, "b": [-0.1, 51.5], "bas": 2.1, "sure": 1.2, "etiket": "LONDRA", "kavis": 0.2, "boyut": 22}])]),
 V("Bu iddia resmi", hv=["documents investigation", "detective"], o=[O("buyutec", 560, 410, b=1.4), Y("RESMEN DOĞRULANMADI", 1340, 340, bo=60, r=RED, bas=0.5), Y("PARA İZİ SÜRÜLÜYOR", 1340, 500, bo=60, r=GOLD, bas=1.2)]),
])

# ---------------------------------------------------------------- 7 ESKI BAKAN
SAHNE("Eski bakan", MP[6][3], [
 V("Soruşturmanın en çok", hv=["silhouette woman", "silhouette person"], o=[O("kisi", 560, 410, b=1.4, duygu="dusunceli"), Y("ESKİ BAKANLARDAN BİRİ", 1340, 340, bo=60, r=WH, bas=0.5), Y("BİR KADIN", 1340, 480, bo=100, r=GOLD, bas=1.1)]),
 V("Anlatılana göre bu", hv=["money banknotes", "cash"], o=[O("takvim", 540, 400, b=1.1, metin="NİS", ay="NİSAN"), N(163, 1300, 330, bo=190, son=" MİLYON TL", r=GOLD, bas=0.6), Y("TEK BİR ŞİRKETİN HİSSESİ", 1300, 540, bo=44, r=WH, bas=1.4)]),
 V("Muhalefet sözcüsüne göre", hv=["money pile", "cash counting"], o=[N(2.17, 960, 300, bo=210, son=" MİLYAR TL", ond=2, r=GRN), T("MUHALEFET SÖZCÜSÜNE GÖRE", 960, 540, GOLD, b=1.0, bas=1.0)]),
 V("Yani yaklaşık 5", hv=["stock chart rising", "graph growth"], o=[O("grafik_yukari", 560, 400, b=1.5), Y("5 AYDA", 1340, 300, bo=90, r=WH, bas=0.5), N(13, 1340, 480, bo=190, son=" KAT", r=GRN, bas=1.0)]),
 V("Normal bir yatırımda", hv=["question mark", "thinking"], o=[O("soru", 560, 410, b=1.5), Y("BU KADAR GETİRİ", 1340, 340, bo=64, r=WH, bas=0.5), Y("ÇOK NADİR", 1340, 480, bo=110, r=GOLD, bas=1.1)]),
 V("Savcılığın dosyasına göre", hv=["documents", "paperwork"], o=[ZAMAN([{"t": "16 EYLÜL", "m": "HİSSELER TERA'YA DEVREDİLDİ", "bas": 0.3}, {"t": "17 EYLÜL", "m": "FONLAR KAPATILDI", "bas": 1.8, "renk": RED}], y=420)]),
 V("SPK raporu, bu", hv=["magnifying glass", "investigation"], o=[O("buyutec", 560, 410, b=1.4), Y("KAMUYA AÇIKLANMAMIŞ BİLGİ?", 1340, 340, bo=44, r=WH, bas=0.5), T("RAPORA GÖRE İHTİMAL", 1340, 500, GOLD, bas=1.2, b=1.0)]),
 V("Kendisi böyle bir", hv=["man speaking", "press conference"], o=[T("KENDİSİ: BİLGİ ALMADIM", 960, 380, GRN, b=1.3)]),
 V("5 Kasım'da tutuklandı", g="adalet", o=[ZAMAN([{"t": "5 KASIM", "m": "TUTUKLANDI", "bas": 0.3, "renk": RED}, {"t": "19 GÜN", "m": "SONRA EV HAPSİ", "bas": 1.8, "renk": GOLD}], y=420)], karart=0.45),
 V("Milyarlık bir iddia", hv=["clock", "calendar"], o=[N(19, 960, 300, bo=240, son=" GÜN", r=GOLD), Y("MİLYARLIK İDDİA", 960, 520, bo=70, r=WH, bas=1.0), Y("KISA TATİLDEN BİRAZ UZUN", 960, 640, bo=52, r=GRI, bas=2.0)]),
 V("Avukatı, kızının", hv=["lawyer", "courtroom"], o=[T("AVUKATI AÇIKLADI", 960, 300, GRI, b=1.2), Y("KIZI AÇIK KALP AMELİYATI GEÇİRMİŞ", 960, 480, bo=50, r=WH, bas=0.9)]),
 V("Eşi hiç", hv=["couple", "man woman"], o=[T("EŞİ HİÇ TUTUKLANMADI", 960, 400, GOLD, b=1.4)]),
 V("Çift, kazancı", hv=["bank transfer", "banking"], o=[O("banka", 560, 410, b=1.2), Y("KAZANCI TMSF'NİN", 1340, 330, bo=56, r=WH, bas=0.5), Y("HESABINA AKTARDIK", 1340, 430, bo=56, r=WH, bas=0.8), T("DEDİLER", 1340, 540, GOLD, bas=1.2, b=1.0)]),
 V("Mahkeme henüz", hv=["gavel", "court"], o=[O("tokmak", 560, 410, b=1.3), Y("MAHKEME", 1340, 340, bo=84, r=WH, bas=0.5), Y("HENÜZ KARAR VERMEDİ", 1340, 460, bo=60, r=GOLD, bas=1.0)]),
])

SAHNE("Sosyal medya", MP[6][4], [
 V("Adalet Bakanı'na göre", hv=["social media", "smartphone scrolling"], o=[N(246, 960, 290, bo=220, son=" HESAP", r=RED), Y("ERİŞİM ENGELİ GELDİ", 960, 520, bo=64, r=WH, bas=1.0)]),
 V("SPK da üç", hv=["stock market", "trading"], o=[N(38, 960, 300, bo=220, son=" KİŞİ", r=GOLD), T("SUÇ DUYURUSU • 3 HİSSE", 960, 540, RED, b=1.2, bas=1.0)]),
 V("Bu bize şunu", hv=["phone scrolling", "social network"], o=[Y("“BU HİSSE UÇACAK”", 960, 340, bo=96, r=WH), Y("DİYEN HERKES BİLGİ SAHİBİ DEĞİL", 960, 520, bo=56, r=GOLD, bas=1.2)]),
 V("Bazen bir paylaşım", hv=["megaphone", "advertisement"], o=[Y("YATIRIM FİKRİ DEĞİL", 960, 340, bo=84, r=WH), Y("FİYATI YUKARI ÇEKME ÇABASI", 960, 500, bo=70, r=RED, bas=1.2)]),
 V("Paylaşımı gören", hv=["crowd rush", "people running"], o=[O("kullanici_kalabalik", 560, 420, b=1.3), A(760, 420, 1050, 420, bas=0.7), O("grafik_yukari", 1280, 420, b=1.2, bas=1.1), Y("HERKES AYNI ANDA ALIR", 960, 690, bo=60, r=GOLD, bas=1.5)]),
 V("İlk alan satar", hv=["sad man", "disappointed"], o=[O("kisi", 540, 400, b=1.1, duygu="mutlu"), Y("İLK ALAN SATAR", 540, 640, bo=48, r=GRN, bas=0.6), O("kisi", 1380, 400, b=1.1, duygu="uzgun", bas=0.9), Y("SON ALAN ELİNDE KALIR", 1380, 640, bo=48, r=RED, bas=1.4)]),
])

# ---------------------------------------------------------------- 7 DEVLET
SAHNE("Devlet ne yaptı", M[7], [
 V("Devlet bir yandan", hv=["government building", "parliament"], o=[Y("DEVLET EL KOYDU", 960, 400, bo=130, r=GOLD)]),
 V("30 Eylül'de Tera", hv=["bank building", "bank"], o=[O("takvim", 540, 400, b=1.2, metin="30", ay="EYLÜL"), T("TMSF'YE DEVREDİLDİ", 1340, 330, GOLD, b=1.2, bas=0.7), Y("3 BANKA + 2 FAKTORİNG", 1340, 500, bo=48, r=WH, bas=1.4)]),
 V("Soruşturma ihbarlarına", hv=["stock chart rising", "graph growth"], o=[N(100, 960, 300, bo=220, son=" KATA KADAR", r=RED), O("grafik_yukari", 960, 600, b=0.8, bas=1.0)]),
 V("Ardından İstanbul", g="banka_ic", o=[T("KATILIM BANKASI", 960, 280, GOLD, b=1.4), Y("YENİ İDDİA", 960, 640, bo=100, r=RED, bas=0.9)], karart=0.38),
 V("Gerçek bir ticari", hv=["money transfer", "finance"], o=[Y("KREDİ", 400, 400, bo=62, r=WH), A(550, 400, 760, 400, bas=0.6), O("banka", 880, 400, b=1.0, bas=0.9), A(1020, 400, 1230, 400, bas=1.3), O("kasa", 1360, 400, b=1.0, bas=1.6), Y("SERMAYE → TERA FONLARI", 960, 660, bo=50, r=GOLD, bas=2.2)]),
 V("17 Kasım'da bu", hv=["bank", "financial district"], o=[O("takvim", 540, 400, b=1.2, metin="17", ay="KASIM"), T("KAYYUM ATANDI", 1340, 340, RED, b=1.3, bas=0.7), Y("BANKA + 3 ŞİRKET", 1340, 500, bo=56, r=WH, bas=1.3)]),
 V("Bankanın genel müdürü", hv=["handcuffs", "arrest"], o=[T("GENEL MÜDÜR VE KURUCU ORTAK", 960, 350, GOLD, b=1.1), Y("TUTUKLANDI", 960, 520, bo=110, r=RED, bas=0.9)]),
 V("Yani anlatılan sadece", g="borsa_bina", o=[Y("SADECE FONLAR DEĞİL", 960, 330, bo=90, r=WH), Y("BİR BANKA BİLE", 960, 500, bo=110, r=GOLD, bas=1.0)], karart=0.42),
 V("Merkez Bankası likidite", hv=["central bank", "bank vault"], o=[O("banka", 560, 410, b=1.3), T("LİKİDİTE DESTEĞİ", 1340, 410, GRN, b=1.3, bas=0.7)]),
 V("Tasfiyeyi Ziraat Bankası", hv=["bank branch", "bank customers"], o=[Y("ZİRAAT BANKASI", 960, 330, bo=90, r=WH), Y("İŞ BANKASI", 960, 480, bo=90, r=WH, bas=0.8), T("TASFİYEYİ YÖNETİYOR", 960, 640, GOLD, bas=1.4, b=1.0)]),
 V("Bakan Şimşek'in açıkladığı", hv=["queue people", "money counting"], o=[Y("KÜÇÜK TUTARLARDAN", 960, 330, bo=86, r=WH), Y("BAŞLANIYOR", 960, 480, bo=110, r=GOLD, bas=0.9)]),
 V("Net yatırımı 1", hv=["banknotes", "cash money"], o=[Y("1 MİLYON TL ALTI: TAMAMI", 960, 300, bo=64, r=GRN), Y("ÜSTÜ: EN FAZLA", 960, 450, bo=64, r=WH, bas=1.2), N(1, 960, 610, bo=130, son=" MİLYON TL", r=GOLD, bas=1.8)]),
 V("Bakan Şimşek'in 15", hv=["money counting", "counting cash"], o=[O("takvim", 460, 330, b=0.9, metin="15", ay="KASIM"), N(161, 1260, 260, bo=190, son=" MİLYAR TL", r=GRN, bas=0.5), T("119 FONDA ~445 BİN YATIRIMCI", 1260, 470, WH, b=0.95, bas=1.2)]),
 V("Yaklaşık 456 bin", hv=["happy people", "people smiling"], o=[N(371000, 960, 290, bo=200, son=" KİŞİ", r=GRN), T("TAMAMINI GERİ ALDI", 960, 520, GRN, b=1.3, bas=1.0), O("tik", 960, 660, b=0.7, bas=1.5)]),
 V("İade ve geri", hv=["coins", "gold coins"], o=[N(35.6, 960, 320, bo=220, son=" MİLYAR TL", ond=1, r=GOLD), T("İADE VE GERİ KAZANIM HESABI", 960, 540, WH, b=1.0, bas=1.0)]),
 V("Yani para tamamen", hv=["money", "dollar bills"], o=[Y("PARA TAMAMEN", 960, 330, bo=96, r=WH), Y("KAYBOLMADI", 960, 480, bo=130, r=GRN, bas=0.9)]),
 V("Ama bu, herkesin", hv=["worried man", "stress"], o=[Y("AMA HERKES TÜM PARASINI", 960, 330, bo=64, r=WH), Y("GERİ ALACAK DEMEK DEĞİL", 960, 450, bo=64, r=RED, bas=1.0)]),
 V("Kalan ödemeler fonlardaki", hv=["stock trading", "trader"], o=[Y("KALAN ÖDEMELER:", 960, 330, bo=70, r=WH), Y("NAKİT + HİSSE SATIŞLARI", 960, 470, bo=84, r=GOLD, bas=0.9), T("OLUŞTUKÇA", 960, 620, GRI, bas=1.6, b=1.0)]),
])

# ---------------------------------------------------------------- 8 DERSLER
SAHNE("Dersler", M[8], [
 V("Peki sen ne", hv=["thinking man", "man thinking"], o=[Y("SEN NE YAPMALISIN?", 960, 400, bo=120, r=GOLD)]),
 V("Birincisi, fon", hv=["safe", "bank safe"], o=[Y("1", 380, 400, bo=240, r=GOLD), Y("FON DEVLET", 1160, 340, bo=84, r=WH, bas=0.5), Y("GARANTİSİ DEĞİL", 1160, 470, bo=84, r=RED, bas=0.9)]),
 V("İkincisi, getiriye", hv=["magnifying glass", "investigation"], o=[Y("2", 380, 400, bo=240, r=GOLD), Y("GETİRİNİN NEREDEN", 1160, 340, bo=70, r=WH, bas=0.5), Y("GELDİĞİNE BAK", 1160, 460, bo=70, r=GOLD, bas=0.9)]),
 V("Hep yüksek ve", hv=["question mark", "puzzle"], o=[O("soru", 560, 410, b=1.4), Y("BU PARA", 1340, 340, bo=90, r=WH, bas=0.6), Y("NEREDEN GELİYOR?", 1340, 470, bo=80, r=GOLD, bas=1.1)]),
 V("Üçüncüsü, fonun", g="pano", o=[Y("3", 380, 400, bo=240, r=GOLD), T("TEFAS'TA ARA", 1160, 340, GOLD, b=1.4), Y("VARLIK DAĞILIMINA BAK", 1160, 520, bo=52, r=WH, bas=1.0)], karart=0.45),
 V("Tek bir küçük", hv=["warning light", "alarm"], o=[O("uyari", 560, 400, b=1.5), Y("TEK KÜÇÜK HİSSEYE", 1340, 340, bo=60, r=WH, bas=0.5), Y("YIĞILMIŞSA DİKKAT", 1340, 450, bo=60, r=RED, bas=1.0)]),
 V("Dördüncüsü, parayı", hv=["eggs basket", "diversify"], o=[Y("4", 380, 400, bo=240, r=GOLD), Y("TEK FONA", 1160, 340, bo=84, r=WH, bas=0.5), Y("TEK ARACA KOYMA", 1160, 470, bo=84, r=GOLD, bas=0.9)]),
 V("Sonuncusu, sosyal", hv=["social media phone", "smartphone"], o=[Y("5", 380, 400, bo=240, r=GOLD), Y("SOSYAL MEDYA", 1160, 340, bo=84, r=WH, bas=0.5), Y("BİLGİ DEĞİL", 1160, 470, bo=100, r=RED, bas=0.9)]),
 V("Bu yatırım tavsiyesi", hv=["city night", "office building"], o=[T("YATIRIM TAVSİYESİ DEĞİLDİR", 960, 420, GRI, b=1.2)]),
])

# ---------------------------------------------------------------- 9 KAPANIS
SAHNE("Kapanış", M[9], [
 V("Başa dönelim", hv=["smartphone hand", "phone screen"], kart=KS("onsonra"), o=[Y("BİR SABAH...", LZ, 300, bo=84, r=WH), Y("“FONUNUZ ALIM SATIMA", LZ, 470, bo=48, r=WH, bas=0.8), Y("KAPATILDI”", LZ, 540, bo=70, r=RED, bas=1.4)]),
 V("Eylül'de 455 bin", hv=["crowd people", "crowd walking"], o=[N(455758, 960, 290, bo=200, son=" KİŞİ", r=GOLD), Y("AYNI SABAH, AYNI CÜMLE", 960, 520, bo=60, r=WH, bas=1.2)]),
 V("Belki senin komşun", hv=["neighbors", "people street"], o=[O("kisi", 560, 400, b=1.1, duygu="uzgun"), O("kisi", 960, 400, b=1.1, duygu="uzgun", bas=0.5), O("kisi", 1360, 400, b=1.1, duygu="uzgun", bas=1.0), Y("BELKİ KOMŞUN, BELKİ TANIDIĞIN", 960, 690, bo=54, r=GOLD, bas=1.5)]),
 V("Hepsinin ortak", hv=["rising chart", "stock market green"], o=[O("grafik_yukari", 560, 400, b=1.4), Y("ORTAK NOKTA:", 1340, 330, bo=60, r=WH, bas=0.5), Y("YÜKSELEN RAKAMA GÜVEN", 1340, 450, bo=48, r=GOLD, bas=1.0)]),
 V("Çünkü kazanırken", hv=["money", "wealth"], o=[Y("KAZANIRKEN", 960, 330, bo=110, r=WH), Y("KİMSE SORU SORMAZ", 960, 490, bo=110, r=GOLD, bas=1.0)]),
 V("Warren Buffett'ın bilinen", hv=["ocean tide", "sea waves beach"], o=[Y("“SULAR ÇEKİLİNCE", 960, 310, bo=84, r=WH), Y("KİMİN ÇIPLAK YÜZDÜĞÜ", 960, 430, bo=84, r=WH, bas=0.8), Y("ANLAŞILIR”", 960, 550, bo=84, r=WH, bas=1.6), T("WARREN BUFFETT", 960, 680, GOLD, bas=2.4, b=1.2)], karart=0.35),
 V("Soruşturma sürüyor", hv=["documents", "investigation"], o=[Y("SORUŞTURMA SÜRÜYOR", 960, 360, bo=90, r=WH), Y("RAKAMLAR DEĞİŞEBİLİR", 960, 520, bo=70, r=GRI, bas=1.0)]),
 V("Para belki geri", hv=["money coins", "gold coins"], o=[Y("PARA BELKİ GERİ GELİR", 960, 400, bo=96, r=GOLD)]),
 V("Ama bu hikâyeden", hv=["question mark", "thinking"], o=[Y("“BU PARA", 960, 330, bo=120, r=GOLD), Y("NEREDEN GELİYOR?”", 960, 500, bo=120, r=GOLD, bas=1.0)]),
 V("Şimdi asıl soruyu", hv=["question mark", "mystery"], o=[O("soru", 560, 410, b=1.6), Y("SORUMLUSU KİM?", 1340, 340, bo=84, r=RED, bas=0.6), Y("YORUMLARA YAZ", 1340, 500, bo=76, r=GOLD, bas=1.4)]),
])

plan = {
    "id": "fon", "kanal": "finans", "foto_on": "fon_",
    "baslik": "Türkiye Tarihinin En Büyük Fon Skandalı; Milyonlar Yetmez Milyarlar Lazım!",
    "aciklama": ("Eylül 2026'da 455 bin kişinin fonları alım satıma kapatıldı. Soruşturmanın anlattığı mekanizma, SPK'nın kararı, tutuklamalar, el konulan lüks araçlar, devletin hamlesi ve yatırımcının parası: hepsi sade bir dille.\n\n"
                 "Bu videodaki bazı görseller yapay zekâ ile üretilmiş ya da temsilîdir. Anlatılanlar basında yer alan haberlere, SPK ve bakanlık açıklamalarına dayanır; tutuklama kararları hüküm değildir, iddialar mahkemede belli olacaktır. "
                 "\"Cumhuriyet tarihinin en büyüğü\" ifadesi bir ekonomi yazarının yorumudur. Video yatırım tavsiyesi içermez.\n\n"
                 "Kaynaklar:\nEuronews TR (17 Eylül 2026), Evrensel (23 Eylül 2026), Ekonomi Gazetesi \"10 soruda fon krizi\", NTV (Adalet Bakanı ve Bakan Şimşek açıklamaları), Halk TV, Sol/Milliyet/Foreks fon ödemeleri haberleri (13-15 Kasım 2026)."),
    "etiketler": ["fon skandalı", "fon krizi", "tera yatırım", "spk", "tefas", "yatırım fonu", "tasfiye", "tmsf", "finans hikayeleri", "borsa"],
    "muzik": "merak", "sahne_bosluk": 0.3, "cumle_bosluk": 0.16, "soru_bosluk": 0.08, "whoosh": 0.0,
    "etiket_goster": False, "ilerleme_cubugu": False, "ses_kilit": False, "outro_sn": 8, "abone": False,
    "sahneler": sahneler,
    "yorum": "Sence bu fon krizinin sorumlusu ya da sorumluları kim? Yorumlara yaz.",
    "kapak": "kapak_aday/uzun_fon_kapak.jpg",
}
with open("uzun_fon.json", "w", encoding="utf-8") as f:
    json.dump(plan, f, ensure_ascii=False, indent=1)
print("sahne", len(sahneler), "plan", sum(len(s["plan"]) for s in sahneler), "kelime", sum(len(" ".join(s["satirlar"]).split()) for s in sahneler))
