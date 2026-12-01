"""Uzun video 'kural7': Keske 20'li yasimda bilseydim, 7 para kurali. uzun_kural.json uretir."""
import json, re, sys
sys.path.insert(0, ".")
src = open("uzun_fon_uret.py", encoding="utf-8").read()
exec(src[:src.index("M = {}")])      # yardimcilar: Y,O,T,N,A,V,ZAMAN,SAHNE,...

GIRIS = 'İlk maaşını aldığın günü hatırla. Bankadan çıkıyorsun, cebinde ilk kez kendi kazandığın para var. Bir yandan özgürlük hissi, bir yandan da içinde garip bir soru: "Şimdi ne yapacağım bu parayla?" Garip olan şu: on yıl okula gidiyoruz, üniversite okuyoruz, ama kimse çıkıp da "paranı şöyle yönet" demiyor. Hep "çalış, üret, kazan" diyorlar. Sonra bir bakıyorsun ay sonu gelmiş, cüzdan boş, sen de "ben bu parayı nereye harcadım?" diye düşünüyorsun. İyi haber şu: para yönetimi, çok para kazanmakla başlamıyor. Birkaç basit kuralla başlıyor. Bu videoda sana yedi tane anlatacağım. Hepsi sade, hepsi uygulanabilir. Hadi başlayalım.'
K1 = 'Birinci kural: elli, otuz, yirmi. Eline geçen paranın yüzde elli si ihtiyaçlara gitsin: kira, fatura, market, ulaşım. Yüzde otuzu isteklere: dışarıda yemek, sinema, yeni bir ayakkabı. Kalan yüzde yirmisi de geleceğine: birikim ve borç kapatma. Bir örnek: aylık maaşın kırk bin lira olsun. İhtiyaçlara yirmi bin, isteklere on iki bin, geleceğine sekiz bin lira ayır. Mantık çok basit, ama gücü de oradan geliyor. Bu kural seni otomatik olarak hizaya sokuyor. Para nereye gidiyor diye sormana gerek kalmıyor, çünkü her liranın bir adresi var. Bir not: bu oranlar Türkiye\'de herkese birebir uymayabilir. Kira yüzünden ihtiyaçlar yüzde elliyi aşabilir. O zaman isteklerden kıs, ama yüzde yirmiyi sıfıra indirme. Küçük de olsa ayır.'
K2 = 'İkinci kural: önce kendine öde. Çoğumuz maaş yatınca önce harcıyoruz, "kalırsa biriktiririm" diyoruz. Hiç kalmıyor. Kuralı tersine çevir: maaş günü, daha bir şey harcamadan, birikimini ayır. Mümkünse otomatik talimatla. Yüzde on da olsa fark eder. Gözünün görmediği para harcanmıyor.'
K3 = 'Üçüncü kural: acil durum fonu. Hayat düzenli görünür, ta ki beklenmedik bir şey olana kadar. Telefon bozulur, işten çıkarılırsın, bir sağlık harcaması patlar. İşte o an, bir acil durum fonun yoksa, kredi kartına ya da borca sarılıyorsun. Kural şu: en az üç ila altı aylık giderini bir köşede tut. Kira, market, faturalar... hiç gelir girmese bile birkaç ay ayakta kalabileceğin kadar. Bu para yatırım değil, sigorta. O yüzden ihtiyaç olunca hemen ulaşabileceğin ve değeri bir günde düşmeyecek bir yerde dursun. Diyelim ki aylık giderin yirmi beş bin lira. O zaman hedefin yetmiş beş bin ile yüz elli bin lira arası bir fon.'
K4 = 'Dördüncü kural: yetmeyen para değil, takip edilmeyen para. Çoğumuz "param yetmiyor" diye yakınıyoruz. Ama bazen asıl sorun, paranın nereye gittiğini bilmememiz. Basit bir test var: son bir ayın düzenli harcamalarını bir kâğıda dök. Her biri için kendine dürüstçe sor: "Bunu bir ay durdursam hayatım altüst olur mu?" Cevap "hayır" ise, o gider ihtiyaç değil, alışkanlık. Belki de kenara para atamamanın sebebi, görünmeyen küçük harcamalar.'
K5 = 'Beşinci kural: yetmiş iki kuralı. Paranın ne zaman ikiye katlanacağını merak ettin mi? Yıllık getiriyi yetmiş ikiye böl. Yıllık yüzde sekiz getiriyle yetmiş ikiyi sekize böldüğünde dokuz yıl çıkar, paran dokuz yılda ikiye katlanır. Yüzde on ikiyle altı yıl. Kolay, değil mi? Bu kural, enflasyonu anlamak için de işe yarıyor. Diyelim ki yıllık enflasyon yüzde otuz olsun. Parayı hiç değerlendirmeden tutarsan, alım gücü yaklaşık iki buçuk yılda yarıya iner. Yani yastığın altındaki para durmuyor, eriyor. Burada rakam örnektir, güncel enflasyonu Türkiye İstatistik Kurumu\'ndan kontrol et.'
K6 = 'Altıncı kural: borç kuralı. Kredi kartı güvence değil, borçtur. Asgari tutarı ödediğinde rahatlıyorsun ama kalan borca faiz işlemeye devam ediyor. Kural basit: kartı ay sonunda tamamen kapatabileceğin kadar kullan. Kapatamıyorsan, o harcamayı yapma. Taksitli alışverişte de aynı mantık var: toplam taksitlerin gelirinin makul bir kısmını geçmesin. Enflasyonlu ülkede sabit taksit zamanla hafiflese de, bugün seni zorlayan ödeme, o zamana kadar seni sıkıştırabilir.'
K7 = 'Yedinci kural: erken başla. En güçlü kural bu. Bileşik getiri dediğimiz şey, kazancının da kazanç getirmesi. Bir örnek: her ay bin lira ayırdığını düşün ve bunun yılda yüzde on getirdiğini varsay. Bu bir varsayım, garanti değil. On yılda cebinden yüz yirmi bin lira çıkar, hesapta yaklaşık iki yüz beş bin lira olur. Yirmi yılda iki yüz kırk bin lira yatırırsın, hesap yaklaşık yedi yüz altmış bin liraya çıkar. Fark, yatırdığın paranın çok ötesinde. O fark zamandan geliyor. Bu yüzden "paran çoksa başla" demiyorum. Başla ki zaman senin için çalışsın.'
KAP = 'Kısaca özetleyelim: elli otuz yirmi, önce kendine öde, acil durum fonu, harcamaları takip et, yetmiş iki kuralı, borcu kontrol et ve erken başla. Bu yedi kuralın hiçbiri tek başına zengin etmiyor. Ama hepsi seni plansızlıktan çıkarıyor. Finansal özgürlük, çok bilmekle değil, davranışı oturtmakla geliyor. Bu da zaman ve sabır istiyor. Bu bir genel bilgidir, yatırım tavsiyesi değildir. Şimdi sana bir soru: bu yedi kuraldan hangisi sende en eksik? Ya da bu listeye sen hangi kuralı eklerdin? Yorumlara yaz. Bazen yıllardır aradığın cevap, bir başkasının tek satırında gizlidir.'

