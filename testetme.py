import streamlit as st
import numpy as np
import cv2
from PIL import Image

st.set_page_config(page_title="Meyve Olgunluk Tespiti", layout="wide")
st.title("Meyve Olgunluk ve Bozulma Tespit Sistemi")

meyve = st.selectbox("Analiz edilecek meyveyi seçin:", ["Muz", "Domates"])
dosyalar = st.file_uploader(
    "Ham, olgun ve kararmış/çürük fotoğrafları seçip yükleyin",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True
)


def meyve_analiz_et(resim, meyve_turu):
    # --- 1. ÖN İŞLEME (Boyutlandırma + Medyan ve Gauss Filtresi) ---
    yukseklik, genislik = resim.shape[:2]
    yeni_genislik = 500
    yeni_yukseklik = int(yukseklik * (yeni_genislik / genislik))
    kucuk = cv2.resize(resim, (yeni_genislik, yeni_yukseklik), interpolation=cv2.INTER_LINEAR)

    medyan = cv2.medianBlur(kucuk, 5)
    temiz = cv2.GaussianBlur(medyan, (5, 5), 0)
    hsv = cv2.cvtColor(temiz, cv2.COLOR_RGB2HSV)

    # --- 2. OTOMATİK ARKA PLAN TESPİTİ (KENAR PARLAKLIK ANALİZİ) ---
    kenar_ust = np.mean(hsv[0:10, :, 2])
    kenar_alt = np.mean(hsv[-10:, :, 2])
    kenar_sol = np.mean(hsv[:, 0:10, 2])
    kenar_sag = np.mean(hsv[:, -10:, 2])
    kenar_parlaklik = (kenar_ust + kenar_alt + kenar_sol + kenar_sag) / 4

    if kenar_parlaklik < 100:
        zemin_tipi = "Koyu Arka Plan"
        siyah_zemin = cv2.inRange(hsv, np.array([0, 0, 0]), np.array([179, 255, 55]))
        renksiz_filigran = cv2.inRange(hsv, np.array([0, 0, 0]), np.array([179, 45, 255]))
        arka_plan = cv2.bitwise_or(siyah_zemin, renksiz_filigran)
    else:
        zemin_tipi = "Açık Arka Plan"
        arka_plan = cv2.inRange(hsv, np.array([0, 0, 140]), np.array([179, 45, 255]))

    ham_maske = cv2.bitwise_not(arka_plan)

    # Morfolojik Açma ve Kapama: (A o B) • B
    cekirdek = np.ones((7, 7), np.uint8)
    maske = cv2.morphologyEx(ham_maske, cv2.MORPH_OPEN, cekirdek)
    maske = cv2.morphologyEx(maske, cv2.MORPH_CLOSE, cekirdek)

    # --- 3. EN BÜYÜK BİLEŞEN + DELİK DOLDURMA (HOLE FILLING) ---
    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    dolu_maske = np.zeros_like(maske)

    if len(konturlar) > 0:
        en_buyuk_nesne = max(konturlar, key=cv2.contourArea)
        cv2.drawContours(dolu_maske, [en_buyuk_nesne], -1, 255, thickness=cv2.FILLED)

    maske = dolu_maske

    # Morfolojik Sınır Çıkarma: A - (A ⊖ B)
    asinmis = cv2.erode(maske, np.ones((5, 5), np.uint8), iterations=1)
    sinir = cv2.subtract(maske, asinmis)

    # --- 4. DÖRT BÖLGELİ HSV RENK ANALİZİ (HAM / GEÇİŞ / OLGUN / BOZUK) ---
    if meyve_turu == "Muz":
        gecis_adi = "Sarı-Yeşil (Geçiş)"
        olgun_adi = "Parlak Sarı (Olgun)"
        olgun_ikon = "🟡"

        koyu_kahve = cv2.inRange(hsv, np.array([0, 20, 0]), np.array([22, 255, 130]))
        benek = cv2.inRange(hsv, np.array([0, 50, 60]), np.array([17, 255, 175]))
        siyah = cv2.inRange(hsv, np.array([0, 0, 0]), np.array([179, 255, 65]))
        bozuk_maske = cv2.bitwise_or(cv2.bitwise_or(koyu_kahve, benek), siyah)

        yesil_maske = cv2.inRange(hsv, np.array([34, 35, 35]), np.array([90, 255, 255]))
        gecis_maske = cv2.inRange(hsv, np.array([26, 40, 60]), np.array([33, 255, 255]))
        olgun_maske = cv2.inRange(hsv, np.array([18, 50, 100]), np.array([25, 255, 255]))

    else:  # Domates
        gecis_adi = "Turuncu / Alacalı (Geçiş)"
        olgun_adi = "Canlı Kırmızı (Olgun)"
        olgun_ikon = "🔴"

        siyah_curuk = cv2.inRange(hsv, np.array([0, 0, 0]), np.array([179, 255, 50]))
        koyu_bordo_1 = cv2.inRange(hsv, np.array([0, 20, 40]), np.array([22, 255, 125]))
        koyu_bordo_2 = cv2.inRange(hsv, np.array([165, 20, 40]), np.array([179, 255, 125]))
        kuf_maske = cv2.inRange(hsv, np.array([0, 0, 50]), np.array([179, 65, 195]))

        bozuk_maske = cv2.bitwise_or(siyah_curuk, koyu_bordo_1)
        bozuk_maske = cv2.bitwise_or(bozuk_maske, koyu_bordo_2)
        bozuk_maske = cv2.bitwise_or(bozuk_maske, kuf_maske)

        yesil_maske = cv2.inRange(hsv, np.array([23, 35, 35]), np.array([90, 255, 255]))

        turuncu_gecis = cv2.inRange(hsv, np.array([9, 45, 90]), np.array([22, 255, 255]))
        soluk_kirmizi = cv2.inRange(hsv, np.array([0, 65, 110]), np.array([8, 165, 255]))
        gecis_maske = cv2.bitwise_or(turuncu_gecis, soluk_kirmizi)

        kirmizi_1 = cv2.inRange(hsv, np.array([0, 166, 120]), np.array([8, 255, 255]))
        kirmizi_2 = cv2.inRange(hsv, np.array([165, 130, 120]), np.array([179, 255, 255]))
        olgun_maske = cv2.bitwise_or(kirmizi_1, kirmizi_2)

    # Maskeleri sadece meyve alanıyla sınırla
    bozuk_maske = cv2.bitwise_and(bozuk_maske, maske)
    yesil_maske = cv2.bitwise_and(yesil_maske, maske)
    gecis_maske = cv2.bitwise_and(gecis_maske, maske)
    olgun_maske = cv2.bitwise_and(olgun_maske, maske)

    # Çakışmaları temizle (Öncelik: Bozuk > Yeşil > Geçiş > Olgun)
    yesil_maske = cv2.bitwise_and(yesil_maske, cv2.bitwise_not(bozuk_maske))

    kullanilan = cv2.bitwise_or(bozuk_maske, yesil_maske)
    gecis_maske = cv2.bitwise_and(gecis_maske, cv2.bitwise_not(kullanilan))

    kullanilan = cv2.bitwise_or(kullanilan, gecis_maske)
    olgun_maske = cv2.bitwise_and(olgun_maske, cv2.bitwise_not(kullanilan))

    # --- 5. PİKSEL SAYIMI VE MEYVEYE ÖZEL AĞIRLIKLI OLGUNLAŞMA HESABI ---
    yesil_px = cv2.countNonZero(yesil_maske)
    gecis_px = cv2.countNonZero(gecis_maske)
    olgun_px = cv2.countNonZero(olgun_maske)
    bozuk_px = cv2.countNonZero(bozuk_maske)

    toplam_px = yesil_px + gecis_px + olgun_px + bozuk_px

    if toplam_px == 0:
        return None

    yesil_oran = (yesil_px / toplam_px) * 100
    gecis_oran = (gecis_px / toplam_px) * 100
    olgun_oran = (olgun_px / toplam_px) * 100
    kararma_oran = (bozuk_px / toplam_px) * 100

    # Meyveye özel ağırlık ve eşik değerleri
    if meyve_turu == "Muz":
        # Muzda parlak sarı = 0.80, beneklenme/kararma = 1.0 puan
        olgunlasma_yuzdesi = (0.0 * yesil_oran) + (0.45 * gecis_oran) + (0.80 * olgun_oran) + (1.0 * kararma_oran)
        bozulma_esigi = 55     # %55 ve üzeri kararmada bozulmuş say
        asiri_olgun_esigi = 15 # %15 - %55 arası beneklenmede aşırı olgun say
        tam_olgun_esigi = 68
    else:
        # Domateste canlı kırmızı = 1.0, turuncu/alacalı = 0.50 puan
        olgunlasma_yuzdesi = (0.0 * yesil_oran) + (0.50 * gecis_oran) + (1.0 * olgun_oran) + (1.0 * kararma_oran)
        bozulma_esigi = 25     # %25 ve üzeri çürük/küfte bozulmuş say
        asiri_olgun_esigi = 12
        tam_olgun_esigi = 72

    # --- 6. SEVİYE KARARI ---
    if kararma_oran >= bozulma_esigi:
        seviye = "Seviye 5: Bozulmuş / Çürümüş"
        kutu_tipi = "error"
    elif kararma_oran >= asiri_olgun_esigi and olgunlasma_yuzdesi >= 55:
        seviye = "Seviye 4: Aşırı Olgun (Kararmaya Başlamış)"
        kutu_tipi = "warning"
    elif olgunlasma_yuzdesi < 35:
        seviye = "Seviye 1: Ham (Olgunlaşmamış)"
        kutu_tipi = "info"
    elif olgunlasma_yuzdesi < tam_olgun_esigi:
        seviye = "Seviye 2: Yarı Olgun (Olgunlaşıyor)"
        kutu_tipi = "info"
    else:
        seviye = "Seviye 3: Tam Olgun (Tüketime Uygun)"
        kutu_tipi = "success"

    return {
        "resim": kucuk,
        "zemin_tipi": zemin_tipi,
        "gecis_adi": gecis_adi,
        "olgun_adi": olgun_adi,
        "olgun_ikon": olgun_ikon,
        "yesil_oran": yesil_oran,
        "gecis_oran": gecis_oran,
        "olgun_oran": olgun_oran,
        "kararma_oran": kararma_oran,
        "olgunlasma_yuzdesi": olgunlasma_yuzdesi,
        "seviye": seviye,
        "kutu_tipi": kutu_tipi,
        "maske": maske,
        "sinir": sinir,
        "gecis_maske": gecis_maske,
        "bozuk_maske": bozuk_maske
    }


