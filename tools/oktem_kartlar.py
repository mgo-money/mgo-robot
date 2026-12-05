"""Oktem Shorts: 9:16 gorseller tam ekran, digerleri gazete karesi (1080x1920)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from tools.baykar_kartlar import tam, kart, YATAY, DIKEY34
from tools.ulukaya_kartlar import YER
from PIL import Image
KARE = (90, 340, 900, 820)
# 0848 NYSE (4:3) icin png degil jpg kopyasi gerekir
if __name__ == "__main__":
    kart("oktem_k_koc.jpg", "oktem_koc.jpg", KARE)
    kart("oktem_k_takim.jpg", "oktem_takim.jpg", YATAY)
    kart("oktem_k_scooter.jpg", "oktem_scooter.jpg", YATAY)
    kart("oktem_k_moped.jpg", "oktem_moped.jpg", DIKEY34)
    kart("oktem_k_nyse1.jpg", "oktem_nyse_bayrak.jpg", YATAY)
    kart("oktem_k_nyse2.jpg", "oktem_nyse_ayakta.jpg", YATAY)
    kart("oktem_k_taksi.jpg", "oktem_taksi.jpg", YATAY)
    kart("oktem_k_festival.jpg", "oktem_festival.jpg", YATAY)
    kart("oktem_k_sahne.jpg", "oktem_sahne.jpg", YATAY)
    kart("oktem_k_robo_on.jpg", "oktem_robo_on.jpg", DIKEY34)
    kart("oktem_k_robo_yan.jpg", "oktem_robo_yan.jpg", YATAY)
    tam("oktem_k_selfie.jpg", "oktem_selfie.jpg", False)
    tam("oktem_k_roportaj.jpg", "oktem_roportaj.jpg", False)
    print("tamam")