def num(n, kural, bas=0.2):
    return Y(str(n), 380, 360, bo=260, r=GOLD, bas=bas)

SAHNE("Giriş", GIRIS, [
 V("İlk maaşını aldığın", hv=["bank atm", "wallet money"], o=[O("banka", 560, 400, b=1.3), Y("İLK MAAŞ", 1340, 330, bo=110, r=GOLD, bas=0.5), O("tik", 1340, 520, b=0.8, bas=1.4)]),
 V("Bankadan çıkıyorsun", hv=["woman walking city", "man walking street"], o=[O("coin", 960, 400, b=1.4), Y("İLK KEZ KENDİ PARAN", 960, 680, bo=84, r=WH, bas=1.0)]),
 V("Bir yandan özgürlük", hv=["freedom happy", "arms raised sunset"], o=[Y("ÖZGÜRLÜK", 560, 380, bo=96, r=GRN), O("soru", 1350, 400, b=1.5, bas=1.2), Y("“NE YAPACAĞIM BU PARAYLA?”", 960, 690, bo=54, r=GOLD, bas=1.6)]),
 V("Garip olan şu", hv=["classroom students", "university lecture"], o=[Y("10 YIL OKUL", 560, 330, bo=90, r=WH), Y("ÜNİVERSİTE", 1340, 330, bo=90, r=WH, bas=0.8), Y("PARA DERSİ: YOK", 960, 600, bo=100, r=RED, bas=1.8)]),
 V("Hep çalış", hv=["office work", "busy workers"], o=[Y("ÇALIŞ", 560, 400, bo=90, r=WH), Y("ÜRET", 960, 400, bo=90, r=WH, bas=0.6), Y("KAZAN", 1360, 400, bo=90, r=GOLD, bas=1.2)]),
 V("Sonra bir bakıyorsun", hv=["empty wallet", "worried man money"], o=[O("saat", 560, 400, b=1.1), Y("AY SONU", 1340, 330, bo=90, r=RED, bas=0.4), O("soru", 1340, 540, b=0.9, bas=1.4)]),
 V("İyi haber şu", hv=["money coins", "growth plant coins"], o=[T("İYİ HABER", 960, 300, GRN, b=1.6), Y("ÇOK KAZANMAKLA", 960, 520, bo=70, r=WH, bas=0.8), Y("BAŞLAMIYOR", 960, 640, bo=100, r=GOLD, bas=1.4)]),
 V("Birkaç basit kuralla", hv=["checklist notebook", "writing notes"], o=[Y("7 BASİT KURAL", 960, 400, bo=150, r=GOLD)]),
 V("Hepsi sade", hv=["simple clean desk", "calm morning"], o=[Y("SADE", 560, 400, bo=90, r=WH), Y("UYGULANABİLİR", 1340, 400, bo=76, r=GRN, bas=0.8)]),
])

