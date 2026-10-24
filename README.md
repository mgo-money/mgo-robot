# mgo-robot
MGO otomatik video robotu

## Degismez kurallar (Mustafa'nin istegi, 2026-10-24)
- Kapak yazisi videonun BASLIGININ TAMAMINI soylemeli (kisaltma yok). metin_kontrol.py bunu denetler; yeni metin eklerken once `python metin_kontrol.py` calistir.
- Kapak, sahne ve arka plan gorselleri konuyla %100 alakali olmali. Alakasiz bir sey (baska ulkenin parasi, yabanci banka, hayvan, dekor) gorulurse o arama/etiket YASAK listesine eklenir (robot.py YASAK_ETIKETLER, kapak.py KAPAK_KONU_DISI).
- Yayindaki videolara Mustafa "yap" demeden dokunulmaz.
- Ayni konu iki kez yapilmaz (gunluk.py yuklenmis metinleri kapatir).
- Abone ol cagrisi bir gun var, bir gun yok (robot.py takip_cagrisi_var).
- "Yatirim tavsiyesi degildir" ifadesi kanallarda hicbir yerde kullanilmaz.
