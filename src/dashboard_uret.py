"""
sonuclar/ klasöründeki CSV dosyalarından etkileşimli bir satış panosu (index.html) üretir.
Veriler sayfanın içine gömülür; sayfa internet bağlantısı olmadan da veriyi gösterir
(grafikler için Chart.js CDN'den yüklenir). GitHub Pages ile yayınlanabilir.

Çalıştırma (önce analiz.py çalışmış olmalı):
    python src/dashboard_uret.py
"""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SONUC_DIR = ROOT / "sonuclar"
CIKTI = ROOT / "index.html"


def oku(ad: str) -> list[dict]:
    return pd.read_csv(SONUC_DIR / f"{ad}.csv").to_dict(orient="records")


def main():
    veri = {
        ad: oku(ad)
        for ad in [
            "genel_ozet", "aylik_ciro", "yillik_karsilastirma", "kategori_performansi",
            "bolge_performansi", "en_iyi_musteriler", "abc_analizi", "iskonto_etkisi",
        ]
    }
    sablon = (Path(__file__).parent / "dashboard_sablon.html").read_text(encoding="utf-8")
    html = sablon.replace("/*__VERI__*/null", json.dumps(veri, ensure_ascii=False))
    CIKTI.write_text(html, encoding="utf-8")
    print(f"Pano oluşturuldu: {CIKTI.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