SAHNE("Kural 1", K1, [
 V("Birinci kural: elli", hv=["salary payday", "money budget"], o=[Y("1", 380, 360, bo=280, r=GOLD), T("50 / 30 / 20", 1150, 360, GOLD, b=2.0)]),
 V("Eline geçen paranın", hv=["rent apartment keys", "grocery shopping"], o=[O("pasta", 560, 410, b=1.7, veri=[0.5, 0.3, 0.2]), Y("%50 İHTİYAÇ", 1340, 330, bo=76, r=WH, bas=0.6), Y("KİRA • FATURA • MARKET", 1340, 450, bo=44, r=GRI, bas=1.4)]),
 V("Yüzde otuzu isteklere", hv=["restaurant dinner", "shopping bags"], o=[O("pasta", 560, 410, b=1.7, veri=[0.5, 0.3, 0.2]), Y("%30 İSTEK", 1340, 330, bo=76, r=GOLD), Y("YEMEK • SİNEMA • ALIŞVERİŞ", 1340, 450, bo=40, r=GRI, bas=1.2)]),
 V("Kalan yüzde yirmisi", hv=["piggy bank", "saving money"], o=[O("pasta", 560, 410, b=1.7, veri=[0.5, 0.3, 0.2]), Y("%20 GELECEK", 1340, 330, bo=76, r=GRN), Y("BİRİKİM + BORÇ KAPATMA", 1340, 450, bo=44, r=GRI, bas=1.2)]),
 V("Bir örnek: aylık", hv=["salary payslip", "paycheck"], o=[Y("MAAŞ: 40.000 LİRA", 960, 300, bo=84, r=GOLD), Y("20.000 İHTİYAÇ", 560, 470, bo=48, r=WH, bas=1.6), Y("12.000 İSTEK", 1000, 570, bo=48, r=WH, bas=2.6), Y("8.000 GELECEK", 1400, 470, bo=48, r=GRN, bas=3.6)]),
 V("Mantık çok basit", hv=["calculator desk", "calculation"], o=[Y("HER LİRANIN", 960, 360, bo=100, r=WH), Y("BİR ADRESİ VAR", 960, 520, bo=120, r=GOLD, bas=0.9)]),
 V("Bu kural seni", hv=["organized folders", "checklist"], o=[O("tik", 560, 410, b=1.3), Y("OTOMATİK HİZA", 1340, 410, bo=80, r=WH, bas=0.6)]),
 V("Bir not: bu oranlar", hv=["turkey istanbul city", "apartment rent"], o=[Y("KİRA YÜKSEKSE:", 960, 330, bo=70, r=WH), Y("İSTEKLERDEN KIS", 960, 480, bo=90, r=GOLD, bas=0.9), Y("%20'Yİ SIFIRLAMA", 960, 640, bo=60, r=GRN, bas=1.8)]),
])

