# İstanbul İSPARK Lokasyon Analizi ve Rota Asistanı 

Bu proje, **İBB Açık Veri Portalı**'ndan alınan gerçek zamanlı otopark verilerini kullanarak, kullanıcı konumuna en yakın otoparkları analiz eden ve interaktif bir harita üzerinde görselleştiren bir **Konum Tabanlı Karar Destek Sistemi**dir.

##  Projenin Amacı
* **Coğrafi Analiz (GIS):** Enlem ve Boylam verilerini işleyerek Geodesic (Kuş Uçuşu) mesafe hesaplamaları yapmak.
* **Veri Temizleme:** Gerçek dünyadaki kirli veriyi (hatalı koordinatlar, format sorunları) Python ile temizlemek.
* **Görselleştirme:** Sonuçları kapasite ve detayların olduğu interaktif bir harita (Dashboard) olarak sunmak.
* **Akıllı Adres Çözümleme:** Kullanıcının girdiği semt ismini (Örn: "Kadıköy") otomatik olarak koordinata çevirmek (Geocoding).

##  Kullanılan Teknolojiler
* **Python 3.x**
* **Pandas:** Büyük veri setinin işlenmesi ve temizlenmesi.
* **Geopy:** Koordinat matematiği ve mesafe hesabı.
* **Folium:** Harita görselleştirme.
* **Nominatim API:** Adres - Koordinat dönüşümü.

##  Nasıl Çalışır?
1. Program `ispark.csv` dosyasındaki 700+ otopark verisini okur ve temizler.
2. Kullanıcıdan adres veya koordinat alır.
3. Arka planda tüm otoparkların kullanıcıya olan mesafesini hesaplar.
4. En uygun 5 adayı belirleyip `ispark_haritasi.html` dosyasını oluşturur.
5. Her otopark için Google Maps yol tarifi linki üretir.

---
*Geliştirici: [Senin Adın]*