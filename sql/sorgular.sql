-- =====================================================================
-- Satış Veri Analizi - İş Soruları ve SQL Sorguları
-- Veritabanı: SQLite (src/analiz.py CSV dosyalarından oluşturur)
-- Tablolar:
--   KNA1 (müşteriler), MARA (ürünler),
--   VBAK (sipariş başlıkları), VBAP (sipariş kalemleri)
-- Not: İptal edilen siparişler ciro hesaplarına dahil edilmez.
-- =====================================================================

-- name: genel_ozet
-- Soru 1: Genel tablo nedir? (toplam ciro, kâr, sipariş sayısı, iptal oranı)
SELECT
    ROUND(SUM(CASE WHEN k.DURUM <> 'İptal' THEN p.NETWR END), 0)                 AS toplam_ciro_tl,
    ROUND(SUM(CASE WHEN k.DURUM <> 'İptal' THEN p.NETWR - p.MALIYET END), 0)     AS toplam_kar_tl,
    ROUND(100.0 * SUM(CASE WHEN k.DURUM <> 'İptal' THEN p.NETWR - p.MALIYET END)
          / SUM(CASE WHEN k.DURUM <> 'İptal' THEN p.NETWR END), 1)               AS kar_marji_yuzde,
    COUNT(DISTINCT CASE WHEN k.DURUM <> 'İptal' THEN k.VBELN END)                AS siparis_sayisi,
    COUNT(DISTINCT CASE WHEN k.DURUM <> 'İptal' THEN k.KUNNR END)                AS aktif_musteri,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN k.DURUM = 'İptal' THEN k.VBELN END)
          / COUNT(DISTINCT k.VBELN), 1)                                          AS iptal_orani_yuzde
FROM VBAK k
JOIN VBAP p ON p.VBELN = k.VBELN;

-- name: aylik_ciro
-- Soru 2: Ciro aylara göre nasıl değişiyor? (trend ve mevsimsellik)
SELECT
    strftime('%Y-%m', k.ERDAT)          AS ay,
    ROUND(SUM(p.NETWR), 0)              AS ciro_tl,
    COUNT(DISTINCT k.VBELN)             AS siparis_sayisi
FROM VBAK k
JOIN VBAP p ON p.VBELN = k.VBELN
WHERE k.DURUM <> 'İptal'
GROUP BY ay
ORDER BY ay;

-- name: yillik_karsilastirma
-- Soru 3: 2026'nın ilk 11 ayı, 2025'in aynı dönemine göre ne kadar büyüdü?
SELECT
    strftime('%Y', k.ERDAT)             AS yil,
    ROUND(SUM(p.NETWR), 0)              AS ciro_tl,
    COUNT(DISTINCT k.VBELN)             AS siparis_sayisi,
    ROUND(SUM(p.NETWR) / COUNT(DISTINCT k.VBELN), 0) AS ortalama_siparis_tutari_tl
FROM VBAK k
JOIN VBAP p ON p.VBELN = k.VBELN
WHERE k.DURUM <> 'İptal'
  AND CAST(strftime('%m', k.ERDAT) AS INTEGER) <= 11
GROUP BY yil
ORDER BY yil;

-- name: kategori_performansi
-- Soru 4: Hangi ürün kategorisi en çok ciro ve kâr getiriyor?
SELECT
    m.MATKL                                             AS kategori,
    ROUND(SUM(p.NETWR), 0)                              AS ciro_tl,
    ROUND(SUM(p.NETWR - p.MALIYET), 0)                  AS kar_tl,
    ROUND(100.0 * SUM(p.NETWR - p.MALIYET) / SUM(p.NETWR), 1) AS kar_marji_yuzde
FROM VBAP p
JOIN VBAK k ON k.VBELN = p.VBELN
JOIN MARA m ON m.MATNR = p.MATNR
WHERE k.DURUM <> 'İptal'
GROUP BY kategori
ORDER BY ciro_tl DESC;