SAHNE("Kural 2", K2, [
 V("İkinci kural: önce", hv=["pay yourself first", "salary transfer"], o=[Y("2", 380, 360, bo=280, r=GOLD), T("ÖNCE KENDİNE ÖDE", 1150, 360, GOLD, b=1.8)]),
 V("Çoğumuz maaş yatınca", hv=["shopping spree", "credit card shopping"], o=[Y("MAAŞ GELİR", 560, 330, bo=70, r=WH), A(760, 330, 1010, 330, bas=0.6), Y("HARCA", 1250, 330, bo=80, r=RED, bas=1.0), O("kasa", 960, 620, b=0.9, bas=2.0)]),
 V("Hiç kalmıyor", hv=["empty pocket", "empty wallet"], o=[O("bos_kasa", 960, 400, b=1.5), Y("HİÇ KALMIYOR", 960, 680, bo=96, r=RED, bas=0.8)]),
 V("Kuralı tersine çevir", hv=["salary payday", "bank transfer phone"], o=[Y("MAAŞ", 400, 400, bo=70, r=WH), A(560, 400, 760, 400, bas=0.5), O("kasa", 880, 400, b=0.9, bas=0.9), A(1020, 400, 1220, 400, bas=1.5), Y("SONRA HARCA", 1420, 400, bo=50, r=GOLD, bas=2.0)]),
 V("Mümkünse otomatik", hv=["phone banking app", "automatic payment"], o=[O("telefon", 560, 410, b=1.2), Y("OTOMATİK TALİMAT", 1340, 400, bo=60, r=GOLD, bas=0.7)]),
 V("Yüzde on da olsa", hv=["coins jar", "saving coins"], o=[N(10, 960, 340, bo=220, on="%", r=GRN), Y("DA OLSA FARK EDER", 960, 560, bo=64, r=WH, bas=1.0)]),
 V("Gözünün görmediği para", hv=["eyes closed", "locked safe"], o=[O("kilit", 560, 410, b=1.3), Y("GÖRMEDİĞİN PARA", 1340, 330, bo=60, r=WH, bas=0.6), Y("HARCANMAZ", 1340, 460, bo=96, r=GOLD, bas=1.2)]),
])

SAHNE("Kural 3", K3, [
 V("Üçüncü kural: acil", hv=["emergency fund", "umbrella rain"], o=[Y("3", 380, 360, bo=280, r=GOLD), T("ACİL DURUM FONU", 1150, 360, GOLD, b=1.8)]),
 V("Hayat düzenli görünür", hv=["calm city morning", "peaceful office"], o=[Y("HAYAT DÜZENLİ GÖRÜNÜR", 960, 400, bo=84, r=WH)]),
 V("Telefon bozulur", hv=["broken phone", "angry man phone"], o=[O("telefon_hata", 480, 410, b=1.2), Y("TELEFON BOZULUR", 1300, 330, bo=56, r=WH, bas=0.4), Y("İŞTEN ÇIKARILIRSIN", 1300, 440, bo=56, r=RED, bas=1.2), Y("SAĞLIK HARCAMASI", 1300, 550, bo=56, r=WH, bas=2.0)]),
 V("İşte o an", hv=["credit card debt", "worried man bills"], o=[O("kart", 560, 410, b=1.3), Y("FON YOKSA:", 1340, 330, bo=64, r=WH, bas=0.5), Y("KREDİ KARTI / BORÇ", 1340, 460, bo=56, r=RED, bas=1.2), O("carpi", 560, 410, b=1.3, bas=1.8)]),
 V("Kural şu: en az", hv=["calendar months", "calendar pages"], o=[O("takvim", 420, 400, b=1.1), N(6, 1140, 330, bo=230, son=" AY", r=GOLD, say=2.0), Y("3–6 AYLIK GİDER", 1140, 540, bo=64, r=WH, bas=1.2)]),
 V("Kira, market, faturalar", hv=["rent bills groceries", "household bills"], o=[Y("KİRA", 450, 400, bo=70, r=WH), Y("MARKET", 960, 400, bo=70, r=WH, bas=0.6), Y("FATURA", 1470, 400, bo=70, r=WH, bas=1.2)]),
 V("Bu para yatırım", hv=["safety net", "life jacket"], o=[O("kalkan", 560, 410, b=1.4), Y("YATIRIM DEĞİL,", 1340, 330, bo=72, r=WH, bas=0.5), Y("SİGORTA", 1340, 470, bo=110, r=GRN, bas=1.1)]),
 V("O yüzden ihtiyaç", hv=["bank vault", "safe money"], o=[Y("HEMEN ULAŞILABİLİR", 960, 340, bo=76, r=WH), Y("DEĞERİ DALGALANMAZ", 960, 500, bo=76, r=GOLD, bas=1.2)]),
 V("Diyelim ki aylık", hv=["counting money", "money savings"], o=[Y("AYLIK GİDER: 25.000", 960, 300, bo=70, r=WH), Y("HEDEF FON:", 960, 450, bo=60, r=GRI, bas=1.4), Y("75.000 – 150.000", 960, 580, bo=96, r=GOLD, bas=2.2)]),
])

