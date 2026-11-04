# Sadece olcum: Pixabay'da hangi aramalar hareketli video veriyor (robotun kendi suzgeciyle). Hicbir sey yayinlamaz.
import sys
import robot as R
a = R.pixabay_anahtari()
print("anahtar var:", bool(a))
for q in sys.argv[1:]:
    ham = R._pixabay_ara("video", q, a, 1)
    uygun = R._video_adaylari(q, a, set())
    print(f"[{q}] ham={len(ham)} uygun={len(uygun)}")
    for h in (uygun or ham)[:3]:
        print("    ", h.get("id"), h.get("duration"), h.get("tags")[:90])