-- name: bolge_performansi
-- Soru 5: Bölgelere göre ciro ve ortalama teslimat süresi nasıl?
SELECT
    c.BOLGE                                                            AS bolge,
    COUNT(DISTINCT c.KUNNR)                                            AS musteri_sayisi,
    ROUND(SUM(p.NETWR), 0)                                             AS ciro_tl,
    ROUND(AVG(julianday(k.TESLIM_TARIHI) - julianday(k.ERDAT)), 1)     AS ort_teslim_gun
FROM VBAK k
JOIN VBAP p ON p.VBELN = k.VBELN
JOIN KNA1 c ON c.KUNNR = k.KUNNR
WHERE k.DURUM <> 'İptal'
GROUP BY bolge
ORDER BY ciro_tl DESC;

-- name: en_iyi_musteriler
-- Soru 6: En çok ciro yapan 10 müşteri kim ve toplam cirodaki payları ne?
WITH musteri_ciro AS (
    SELECT c.KUNNR, c.NAME1, c.ORT01, c.MUSTERI_TIPI, SUM(p.NETWR) AS ciro
    FROM VBAK k
    JOIN VBAP p ON p.VBELN = k.VBELN
    JOIN KNA1 c ON c.KUNNR = k.KUNNR
    WHERE k.DURUM <> 'İptal'
    GROUP BY c.KUNNR
)
SELECT
    KUNNR            AS musteri_no,
    NAME1            AS musteri,
    ORT01            AS sehir,
    MUSTERI_TIPI     AS tip,
    ROUND(ciro, 0)   AS ciro_tl,
    ROUND(100.0 * ciro / (SELECT SUM(ciro) FROM musteri_ciro), 1) AS ciro_payi_yuzde
FROM musteri_ciro
ORDER BY ciro DESC
LIMIT 10;

-- name: abc_analizi
-- Soru 7: ABC analizi - ürünlerin ne kadarı cironun büyük kısmını oluşturuyor?
-- A: cironun ilk %80'i, B: sonraki %15, C: kalan %5
WITH urun_ciro AS (
    SELECT m.MATNR, m.MAKTX, m.MATKL, SUM(p.NETWR) AS ciro
    FROM VBAP p
    JOIN VBAK k ON k.VBELN = p.VBELN
    JOIN MARA m ON m.MATNR = p.MATNR
    WHERE k.DURUM <> 'İptal'
    GROUP BY m.MATNR
),
kumulatif AS (
    SELECT *,
           100.0 * SUM(ciro) OVER (ORDER BY ciro DESC) / SUM(ciro) OVER () AS kumulatif_pay
    FROM urun_ciro
)
SELECT
    MATNR                        AS urun_no,
    MAKTX                        AS urun,
    MATKL                        AS kategori,
    ROUND(ciro, 0)               AS ciro_tl,
    ROUND(kumulatif_pay, 1)      AS kumulatif_pay_yuzde,
    CASE
        WHEN kumulatif_pay - 100.0 * ciro / (SELECT SUM(ciro) FROM urun_ciro) < 80 THEN 'A'
        WHEN kumulatif_pay - 100.0 * ciro / (SELECT SUM(ciro) FROM urun_ciro) < 95 THEN 'B'
        ELSE 'C'
    END                          AS abc_sinifi
FROM kumulatif
ORDER BY ciro DESC;

-- name: iskonto_etkisi
-- Soru 8: İskonto yapılan satışlarda kâr marjı ne kadar düşüyor?
SELECT
    CAST(ROUND(p.ISKONTO_ORANI * 100) AS INTEGER) || '%'           AS iskonto,
    COUNT(*)                                                       AS kalem_sayisi,
    ROUND(SUM(p.NETWR), 0)                                         AS ciro_tl,
    ROUND(100.0 * SUM(p.NETWR - p.MALIYET) / SUM(p.NETWR), 1)      AS kar_marji_yuzde
FROM VBAP p
JOIN VBAK k ON k.VBELN = p.VBELN
WHERE k.DURUM <> 'İptal'
GROUP BY p.ISKONTO_ORANI
ORDER BY p.ISKONTO_ORANI;