SAHNE("Kural 4", K4, [
 V("Dördüncü kural: yetmeyen", hv=["expense tracking", "receipts"], o=[Y("4", 380, 360, bo=280, r=GOLD), T("TAKİP EDİLMEYEN PARA", 1150, 360, GOLD, b=1.5)]),
 V("Çoğumuz param yetmiyor", hv=["worried woman wallet", "stressed bills"], o=[Y("“PARAM YETMİYOR”", 960, 400, bo=96, r=RED)]),
 V("Ama bazen asıl", hv=["money disappearing", "coins falling"], o=[O("soru", 560, 410, b=1.5), Y("PARA NEREYE", 1340, 330, bo=76, r=WH, bas=0.5), Y("GİDİYOR?", 1340, 460, bo=110, r=GOLD, bas=1.0)]),
 V("Basit bir test", hv=["writing notebook", "pen paper"], o=[O("belge", 560, 410, b=1.4), T("BASİT TEST", 1340, 330, GOLD, b=1.4), Y("HARCAMALARI KÂĞIDA DÖK", 1340, 480, bo=44, r=WH, bas=1.0)]),
 V("Her biri için", hv=["thinking man", "man thinking"], o=[Y("“BİR AY DURDURSAM", 960, 340, bo=70, r=WH), Y("HAYATIM ALTÜST OLUR MU?”", 960, 470, bo=70, r=GOLD, bas=0.8)]),
 V("Cevap hayır", hv=["coffee takeaway", "fast food"], o=[O("carpi", 560, 410, b=1.3), Y("İHTİYAÇ DEĞİL,", 1340, 330, bo=72, r=RED, bas=0.5), Y("ALIŞKANLIK", 1340, 460, bo=100, r=GOLD, bas=1.1)]),
 V("Belki de kenara", hv=["small coins", "pocket change"], o=[Y("GÖRÜNMEYEN", 960, 340, bo=90, r=WH), Y("KÜÇÜK HARCAMALAR", 960, 500, bo=90, r=GOLD, bas=0.9)]),
])

SAHNE("Kural 5", K5, [
 V("Beşinci kural: yetmiş", hv=["time clock", "hourglass"], o=[Y("5", 380, 360, bo=280, r=GOLD), T("72 KURALI", 1150, 360, GOLD, b=2.0)]),
 V("Paranın ne zaman", hv=["money doubling", "coins stack growing"], o=[O("para_yigini", 560, 420, b=1.0), A(740, 420, 1000, 420, bas=0.8), O("para_yigini", 1250, 420, b=1.5, bas=1.4), Y("İKİYE KATLANMA", 960, 690, bo=70, r=GOLD, bas=2.0)]),
 V("Yıllık getiriyi yetmiş", hv=["calculator", "math numbers"], o=[Y("72 ÷ YILLIK GETİRİ", 960, 400, bo=96, r=GOLD)]),
 V("Yıllık yüzde sekiz", hv=["growth chart", "stock chart rising"], o=[Y("72 ÷ 8 =", 560, 340, bo=84, r=WH), N(9, 1330, 340, bo=170, son=" YIL", r=GRN, say=1.6), O("grafik_yukari", 960, 600, b=0.8, bas=1.6)]),
 V("Yüzde on ikiyle", hv=["stock market green", "graph growth"], o=[Y("72 ÷ 12 =", 560, 400, bo=84, r=WH), N(6, 1330, 400, bo=170, son=" YIL", r=GRN, say=1.2)]),
 V("Kolay, değil mi", hv=["easy simple", "man smiling"], o=[O("tik", 960, 400, b=1.5), Y("KOLAY DEĞİL Mİ?", 960, 680, bo=84, r=GOLD, bas=0.8)]),
 V("Bu kural, enflasyonu", hv=["inflation prices", "supermarket prices"], o=[O("market", 560, 410, b=1.3), T("ENFLASYON", 1340, 330, RED, b=1.5), Y("İÇİN DE İŞE YARIYOR", 1340, 480, bo=44, r=WH, bas=1.0)]),
 V("Diyelim ki yıllık", hv=["rising prices", "price tags"], o=[N(30, 960, 330, bo=220, on="%", r=RED), Y("YILLIK ENFLASYON (ÖRNEK)", 960, 540, bo=50, r=WH, bas=1.0)]),
 V("Parayı hiç değerlendirmeden", hv=["melting ice", "money melting"], o=[O("para_yigini", 560, 420, b=1.5), A(760, 420, 1000, 420, bas=0.6), O("para_yigini", 1220, 440, b=0.7, bas=1.2), Y("≈ 2,5 YILDA YARIYA", 960, 690, bo=70, r=RED, bas=1.8)]),
 V("Yani yastığın altındaki", hv=["pillow cash", "money under pillow"], o=[Y("YASTIK ALTINDAKİ PARA", 960, 340, bo=76, r=WH), Y("DURMUYOR, ERİYOR", 960, 500, bo=96, r=RED, bas=0.9)]),
 V("Burada rakam örnektir", hv=["statistics office", "documents data"], o=[T("RAKAM ÖRNEKTİR", 960, 330, GRI, b=1.3), Y("GÜNCEL ENFLASYON: TÜİK", 960, 520, bo=56, r=WH, bas=0.9)]),
])

