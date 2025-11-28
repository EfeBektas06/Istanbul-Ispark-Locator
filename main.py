import pandas as pd
from geopy.distance import geodesic
from geopy.geocoders import Nominatim
import folium
import warnings
import os
import ssl  # İNTERNET BAĞLANTISI İÇİN EKLENDİ

# 1. AYARLAR
warnings.filterwarnings("ignore")

print("-" * 50)
print(" İSPARK OTOPARK BULUCU (SSL FIX)")
print("-" * 50)

# Dosya Kontrolü
if not os.path.exists('ispark.csv'):
    print(" HATA: 'ispark.csv' dosyası klasörde yok!")
    exit()

# --- VERİ OKUMA ---
print(" Veri okunuyor...")
try:
    df = pd.read_csv('ispark.csv', sep=';', encoding='utf-8-sig', on_bad_lines='skip')
    if len(df.columns) < 2:
        df = pd.read_csv('ispark.csv', sep=',', encoding='utf-8-sig', on_bad_lines='skip')

    df.columns = df.columns.str.strip()

    # Sütunları bul
    lat_col = next((col for col in df.columns if 'LAT' in col.upper()), None)
    lon_col = next((col for col in df.columns if 'LON' in col.upper()), None)
    name_col = df.columns[0]

    if not lat_col or not lon_col:
        print(" HATA: Enlem/Boylam sütunları bulunamadı.")
        exit()

    # Sayıya çevir
    df[lat_col] = pd.to_numeric(df[lat_col].astype(str).str.replace(',', '.'), errors='coerce')
    df[lon_col] = pd.to_numeric(df[lon_col].astype(str).str.replace(',', '.'), errors='coerce')

    # Temizle
    df = df.dropna(subset=[lat_col, lon_col])
    print(f" {len(df)} otopark verisi hafızaya alındı.")

except Exception as e:
    print(f" Veri Okuma Hatası: {e}")
    exit()

# 2. KULLANICI GİRİŞİ
print("\nKonum Seçimi:")
print("1. Adres Yazarak (Örn: Kadıköy)")
print("2. Koordinat Girerek")
secim = input("Seçim (1 veya 2): ")

kullanici_konumu = None

if secim == '1':
    adres = input("Semt/İlçe Adı: ")
    print(" Adres servisine bağlanılıyor...")

    try:
        # --- SSL YAMASI BURADA ---
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        geolocator = Nominatim(user_agent="ispark_project_final", ssl_context=ctx, timeout=10)
        lokasyon = geolocator.geocode(f"{adres}, İstanbul")

        if lokasyon:
            kullanici_konumu = (lokasyon.latitude, lokasyon.longitude)
            print(f" Bulundu: {lokasyon.address}")
            print(f"   Koordinat: {kullanici_konumu}")
        else:
            print("⚠ Adres bulunamadı. Lütfen '2'ye basıp manuel girin.")
            exit()
    except Exception as e:
        print(f" Bağlantı Hatası: {e}")
        print("Lütfen 2. seçeneği (Manuel Koordinat) deneyin.")
        exit()

else:
    try:
        print("Örn Taksim: 41.0369, 28.9850")
        lat = float(input("Enlem: ").replace(',', '.'))
        lon = float(input("Boylam: ").replace(',', '.'))
        kullanici_konumu = (lat, lon)
    except:
        print("Hatalı sayı girişi!")
        exit()

# 3. HESAPLAMA
print("\n En yakın otoparklar hesaplanıyor...")


def mesafe_bul(row):
    try:
        lat = float(row[lat_col])
        lon = float(row[lon_col])
        if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
            return None
        return geodesic(kullanici_konumu, (lat, lon)).km
    except:
        return None


df['Mesafe_KM'] = df.apply(mesafe_bul, axis=1)

# Sırala
df = df.dropna(subset=['Mesafe_KM'])
sonuc = df.sort_values(by='Mesafe_KM').head(5)

# 4. SONUÇ
if not sonuc.empty:
    print("\n" + "=" * 50)
    print(" EN YAKIN 5 OTOPARK")
    print("=" * 50)

    for idx, row in sonuc.iterrows():
        kapasite = row.get('CAPACITY_OF_PARK', '?')
        print(f"🅿 {row[name_col]}")
        print(f"    Mesafe: {row['Mesafe_KM']:.2f} km")
        print(f"    Kapasite: {kapasite}")
        print("-" * 30)

    # Harita
    print("\n🗺 Harita çiziliyor...")
    m = folium.Map(location=kullanici_konumu, zoom_start=14)

    folium.Marker(kullanici_konumu, icon=folium.Icon(color="red", icon="home"), tooltip="Ben").add_to(m)

    bounds = [kullanici_konumu]
    for idx, row in sonuc.iterrows():
        lat, lon = row[lat_col], row[lon_col]
        bounds.append([lat, lon])

        link = f"http://googleusercontent.com/maps.google.com/maps?q={lat},{lon}"

        html = f"""
        <div style="font-family:sans-serif; width:200px">
            <h4 style="color:blue">{row[name_col]}</h4>
            <hr>
            <b>Kapasite:</b> {int(row.get('CAPACITY_OF_PARK', 0))}<br>
            <b>Mesafe:</b> {row['Mesafe_KM']:.2f} km<br>
            <br>
            <a href="{link}" target="_blank">Yol Tarifi</a>
        </div>
        """

        etiket = f"{row[name_col]} ({int(row.get('CAPACITY_OF_PARK', 0))} Kap.)"

        folium.Marker(
            [lat, lon],
            popup=folium.Popup(html, max_width=300),
            tooltip=folium.Tooltip(etiket, permanent=True, direction='top'),
            icon=folium.Icon(color="blue", icon="parking", prefix='fa')
        ).add_to(m)

    m.fit_bounds(bounds)
    m.save("ispark_haritasi.html")
    print(" BAŞARILI! 'ispark_haritasi.html' dosyasına çift tıkla.")

else:
    print(" Hiçbir otopark bulunamadı. Koordinatları kontrol et.")
# 3. HESAPLAMA (DÜZELTİLMİŞ FONKSİYON)