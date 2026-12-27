import json
out = {}
import yfinance as yf
for ad, sym in (("ons", "GC=F"), ("kur", "USDTRY=X")):
    df = yf.download(sym, start="2014-12-01", end="2026-12-28", interval="1d", progress=False, auto_adjust=False)
    s = df["Close"]
    if hasattr(s, "columns"): s = s.iloc[:, 0]
    out[ad] = {str(i.date()): float(v) for i, v in s.dropna().items()}
    print(ad, len(out[ad]), list(out[ad].items())[-2:])
json.dump(out, open("mb/altin_uzun.json", "w"))
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
import wave, numpy as np
w = wave.open("mb/ses.wav"); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
seg, _ = m.transcribe(a, language="tr", word_timestamps=True)
L = []
for s in seg:
    print(round(s.start, 1), round(s.end, 1), s.text)
    L.append({"bas": s.start, "son": s.end, "metin": s.text.strip(), "kelimeler": [(w.word, round(w.start, 2), round(w.end, 2)) for w in s.words]})
json.dump(L, open("mb/transkript.json", "w"), ensure_ascii=False, indent=1)