SAHNE("Kural 6", K6, [
 V("Altıncı kural: borç", hv=["credit card", "credit cards"], o=[Y("6", 380, 360, bo=280, r=GOLD), T("BORÇ KURALI", 1150, 360, GOLD, b=1.8)]),
 V("Kredi kartı güvence", hv=["credit card swipe", "credit card payment"], o=[O("kart", 560, 410, b=1.4), Y("GÜVENCE DEĞİL,", 1340, 330, bo=72, r=WH, bas=0.5), Y("BORÇ", 1340, 460, bo=130, r=RED, bas=1.1)]),
 V("Asgari tutarı ödediğinde", hv=["bill payment", "paying bills"], o=[Y("ASGARİ ÖDEME", 560, 340, bo=72, r=WH), O("tik", 560, 540, b=0.7, bas=0.7), Y("KALAN BORCA FAİZ İŞLER", 1340, 400, bo=48, r=RED, bas=1.4), O("grafik_yukari", 1340, 560, b=0.7, bas=1.9)]),
 V("Kural basit: kartı", hv=["end of month calendar", "paid in full"], o=[Y("AY SONU", 560, 330, bo=80, r=WH), Y("TAMAMEN KAPAT", 1340, 330, bo=80, r=GRN, bas=0.8), O("tik", 960, 600, b=1.0, bas=1.4)]),
 V("Kapatamıyorsan", hv=["stop sign", "saying no"], o=[O("carpi", 560, 410, b=1.4), Y("KAPATAMIYORSAN,", 1340, 330, bo=60, r=WH, bas=0.4), Y("HARCAMAYI YAPMA", 1340, 450, bo=70, r=RED, bas=1.0)]),
 V("Taksitli alışverişte", hv=["installments shopping", "buying electronics"], o=[Y("TAKSİTLER", 960, 340, bo=96, r=WH), Y("GELİRİNİN MAKUL BİR", 960, 500, bo=60, r=GOLD, bas=0.9), Y("KISMINI GEÇMESİN", 960, 580, bo=60, r=GOLD, bas=1.2)]),
 V("Enflasyonlu ülkede", hv=["worried man calendar", "bills pressure"], o=[Y("BUGÜN SEni ZORLAYAN".upper(), 960, 340, bo=72, r=WH), Y("ÖDEME BİR GÜN", 960, 480, bo=72, r=RED, bas=0.9), Y("SIKIŞTIRABİLİR", 960, 600, bo=72, r=RED, bas=1.3)]),
])

