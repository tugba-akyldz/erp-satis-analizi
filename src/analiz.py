"""
Satış verisini SQLite veritabanına yükler, sql/sorgular.sql içindeki iş sorularını çalıştırır,
sonuçları sonuclar/ klasörüne CSV olarak kaydeder ve grafikler/ klasörüne grafikleri çizer.

Çalıştırma:
    python src/veri_uret.py   # (isteğe bağlı) örnek veriyi yeniden üretir
    python src/analiz.py
"""

import re
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SQL_FILE = ROOT / "sql" / "sorgular.sql"
SONUC_DIR = ROOT / "sonuclar"
GRAFIK_DIR = ROOT / "grafikler"
SONUC_DIR.mkdir(exist_ok=True)
GRAFIK_DIR.mkdir(exist_ok=True)

TABLOLAR = {
    "KNA1": "KNA1_musteriler.csv",
    "MARA": "MARA_malzemeler.csv",
    "VBAK": "VBAK_siparis_baslik.csv",
    "VBAP": "VBAP_siparis_kalem.csv",
}

ANA_RENK = "#2f5d8a"
IKINCI_RENK = "#e08a3c"
plt.rcParams.update({
    "figure.dpi": 120,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.titlesize": 13,
    "font.size": 10,
})


def tl(x, _pos=None):
    """Grafik eksenleri için okunabilir TL biçimi (ör. 1,2 Mn)."""
    if abs(x) >= 1_000_000:
        return f"{x / 1_000_000:,.1f} Mn".replace(".", ",")
    if abs(x) >= 1_000:
        return f"{x / 1_000:,.0f} B"
    return f"{x:,.0f}"


def veritabani_olustur() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    for tablo, dosya in TABLOLAR.items():
        pd.read_csv(DATA_DIR / dosya).to_sql(tablo, conn, index=False)
    return conn


def sorgulari_oku() -> dict[str, str]:
    """sorgular.sql dosyasını '-- name: ...' etiketlerine göre ayırır."""
    metin = SQL_FILE.read_text(encoding="utf-8")
    parcalar = re.split(r"^-- name:\s*(\w+)\s*$", metin, flags=re.MULTILINE)
    return {parcalar[i]: parcalar[i + 1].strip() for i in range(1, len(parcalar), 2)}


def kaydet(fig, ad):
    fig.tight_layout()
    fig.savefig(GRAFIK_DIR / f"{ad}.png")
    plt.close(fig)


def grafik_aylik(df):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.plot(df["ay"], df["ciro_tl"], color=ANA_RENK, linewidth=2.2, marker="o", markersize=4)
    ax.set_title("Aylık ciro (TL)")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(tl))
    ax.set_ylim(bottom=0)
    ax.set_xticks(range(0, len(df), 2))
    ax.set_xticklabels(df["ay"][::2], rotation=45, ha="right")
    ax.grid(axis="y", alpha=0.3)
    kaydet(fig, "1_aylik_ciro")


def grafik_kategori(df):
    df = df.sort_values("ciro_tl")
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(df["kategori"], df["ciro_tl"], color=ANA_RENK)
    for bar, marj in zip(bars, df["kar_marji_yuzde"]):
        ax.text(bar.get_width(), bar.get_y() + bar.get_height() / 2,
                f"  marj %{marj:.1f}".replace(".", ","), va="center", fontsize=9, color="#444")
    ax.set_title("Kategorilere göre ciro ve kâr marjı")
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(tl))
    ax.set_xlim(right=df["ciro_tl"].max() * 1.25)
    kaydet(fig, "2_kategori_ciro_marj")


def grafik_bolge(df):
    df = df.sort_values("ciro_tl")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    ax1.barh(df["bolge"], df["ciro_tl"], color=ANA_RENK)
    ax1.set_title("Bölgelere göre ciro")
    ax1.xaxis.set_major_formatter(mtick.FuncFormatter(tl))
    ax2.barh(df["bolge"], df["ort_teslim_gun"], color=IKINCI_RENK)
    ax2.set_title("Ortalama teslimat süresi (gün)")
    for i, v in enumerate(df["ort_teslim_gun"]):
        ax2.text(v, i, f" {v:.1f}".replace(".", ","), va="center", fontsize=9)
    kaydet(fig, "3_bolge_ciro_teslimat")


def grafik_abc(df):
    renk = {"A": ANA_RENK, "B": IKINCI_RENK, "C": "#b0b0b0"}
    fig, ax = plt.subplots(figsize=(10, 4.5))
    x = range(len(df))
    ax.bar(x, df["ciro_tl"], color=[renk[s] for s in df["abc_sinifi"]])
    ax.set_ylabel("Ciro (TL)")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(tl))
    ax2 = ax.twinx()
    ax2.plot(x, df["kumulatif_pay_yuzde"], color="#222", marker="o", markersize=3, linewidth=1.5)
    ax2.axhline(80, color="#999", linestyle="--", linewidth=1)
    ax2.axhline(95, color="#999", linestyle=":", linewidth=1)
    ax2.set_ylim(0, 105)
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax2.spines["right"].set_visible(True)
    ax.set_xticks([])
    ax.set_xlabel("Ürünler (cirosu en yüksekten düşüğe)")
    sayilar = df["abc_sinifi"].value_counts()
    ax.set_title(f"ABC analizi: A={sayilar.get('A', 0)} ürün, B={sayilar.get('B', 0)}, C={sayilar.get('C', 0)}")
    kaydet(fig, "4_abc_analizi")


def main():
    conn = veritabani_olustur()
    sonuclar = {}
    for ad, sorgu in sorgulari_oku().items():
        df = pd.read_sql_query(sorgu, conn)
        df.to_csv(SONUC_DIR / f"{ad}.csv", index=False)
        sonuclar[ad] = df
        print(f"\n=== {ad} ===")
        print(df.to_string(index=False))

    grafik_aylik(sonuclar["aylik_ciro"])
    grafik_kategori(sonuclar["kategori_performansi"])
    grafik_bolge(sonuclar["bolge_performansi"])
    grafik_abc(sonuclar["abc_analizi"])
    print(f"\nGrafikler kaydedildi: {GRAFIK_DIR}")


if __name__ == "__main__":
    main()
