# Mobil Eğitim Video Stüdyosu

Telefondan eğitim videoları hazırlamak için mobil öncelikli web uygulaması.

## Mevcut özellikler

- Mobil uyumlu sahne düzenleme arayüzü
- Fotoğraf/video seçimi ve tarayıcıda önizleme
- Sahne başına altyazı ve süre alanları
- Ses dosyası seçimi ve anlatım metni
- Sahne sıralama ve silme
- Proje ayarlarını tarayıcıda taslak olarak saklama
- Arayüzden kimlik doğrulamalı render API'sine medya yükleme
- Render işlemini takip etme ve MP4 indirme akışı
- FastAPI + FFmpeg ile 720p/1080p MP4 oluşturma prototipi
- GitHub Pages otomatik yayın iş akışı

## Yayınlama

GitHub deposunda Settings → Pages bölümünde Source olarak GitHub Actions seçin. main dalına yapılan her push sonrasında Pages iş akışı siteyi yayınlar.

## Render sunucusu

Render API'si backend klasöründedir. Kurulum ve gerekli environment secret ayarları için backend/README.md dosyasını okuyun.

**Güvenlik:** Gerçek API_TOKEN değerini GitHub'a veya herkese açık dosyalara koymayın. Sunucuyu herkese açmadan önce kalıcı kuyruk, kullanıcı doğrulama, hız/kota sınırları, dosya saklama ve otomatik temizleme tamamlanmalı. Şu anki backend üretim ortamı için hazır değildir.

## Bilinen sınırlar

- Web arayüzü sunucu bağlantısını destekler; ancak bunun çalışması için ayrı bir render sunucusu kurulup HTTPS üzerinden yayınlanmalıdır.
- Metin-only sahneler henüz MP4'e dönüştürülmez; her sahnede fotoğraf veya video gerekir.
- Otomatik Türkçe TTS, geçiş efektleri, pan/zoom ve fon müziği miksajı henüz yoktur.
- İş durumu bellekte tutulur; sunucu yeniden başlatılırsa devam eden işler ve durum bilgileri kaybolabilir.
- Medya dosyaları taslak kaydına dahil edilmez.

## Klasörler

- index.html — mobil web arayüzü
- manifest.webmanifest — PWA uygulama tanımı
- backend/main.py — FastAPI render API
- backend/Dockerfile — FFmpeg içeren konteyner
- backend/requirements.txt — Python bağımlılıkları
- backend/.env.example — örnek ortam değişkenleri
- backend/README.md — backend kurulum ve sınırları
- .github/workflows/pages.yml — GitHub Pages yayınlama iş akışı