SAHNE("Kural 7", K7, [
 V("Yedinci kural: erken", hv=["young person laptop", "sunrise start"], o=[Y("7", 380, 360, bo=280, r=GOLD), T("ERKEN BAŞLA", 1150, 360, GOLD, b=1.8)]),
 V("En güçlü kural", hv=["snowball", "rolling snow"], o=[O("kartopu", 960, 420, b=2.0), Y("BİLEŞİK GETİRİ", 960, 690, bo=80, r=GOLD, bas=0.8)]),
 V("Bileşik getiri dediğimiz", hv=["plant growing", "seed growth"], o=[O("bitki", 560, 410, b=1.5), Y("KAZANCIN DA", 1340, 330, bo=72, r=WH, bas=0.5), Y("KAZANÇ GETİRMESİ", 1340, 460, bo=72, r=GOLD, bas=1.0)]),
 V("Bir örnek: her", hv=["saving every month", "coins piggy bank"], o=[Y("HER AY 1.000 LİRA", 960, 330, bo=90, r=WH), Y("YILLIK %10 (VARSAYIM)", 960, 490, bo=64, r=GOLD, bas=1.2), T("GARANTİ DEĞİL", 960, 640, GRI, bas=2.2, b=1.0)]),
 V("Bu bir varsayım", hv=["calculator desk", "numbers calculation"], o=[T("VARSAYIM", 960, 380, GRI, b=1.6)]),
 V("On yılda cebinden", hv=["money growth chart", "savings chart"], o=[Y("10 YIL", 560, 300, bo=84, r=WH), Y("YATIRILAN 120.000", 560, 420, bo=44, r=GRI, bas=0.6), N(204845, 1330, 360, bo=120, son=" LİRA", r=GRN, bas=1.0, say=1.8), O("sutun", 560, 640, b=0.8, bas=0.4, veri=[0.15, 0.3, 0.5, 0.7, 1.0])]),
 V("Yirmi yılda iki", hv=["long term investment", "wealth growth"], o=[Y("20 YIL", 560, 300, bo=84, r=WH), Y("YATIRILAN 240.000", 560, 420, bo=44, r=GRI, bas=0.6), N(759369, 1330, 360, bo=120, son=" LİRA", r=GRN, bas=1.0, say=2.2), O("grafik_yukari", 960, 640, b=1.0, bas=0.8)]),
 V("Fark, yatırdığın", hv=["time hourglass", "clock ticking"], o=[O("saat", 560, 410, b=1.4), Y("FARK PARADAN", 1340, 330, bo=70, r=WH, bas=0.5), Y("DEĞİL, ZAMANDAN", 1340, 460, bo=76, r=GOLD, bas=1.1)]),
 V("Bu yüzden paran", hv=["start now", "sunrise running"], o=[Y("“PARAN ÇOKSA BAŞLA”", 960, 330, bo=76, r=RED), O("carpi", 960, 330, b=1.0, bas=1.0), Y("BAŞLA Kİ ZAMAN", 960, 540, bo=84, r=WH, bas=1.5), Y("SENİN İÇİN ÇALIŞSIN", 960, 660, bo=84, r=GOLD, bas=1.9)]),
])

SAHNE("Kapanış", KAP, [
 V("Kısaca özetleyelim", hv=["checklist notebook", "list items"], o=[Y("50/30/20 • ÖNCE KENDİNE ÖDE", 960, 280, bo=48, r=WH), Y("ACİL DURUM FONU • TAKİP", 960, 380, bo=48, r=WH, bas=1.6), Y("72 KURALI • BORÇ", 960, 480, bo=48, r=WH, bas=3.2), Y("ERKEN BAŞLA", 960, 600, bo=70, r=GOLD, bas=5.0)]),
 V("Bu yedi kuralın", hv=["checklist done", "tick list"], o=[Y("7 KURAL", 960, 330, bo=150, r=GOLD), Y("TEK BAŞINA ZENGİN ETMEZ", 960, 540, bo=64, r=WH, bas=0.9)]),
 V("Ama hepsi seni", hv=["path forest", "clear path"], o=[Y("AMA PLANSIZLIKTAN", 960, 340, bo=84, r=WH), Y("ÇIKARIR", 960, 500, bo=130, r=GRN, bas=0.9)]),
 V("Finansal özgürlük, çok", hv=["freedom sunset", "mountain peak"], o=[Y("ÖZGÜRLÜK = DAVRANIŞ", 960, 360, bo=90, r=GOLD), Y("ZAMAN + SABIR", 960, 540, bo=70, r=WH, bas=1.2)]),
 V("Bu bir genel", hv=["documents desk", "papers"], o=[T("GENEL BİLGİDİR", 960, 330, GRI, b=1.3), Y("YATIRIM TAVSİYESİ DEĞİLDİR", 960, 520, bo=56, r=WH, bas=0.8)]),
 V("Şimdi sana bir", hv=["question mark", "thinking"], o=[O("soru", 560, 410, b=1.6), Y("HANGİSİ SENDE", 1340, 330, bo=76, r=WH, bas=0.6), Y("EN EKSİK?", 1340, 470, bo=110, r=GOLD, bas=1.2)]),
 V("Yorumlara yaz", hv=["comments typing", "typing keyboard"], o=[Y("YORUMLARA YAZ", 960, 400, bo=130, r=GOLD)]),
 V("Bazen yıllardır aradığın", hv=["library books", "light bulb idea"], o=[O("ampul", 960, 380, b=1.6), Y("CEVAP BAZEN TEK SATIRDA", 960, 690, bo=60, r=WH, bas=1.0)]),
])

exec(open("uzun_kural_cizim.py", encoding="utf-8").read())
UYGULA(sahneler)

