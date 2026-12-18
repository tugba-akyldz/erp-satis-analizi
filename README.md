# Satış Veri Analizi | SQL + Python

Bir toptan satış şirketinin 23 aylık satış verisini **SQL** ile sorgulayıp **Python** ile görselleştirdiğim, iş sorularına veriyle cevap veren bir analiz projesi.

> **Kısaca:** 2026'da ciro bir önceki yılın aynı dönemine göre **%9,7** büyüdü. Ancak **Gıda** kategorisi en çok satanlardan biri olmasına rağmen sadece **%6,7 kâr marjı** bırakıyor. Ayrıca cironun **%80'i** sadece **8 üründen** geliyor.

📊 **Etkileşimli pano:** https://tugba-akyldz.github.io/erp-satis-analizi/

[![Satış analizi panosu](grafikler/0_pano.png)](https://tugba-akyldz.github.io/erp-satis-analizi/)

## İçindekiler
- [Proje hakkında](#proje-hakkında)
- [Veri seti](#veri-seti)
- [İş soruları](#iş-soruları)
- [Bulgular](#bulgular)
- [Öneriler](#öneriler)
- [Proje yapısı](#proje-yapısı)
- [Nasıl çalıştırılır?](#nasıl-çalıştırılır)

## Proje hakkında
Bu projede bir veri analistinin günlük işini uçtan uca yaptım:

1. **Veri hazırlama:** Müşteri, ürün ve sipariş tablolarından oluşan ilişkisel bir veri seti
2. **SQL ile analiz:** `JOIN`, `GROUP BY`, `CASE WHEN`, `CTE (WITH)` ve **window function** (`SUM() OVER`) kullanan 8 iş sorusu
3. **Görselleştirme:** Python (pandas, matplotlib) ile grafikler ve etkileşimli bir web panosu (Chart.js)
4. **Yorumlama:** Bulgular ve iş önerileri

**Kullanılan araçlar:** SQL (SQLite) · Python · pandas · matplotlib

## Veri seti
Veri seti **sentetik** (örnek) bir veridir. Gerçek bir şirkete ait değildir. `src/veri_uret.py` ile, gerçek hayattaki satış davranışlarına benzeyecek kurallarla üretildi: mevsimsellik, yıllık büyüme, bazı müşterilerin ve ürünlerin diğerlerinden çok daha fazla satış yapması, bölgeye göre değişen teslimat süreleri, iptaller ve iskontolar.

Tablo yapısı, ERP sistemlerinde (SAP SD modülü) kullanılan satış tablolarından esinlenmiştir:

| Tablo | İçerik | Satır sayısı |
|---|---|---|
| `KNA1` | Müşteriler (şehir, bölge, müşteri tipi) | 150 |
| `MARA` | Ürünler (kategori, fiyat, maliyet) | 28 |
| `VBAK` | Sipariş başlıkları (tarih, müşteri, teslimat, durum) | 4.000 |
| `VBAP` | Sipariş kalemleri (ürün, miktar, iskonto, tutar) | 12.058 |

Dönem: **Ocak 2025 – Kasım 2026**. İptal edilen siparişler ciro hesaplarına dahil edilmedi.

## İş soruları
Tüm sorgular [`sql/sorgular.sql`](sql/sorgular.sql) dosyasında, sonuçlar [`sonuclar/`](sonuclar/) klasöründe.

1. Genel tablo nedir? (ciro, kâr, sipariş, iptal oranı)
2. Ciro aylara göre nasıl değişiyor?
3. 2026, 2025'in aynı dönemine göre ne kadar büyüdü?
4. Hangi kategori en çok ciro ve kâr getiriyor?
5. Bölgelere göre ciro ve teslimat süresi nasıl?
6. En çok ciro yapan 10 müşteri kim?
7. **ABC analizi:** Ürünlerin ne kadarı cironun büyük kısmını oluşturuyor?
8. İskonto, kâr marjını nasıl etkiliyor?

## Bulgular

### Genel tablo
| Toplam ciro | Toplam kâr | Kâr marjı | Sipariş | Aktif müşteri | İptal oranı |
|---|---|---|---|---|---|
| 222,0 Mn TL | 40,9 Mn TL | %18,4 | 3.842 | 150 | %4,0 |

### 1. Satışlar büyüyor ve aralıkta zirve yapıyor
![Aylık ciro](grafikler/1_aylik_ciro.png)

- 2026'nın ilk 11 ayında ciro, 2025'in aynı dönemine göre **%9,7** arttı (99,2 Mn → 108,8 Mn TL).
- Büyümenin kaynağı **sipariş sayısındaki artış** (+%10,1). Ortalama sipariş tutarı ise yaklaşık **57.600 TL**'de sabit kaldı.
- Satışlar **aralıkta zirve** yapıyor (Aralık 2025: 14,0 Mn TL), **haziran–ağustos** döneminde ise en düşük seviyede.

### 2. Gıda çok satıyor ama az kazandırıyor
![Kategori ciro ve marj](grafikler/2_kategori_ciro_marj.png)

- **Gıda**, cirosu en yüksek ikinci kategori (53,2 Mn TL), ama kâr marjı sadece **%6,7**.
- **Kişisel Bakım**, cirosu daha düşük olsa da **%27,3** marjla Gıda'nın **3 katından fazla kâr** bırakıyor (11,6 Mn TL'ye karşı 3,5 Mn TL).

### 3. Satışlar Marmara ve İç Anadolu'da yoğunlaşıyor, doğuda teslimat yavaş
![Bölge ciro ve teslimat](grafikler/3_bolge_ciro_teslimat.png)

- Cironun **%69**'u Marmara ve İç Anadolu'dan geliyor.
- Ortalama teslimat süresi Marmara'da **2,2 gün**, Doğu Anadolu'da ise **7,2 gün**, yani 3 katından fazla.

### 4. Müşteri ve ürün yoğunlaşması yüksek
![ABC analizi](grafikler/4_abc_analizi.png)

- **ABC analizi:** 28 üründen sadece **8'i (A sınıfı)** cironun yaklaşık **%80**'ini oluşturuyor. Son 10 ürün (C sınıfı) cironun yalnızca **%5**'ini getiriyor.
- **En iyi 10 müşteri** toplam cironun **%40,4**'ünü yapıyor. Tek bir müşteri (Kocaeli'deki kurumsal bir müşteri) cironun **%7,5**'ini oluşturuyor.

### 5. İskonto kârı hızla eritiyor
| İskonto | Kalem sayısı | Kâr marjı |
|---|---|---|
| %0 | 7.011 | %20,8 |
| %5 | 2.282 | %16,7 |
| %10 | 2.291 | %12,2 |

%10 iskonto, kâr marjını **8,6 puan** düşürüyor.

## Öneriler
1. **Gıda'da fiyatlamayı gözden geçirin:** Ciro katkısı yüksek ama marjı düşük. Fiyat güncellemesi veya tedarik maliyetinin pazarlığı kârı doğrudan artırır.
2. **Kişisel Bakım'ı büyütün:** En yüksek marjlı kategori. Kampanya ve raf payı için öncelik verilebilir.
3. **A sınıfı ürünlerin stoğunu garantiye alın:** 8 ürün cironun %80'ini taşıyor. Bu ürünlerde stok tükenmesi ciroya doğrudan yansır. C sınıfı ürünler ise portföyden çıkarılmak üzere değerlendirilebilir.
4. **Büyük müşteriye bağımlılığı azaltın:** İlk 10 müşteri cironun %40'ını yapıyor. Orta ölçekli müşterilere yönelik satış çalışması riski dağıtır.
5. **İskontoyu kurala bağlayın:** %10 iskonto marjı %12'ye düşürüyor. İskonto, minimum sipariş tutarına bağlanabilir.
6. **Doğu ve Güneydoğu'da lojistiği iyileştirin:** 5–7 günlük teslimat süresi, bu bölgelerdeki düşük satışın nedenlerinden biri olabilir. Bölgesel depo veya kargo anlaşması değerlendirilebilir.
7. **Yaz dönemine kampanya planlayın:** Haziran–ağustos satışları yıl ortalamasının altında.

## Proje yapısı
```
├── data/                   # CSV veri dosyaları (KNA1, MARA, VBAK, VBAP)
├── sql/sorgular.sql        # 8 iş sorusunun SQL sorguları
├── src/
│   ├── veri_uret.py        # Örnek veriyi üretir
│   ├── analiz.py           # Veriyi SQLite'a yükler, sorguları çalıştırır, grafikleri çizer
│   ├── dashboard_uret.py   # Sonuçlardan etkileşimli panoyu (index.html) üretir
│   └── dashboard_sablon.html
├── index.html              # Etkileşimli pano (GitHub Pages)
├── sonuclar/               # Her sorgunun sonucu (CSV)
├── grafikler/              # Grafikler (PNG)
└── requirements.txt
```

## Nasıl çalıştırılır?
```bash
git clone https://github.com/tugba-akyldz/erp-satis-analizi.git
cd erp-satis-analizi
pip install -r requirements.txt

python src/veri_uret.py   # (isteğe bağlı) veriyi yeniden üretir
python src/analiz.py      # sorguları çalıştırır, sonuçları ve grafikleri üretir
python src/dashboard_uret.py  # etkileşimli panoyu (index.html) üretir
```

## Hazırlayan
**Tuğba Akyıldız** · Yönetim Bilişim Sistemleri
[LinkedIn](https://www.linkedin.com/in/tu%C4%9Fba-aky%C4%B1ld%C4%B1z-a53209294) · [GitHub](https://github.com/tugba-akyldz)