# --- SONUÇLARI YAN YANA GÖSTERME ---
if len(dosyalar) > 0:
    st.divider()
    sutunlar = st.columns(len(dosyalar))

    for i, dosya in enumerate(dosyalar):
        pil_resim = Image.open(dosya).convert("RGB")
        resim = np.array(pil_resim)
        sonuc = meyve_analiz_et(resim, meyve)

        with sutunlar[i]:
            st.subheader(dosya.name)

            if sonuc is None:
                st.warning("Bu fotoğrafta meyve algılanamadı.")
            else:
                st.image(sonuc["resim"], use_container_width=True)

                yuzde = int(round(sonuc["olgunlasma_yuzdesi"]))
                st.metric("Olgunlaşma Yüzdesi", f"%{yuzde}")
                st.progress(yuzde)

                if sonuc["kutu_tipi"] == "success":
                    st.success(sonuc["seviye"])
                elif sonuc["kutu_tipi"] == "warning":
                    st.warning(sonuc["seviye"])
                elif sonuc["kutu_tipi"] == "error":
                    st.error(sonuc["seviye"])
                else:
                    st.info(sonuc["seviye"])

                st.write(f"🟢 Yeşil (Ham): **%{sonuc['yesil_oran']:.1f}**")
                st.write(f"🟠 {sonuc['gecis_adi']}: **%{sonuc['gecis_oran']:.1f}**")
                st.write(f"{sonuc['olgun_ikon']} {sonuc['olgun_adi']}: **%{sonuc['olgun_oran']:.1f}**")
                st.write(f"🟤 Kararma / Küf / Leke: **%{sonuc['kararma_oran']:.1f}**")
                st.caption(f"Algılanan Zemin: {sonuc['zemin_tipi']}")

                with st.expander("Teknik Detaylar (Maskeler)"):
                    st.image(sonuc["maske"], caption="Meyve Maskesi", use_container_width=True)
                    st.image(sonuc["sinir"], caption="Morfolojik Sınır Çıkarma", use_container_width=True)
                    st.image(sonuc["gecis_maske"], caption="Geçiş (Yarı Olgun) Maskesi", use_container_width=True)
                    st.image(sonuc["bozuk_maske"], caption="Çürük / Kararma Maskesi", use_container_width=True)