plan = {
    "id": "kural7", "kanal": "finans", "foto_on": "fon_",
    "baslik": "Keşke 20'li Yaşımda Bilseydim: Maaşın Neden Yetmiyor? 7 Para Kuralı",
    "aciklama": ("Maaş yatıyor, birkaç gün sonra bitiyor... Bu videoda ay sonunu getirememenin sebebini ve çözümünü 7 basit para kuralıyla anlatıyorum: "
                 "50/30/20 bütçe kuralı, önce kendine öde, acil durum fonu, harcamaları takip, 72 kuralı, borç kuralı ve bileşik getiri. Rakamlı, sade, hemen uygulanabilir.\n\n"
                 "👇 Hangi kural sende en eksik? Yorumlara yaz, birlikte konuşalım. Videoyu beğendiysen abone olmayı unutma.\n\n"
                 "📌 İçindekiler: 50/30/20 kuralı • Önce kendine öde • Acil durum fonu (kaç aylık gider?) • Takip edilmeyen para • 72 kuralı ile paranın ikiye katlanması • Kredi kartı ve borç kuralı • Erken başlamanın gücü (bileşik getiri)\n\n"
                 "⚠️ Videodaki getiri ve enflasyon rakamları örnektir, garanti değildir. Genel bilgidir; yatırım tavsiyesi değildir. Bazı görseller yapay zekâ ile üretilmiş ya da temsilîdir."),
    "etiketler": ["keşke 20'li yaşımda bilseydim", "para yönetimi", "maaş yetmiyor", "para biriktirme", "kişisel finans", "finansal özgürlük", "50 30 20 kuralı", "72 kuralı",
                  "acil durum fonu", "bileşik getiri", "borç yönetimi", "bütçe nasıl yapılır", "enflasyon", "birikim", "para dersi", "mgo finans"],
    "muzik": "merak", "sahne_bosluk": 0.3, "cumle_bosluk": 0.16, "soru_bosluk": 0.08, "whoosh": 0.0,
    "etiket_goster": False, "ilerleme_cubugu": False, "ses_kilit": False, "outro_sn": 8, "abone": False,
    "sahneler": sahneler,
    "yorum": "Bu yedi kuraldan hangisi sende en eksik? Ya da bu listeye sen hangi kuralı eklerdin? Yorumlara yaz.",
    "kapak": "kapak_aday/uzun_kural7_kapak.jpg",
}

# --- klip aramalarini sadelestir (Pixabay'de kisa ve somut aramalar sonuc verir; tum kelimeler etikette olmali)
_SADE = [("atm", ["atm"]), ("wallet", ["wallet"]), ("coin", ["coins"]), ("counting", ["counting money"]), ("piggy", ["piggy bank"]),
         ("calculator", ["calculator"]), ("credit card", ["credit card"]), ("shopping", ["shopping"]), ("grocery", ["supermarket"]),
         ("supermarket", ["supermarket"]), ("calendar", ["calendar"]), ("clock", ["clock"]), ("hourglass", ["hourglass"]),
         ("phone", ["smartphone"]), ("bill", ["bills"]), ("receipt", ["receipt"]), ("payslip", ["payroll"]), ("paycheck", ["payroll"]),
         ("notebook", ["notebook"]), ("writing", ["writing"]), ("checklist", ["checklist"]), ("stock", ["stock market"]),
         ("chart", ["graph"]), ("graph", ["graph"]), ("safe", ["safe"]), ("vault", ["vault"]), ("plant", ["plant"]),
         ("seed", ["seedling"]), ("snow", ["snowball"]), ("apartment", ["apartment"]), ("keys", ["keys"]), ("restaurant", ["restaurant"]),
         ("coffee", ["coffee"]), ("price", ["price"]), ("inflation", ["inflation"]), ("book", ["books"]), ("laptop", ["laptop"]),
         ("typing", ["typing"]), ("keyboard", ["keyboard"]), ("worried", ["stress"]), ("stressed", ["stress"]), ("money", ["cash", "money"]),
         ("cash", ["cash"]), ("bank", ["bank"]), ("salary", ["salary"]), ("transfer", ["bank"]), ("document", ["documents"]), ("paper", ["paper"]),
         ("walking", ["walking"]), ("thinking", ["thinking"]), ("rain", ["rain"]), ("stop", ["stop"])]
def _sade(sorgular):
    out = []
    for q in sorgular:
        ql = q.lower()
        for k, v in _SADE:
            if k in ql:
                for x in v:
                    if x not in out: out.append(x)
    for q in sorgular:
        if q not in out: out.append(q)
    return out[:5]
for _s in plan["sahneler"]:
    for _sh in _s["plan"]:
        if _sh.get("hv"):
            _sh["hv"] = _sade(_sh["hv"])
json.dump(plan, open("uzun_kural.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sahne", len(sahneler), "shots", sum(len(s["plan"]) for s in sahneler), "kelime", sum(len(" ".join(s["satirlar"]).split()) for s in sahneler))
