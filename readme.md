# Meyve Olgunluk ve Bozulma Tespit Sistemi

## 1. Projenin Amacı

Bu proje, sayısal görüntü işleme teknikleri kullanılarak
muz ve domateslerin olgunluk seviyelerinin analiz edilmesi
amacıyla geliştirilmiştir.

Sistem, kullanıcı tarafından yüklenen meyve fotoğraflarını
analiz ederek olgunlaşma yüzdesini hesaplamaktadır.

Ayrıca meyve yüzeyindeki kararma, lekelenme ve renk
değişimlerini değerlendirerek olgunluk seviyesi hakkında
bilgi vermektedir.

## 2. Kullanılan Teknolojiler

- Python
- OpenCV
- NumPy
- Streamlit
- Pillow

## 3. Kullanılan Sayısal Görüntü İşleme Yöntemleri

### Görüntü Ön İşleme

Görüntüler analiz öncesinde yeniden boyutlandırılmaktadır.

Gürültü azaltmak amacıyla:
- Medyan filtre
- Gauss filtresi

uygulanmaktadır.

### HSV Renk Uzayına Dönüştürme

RGB görüntüler HSV renk uzayına dönüştürülmektedir.

HSV renk uzayı kullanılarak meyvelerin yeşil, sarı,
turuncu, kırmızı ve koyu renkli bölgeleri analiz edilmektedir.

### Görüntü Bölütleme

Meyveler arka plandan ayrılmaktadır.

Bu işlemde:
- Renk tabanlı eşikleme
- Morfolojik açma
- Morfolojik kapama
- Kontur tespiti
- Maskeleme

yöntemleri kullanılmaktadır.

### Morfolojik İşlemler

Meyve maskesindeki küçük gürültüleri azaltmak ve
meyve bölgesini belirlemek için morfolojik işlemler
uygulanmaktadır.

Ayrıca erozyon işlemi kullanılarak meyvenin sınırları
çıkarılmaktadır.

## 4. Olgunluk Yüzdesinin Hesaplanması

Meyve yüzeyi dört farklı bölgeye ayrılmaktadır:

1. Ham (Yeşil)
2. Geçiş (Yarı Olgun)
3. Olgun
4. Bozulmuş / Kararmış

Her bölgedeki piksel sayısı hesaplanmaktadır.

Bölgelerin yüzdelik dağılımı, sınıflandırılmış toplam
piksel sayısına göre belirlenmektedir.

Meyve türüne özel ağırlıklandırma kullanılarak
tahmini olgunlaşma yüzdesi hesaplanmaktadır.

Bu hesaplama, görüntüdeki renk dağılımına dayanan
bir tahmindir; laboratuvar ortamında ölçülen biyolojik
olgunluk değerini ifade etmez.

## 5. Olgunluk Seviyeleri

Sistem meyveleri beş seviyede değerlendirmektedir:

- Seviye 1: Ham
- Seviye 2: Yarı Olgun
- Seviye 3: Tam Olgun
- Seviye 4: Aşırı Olgun
- Seviye 5: Bozulmuş / Çürümüş

Sınıflandırma, hesaplanan olgunlaşma yüzdesine ve
kararma oranına göre gerçekleştirilmektedir.

## 6. Desteklenen Meyveler

### Muz
Muzun yeşil, sarı ve kararmış bölgeleri analiz edilir.

### Domates
Domatesin yeşil, turuncu, kırmızı ve bozulmuş bölgeleri
analiz edilir.

## 7. Projenin Çalıştırılması

Öncelikle Python kurulu olmalıdır.

Gerekli kütüphaneleri yüklemek için terminalde:

```bash
python -m pip install -r requirements.txt
```

komutu çalıştırılır.

Ardından uygulamayı başlatmak için:

```bash
python -m streamlit run testetme.py
```

komutu kullanılır.

Uygulama tarayıcı üzerinden açılır.

## 8. Uygulamanın Kullanımı

1. Uygulama başlatılır.
2. Muz veya domates seçilir.
3. Analiz edilecek fotoğraflar yüklenir.
4. Görüntü işleme algoritmaları çalıştırılır.
5. Olgunlaşma yüzdesi hesaplanır.
6. Meyvenin olgunluk seviyesi gösterilir.
7. Teknik detaylar bölümünden görüntü maskeleri incelenebilir.

## 9. Proje Dosyaları

- testetme.py: Ana uygulama ve görüntü işleme kodları
- requirements.txt: Gerekli Python kütüphaneleri
- README.md: Proje açıklaması
- GörüntüİşlemeGörseller: Örnek meyve fotoğrafları

## 10. Sonuç

Bu projede sayısal görüntü işleme teknikleri kullanılarak
meyvelerin renk özelliklerine dayalı olgunluk analizi
gerçekleştirilmiştir.

Geliştirilen sistem, muz ve domates fotoğraflarındaki
görsel özellikleri değerlendirerek tahmini olgunlaşma
yüzdesini ve olgunluk seviyesini göstermektedir.