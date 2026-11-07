# Çizim animasyonları (cizim_lib.py)

Bir sahneye stok görüntü yerine kodla çizilmiş hareketli çizim koymak için sahneye `"cizim"` alanı eklenir
(metinler.json / yeni_metinler.json, v2 biçimi). Cizim sahnesinde stok görüntü aranmaz; altyazı, üst başlık ve
`fx` efektleri (yazi, sayac, yorum...) aynen üstüne çizilir. Sahne alanı 1080x1050 (karede y=330'dan başlar).

## Serbest yerleşim
```json
"cizim": {"ogeler": [
  {"n": "etiket", "metin": "2,99", "x": 300, "y": 480, "b": 1.0, "bas": 0.2, "giris": "pop", "dongu": "bob"},
  {"n": "ok", "x": 440, "y": 480, "x2": 560, "y2": 480, "bas": 0.6},
  {"n": "beyin", "x": 790, "y": 470, "b": 0.95, "bas": 0.9, "dongu": "pulse"}
]}
```
- `n` nesne adı, `x,y` konum (sahne alanında), `b` büyüklük (1 = orta), `bas` sahne başından sn
- `giris`: pop | fade | sol | sag | yukari | asagi | dus; `dongu`: bob | pulse | sarsinti | salinim | don; `son`: kaybolma sn
- `metin`, `renk` [r,g,b], `duygu` (kisi), `ters` (ayna), `veri` (grafik/sutun/pasta), `yon: "asagi"` (grafik)
- Özel: `ok`/`cizgi` (x,y → x2,y2), `yazi` (büyük yazı: metin, boyut, renk), `sayi` (sayarak artan: bas_deger, bit, on, son_ek)

## Hazır şablonlar
- `{"sablon": "akis", "adimlar": [{"n":"para"},{"n":"banka"},{"n":"kisi"}]}` adım adım oklarla akış
- `{"sablon": "karsilastir", "sol": {...}, "sag": {...}, "orta": "VS"}`
- `{"sablon": "kalabalik", "adet": 12, "duygu": "korkmus", "merkez": {"n": "banka"}}`
- `{"sablon": "hucum"}` "bankaya hücum" (kalabalık → kasa boşalır → KAPALI)

## Nesneler
Kurumlar: banka, bina, fabrika, dukkan, ev, kasa, kilit, dunya · Para/finans: para, para_yigini, altin, kart, etiket,
sepet, grafik (yon:asagi), sutun, pasta, hedef · Fikir/teknoloji: telefon, laptop, beyin, ampul, saat, takvim, belge,
buyutec, roket, kalkan, elmas, bitki, tuzak, mikrofon · İşaret: carpi, tik, soru, unlem, konusma, yildiz, kalp, bayrak ·
İnsan: kisi (duygu: normal|mutlu|korkmus|uzgun|dusunceli|sasirmis).

Not: Cizilemeyen/bilinmeyen nesne videoyu durdurmaz (uyarı yazılır). Metinde olmayan bir şey gerekirse nesne eklenir
(cizim_lib.py'de `@nesne("ad")` ile).
