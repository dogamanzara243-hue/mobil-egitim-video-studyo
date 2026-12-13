# Mobil Eğitim Video Stüdyosu

Telefondan eğitim videoları hazırlamak için mobil öncelikli web uygulaması.

## Şu anki sürüm
- Mobil uyumlu sahne düzenleme arayüzü
- Fotoğraf/video seçimi ve tarayıcıda önizleme
- Sahne başına altyazı ve süre alanları
- Ses dosyası ve anlatım metni alanı
- Sahne sıralama ve silme
- Proje ayarlarını tarayıcıda taslak olarak kaydetme
- FastAPI + FFmpeg ile ilk sunucu taraflı MP4 oluşturma prototipi

## Önemli durum
Web arayüzü henüz render API'sine bağlanmadı. Backend de henüz internete açık bir sunucuya dağıtılmadı. Güvenlik, kullanıcı doğrulama, kota, kalıcı iş kuyruğu ve dosya temizliği tamamlanmadan API'yi herkese açık şekilde yayınlamayın.

## Klasörler
- index.html — mobil web arayüzü
- manifest.webmanifest — PWA uygulama tanımı
- backend/main.py — FastAPI render API prototipi
- backend/Dockerfile — FFmpeg içeren konteyner imajı
- backend/requirements.txt — Python bağımlılıkları
- backend/README.md — API uçları, çalıştırma ve sınırlamalar

## Yol haritası
1. API güvenliği, kullanıcı erişimi ve yükleme kotaları
2. Arayüzden medya dosyalarını API'ye gönderme
3. İşlem durumunu takip etme ve MP4 indirme
4. Kalıcı depolama, kuyruk ve eski dosyaları temizleme
5. Ses seviyesi, fon müziği ve sahne geçişleri
6. Türkçe TTS ve gelişmiş altyazı düzenleme

## Medya ve gizlilik
Mevcut web sürümü medya dosyalarını sunucuya yüklemez. Taslak kaydı yalnızca metin ve sahne ayarlarını içerir. Render API'si ayrı bir prototiptir.
