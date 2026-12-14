"""
SAP SD (Satış ve Dağıtım) modülündeki tablolara benzeyen örnek (sentetik) veri üretir.

Üretilen tablolar (SAP'deki karşılıklarıyla):
    KNA1  -> Müşteri ana verisi
    MARA  -> Malzeme (ürün) ana verisi
    VBAK  -> Satış siparişi başlık verisi
    VBAP  -> Satış siparişi kalem verisi

Veriler gerçek değildir; analiz pratiği için rastgele ama gerçekçi kurallarla üretilir.
Aynı sonuçların tekrar elde edilebilmesi için rastgelelik sabit bir tohumla (seed) başlatılır.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# KNA1 - Müşteriler
# ---------------------------------------------------------------------------
SEHIRLER = {
    # şehir: (bölge, seçilme ağırlığı)
    "İstanbul": ("Marmara", 30), "Bursa": ("Marmara", 8), "Kocaeli": ("Marmara", 6),
    "Ankara": ("İç Anadolu", 14), "Konya": ("İç Anadolu", 5), "Kayseri": ("İç Anadolu", 3),
    "İzmir": ("Ege", 10), "Manisa": ("Ege", 3), "Denizli": ("Ege", 3),
    "Antalya": ("Akdeniz", 5), "Adana": ("Akdeniz", 4), "Mersin": ("Akdeniz", 3),
    "Samsun": ("Karadeniz", 3), "Trabzon": ("Karadeniz", 2), "Zonguldak": ("Karadeniz", 2),
    "Gaziantep": ("Güneydoğu Anadolu", 4), "Diyarbakır": ("Güneydoğu Anadolu", 2),
    "Erzurum": ("Doğu Anadolu", 2), "Malatya": ("Doğu Anadolu", 1),
}
MUSTERI_TIPLERI = ["Toptancı", "Perakende", "Kurumsal"]
UNVAN_EKLERI = ["Ticaret A.Ş.", "Ltd. Şti.", "Sanayi A.Ş.", "Market", "Yapı Market", "Gıda A.Ş."]
ISIM_KOKLERI = [
    "Anadolu", "Yıldız", "Kuzey", "Ege", "Doğa", "Marmara", "Akdeniz", "Toros", "Kaya",
    "Güneş", "Deniz", "Bereket", "Umut", "Çınar", "Ufuk", "Atlas", "Zirve", "Lider",
    "Kartal", "Pınar", "Selin", "Mavi", "Özgür", "Yeni", "Altın",
]

N_MUSTERI = 150
sehir_adlari = list(SEHIRLER)
agirliklar = np.array([SEHIRLER[s][1] for s in sehir_adlari], dtype=float)
agirliklar /= agirliklar.sum()

musteri_sehir = rng.choice(sehir_adlari, size=N_MUSTERI, p=agirliklar)
kna1 = pd.DataFrame({
    "KUNNR": [f"C{100000 + i}" for i in range(N_MUSTERI)],  # müşteri numarası
    "NAME1": [
        f"{rng.choice(ISIM_KOKLERI)} {rng.choice(UNVAN_EKLERI)}" for _ in range(N_MUSTERI)
    ],
    "ORT01": musteri_sehir,  # şehir
    "BOLGE": [SEHIRLER[s][0] for s in musteri_sehir],
    "MUSTERI_TIPI": rng.choice(MUSTERI_TIPLERI, size=N_MUSTERI, p=[0.3, 0.5, 0.2]),
})

# Her müşteriye bir "sipariş sıklığı" ağırlığı ver: az sayıda müşteri çok sipariş verir (gerçek hayattaki gibi)
musteri_agirlik = rng.pareto(1.6, N_MUSTERI) + 0.2
musteri_agirlik *= np.where(kna1["MUSTERI_TIPI"] == "Kurumsal", 2.0, 1.0)
musteri_agirlik /= musteri_agirlik.sum()

# ---------------------------------------------------------------------------
# MARA - Malzemeler
# ---------------------------------------------------------------------------
KATEGORILER = {
    # kategori: (ürün listesi, fiyat aralığı TL, kâr marjı aralığı)
    "Temizlik": (["Çamaşır Deterjanı 5 kg", "Bulaşık Deterjanı 1 L", "Yüzey Temizleyici",
                  "Çamaşır Suyu 4 L", "Sıvı Sabun 3 L", "Yumuşatıcı 5 L"], (80, 450), (0.18, 0.30)),
    "Kağıt Ürünleri": (["Tuvalet Kağıdı 32'li", "Kağıt Havlu 12'li", "Peçete 100'lü",
                        "A4 Fotokopi Kağıdı", "Islak Mendil 3'lü"], (60, 380), (0.12, 0.22)),
    "Gıda": (["Ayçiçek Yağı 5 L", "Pirinç 5 kg", "Makarna 20'li Koli", "Toz Şeker 5 kg",
              "Çay 1 kg", "Un 10 kg", "Mercimek 5 kg"], (90, 650), (0.08, 0.16)),
    "İçecek": (["Su 12'li Koli", "Maden Suyu 24'lü", "Meyve Suyu 12'li", "Gazlı İçecek 12'li",
                "Türk Kahvesi 1 kg"], (70, 900), (0.15, 0.28)),
    "Kişisel Bakım": (["Şampuan 700 ml", "Diş Macunu 3'lü", "Duş Jeli 750 ml",
                       "Deodorant", "El Kremi"], (50, 300), (0.25, 0.40)),
}
mara_satirlari = []
malz_no = 200000
for kategori, (urunler, (fmin, fmax), (mmin, mmax)) in KATEGORILER.items():
    for urun in urunler:
        fiyat = round(float(rng.uniform(fmin, fmax)), 2)
        marj = float(rng.uniform(mmin, mmax))
        mara_satirlari.append({
            "MATNR": f"M{malz_no}",  # malzeme numarası
            "MAKTX": urun,           # malzeme tanımı
            "MATKL": kategori,       # mal grubu (kategori)
            "BIRIM_FIYAT": fiyat,
            "BIRIM_MALIYET": round(fiyat * (1 - marj), 2),
        })
        malz_no += 1
mara = pd.DataFrame(mara_satirlari)

# Ürün popülerliği: bazı ürünler çok daha fazla satar (ABC analizinde fark görünsün diye)
urun_agirlik = rng.pareto(1.2, len(mara)) + 0.1
urun_agirlik /= urun_agirlik.sum()

# ---------------------------------------------------------------------------
# VBAK / VBAP - Satış siparişleri
# ---------------------------------------------------------------------------
BASLANGIC = pd.Timestamp("2025-01-01")
BITIS = pd.Timestamp("2026-11-30")
gunler = pd.date_range(BASLANGIC, BITIS, freq="D")

# Mevsimsellik: kış aylarında ve aralıkta talep artar, yaz başında düşer; yıllık hafif büyüme
ay_carpani = {1: 1.10, 2: 0.95, 3: 1.00, 4: 0.95, 5: 0.90, 6: 0.85,
              7: 0.85, 8: 0.90, 9: 1.05, 10: 1.10, 11: 1.15, 12: 1.30}
gun_agirlik = np.array([
    ay_carpani[g.month] * (1 + 0.12 * (g - BASLANGIC).days / 365) * (0.35 if g.dayofweek == 6 else 1.0)
    for g in gunler
])
gun_agirlik /= gun_agirlik.sum()

N_SIPARIS = 4000
siparis_tarihleri = np.sort(rng.choice(gunler, size=N_SIPARIS, p=gun_agirlik))
siparis_musteri = rng.choice(kna1["KUNNR"], size=N_SIPARIS, p=musteri_agirlik)

# Bölgeye göre teslimat süresi (gün): merkeze uzak bölgelerde daha uzun
bolge_teslim = {"Marmara": 2, "İç Anadolu": 3, "Ege": 3, "Akdeniz": 4,
                "Karadeniz": 4, "Güneydoğu Anadolu": 5, "Doğu Anadolu": 6}
musteri_bolge = kna1.set_index("KUNNR")["BOLGE"]

vbak_satirlari, vbap_satirlari = [], []
for i, (tarih, kunnr) in enumerate(zip(siparis_tarihleri, siparis_musteri)):
    vbeln = f"S{5000000 + i}"  # satış belgesi numarası
    bolge = musteri_bolge[kunnr]
    iptal = rng.random() < 0.04
    teslim_gun = max(1, int(rng.poisson(bolge_teslim[bolge])))
    vbak_satirlari.append({
        "VBELN": vbeln,
        "ERDAT": pd.Timestamp(tarih).date(),                                     # oluşturulma tarihi
        "KUNNR": kunnr,
        "TESLIM_TARIHI": None if iptal else (pd.Timestamp(tarih) + pd.Timedelta(days=teslim_gun)).date(),
        "DURUM": "İptal" if iptal else "Teslim Edildi",
    })
    kalem_sayisi = int(rng.integers(1, 6))
    secilen = rng.choice(len(mara), size=kalem_sayisi, replace=False, p=urun_agirlik)
    for k, idx in enumerate(secilen, start=1):
        urun = mara.iloc[idx]
        miktar = int(rng.integers(5, 120))
        iskonto = float(rng.choice([0, 0, 0, 0.05, 0.10]))  # çoğu siparişte iskonto yok
        fiyat = urun["BIRIM_FIYAT"] * (1 - iskonto)
        vbap_satirlari.append({
            "VBELN": vbeln,
            "POSNR": k * 10,          # kalem numarası (SAP'de 10, 20, 30... diye gider)
            "MATNR": urun["MATNR"],
            "KWMENG": miktar,         # sipariş miktarı
            "ISKONTO_ORANI": iskonto,
            "NETWR": round(fiyat * miktar, 2),                       # net tutar (TL)
            "MALIYET": round(urun["BIRIM_MALIYET"] * miktar, 2),
        })

vbak = pd.DataFrame(vbak_satirlari)
vbap = pd.DataFrame(vbap_satirlari)

kna1.to_csv(DATA_DIR / "KNA1_musteriler.csv", index=False)
mara.to_csv(DATA_DIR / "MARA_malzemeler.csv", index=False)
vbak.to_csv(DATA_DIR / "VBAK_siparis_baslik.csv", index=False)
vbap.to_csv(DATA_DIR / "VBAP_siparis_kalem.csv", index=False)

print(f"KNA1: {len(kna1)} müşteri")
print(f"MARA: {len(mara)} malzeme")
print(f"VBAK: {len(vbak)} sipariş")
print(f"VBAP: {len(vbap)} sipariş kalemi")
