# Mobil Eğitim Video Stüdyosu

Telefondan eğitim videoları hazırlamak için mobil öncelikli web uygulaması.

## Mevcut özellikler

- Mobil uyumlu sahne düzenleme arayüzü
- Yapay zekâ görsel ve animasyon araçları için karakter tutarlılığı odaklı komut hazırlama atölyesi
- Görsel/video komutlarını telefonda hazırlama ve kopyalama
- Yalnızca mobil internet kullananlar için veri tasarrufu önerileri
- Fotoğraf/video seçimi ve tarayıcıda önizleme
- Sahne başına altyazı ve süre alanları
- Ses dosyası seçimi ve anlatım metni
- Sahne sıralama ve silme
- Proje ayarlarını tarayıcıda taslak olarak saklama
- Arayüzden kimlik doğrulamalı render API'sine medya yükleme
- Render işlemini takip etme ve MP4 indirme akışı
- FastAPI + FFmpeg ile 720p/1080p MP4 oluşturma prototipi
- GitHub Pages otomatik yayınlama iş akışı
- Render ücretsiz deneme servisi için Blueprint (render.yaml)

## Web uygulamasını yayınlama

GitHub deposunda Settings → Pages bölümünde Source olarak GitHub Actions seçin. main dalına yapılan her push sonrasında Pages iş akışı siteyi yayınlar.

Uygulama adresi:
https://dogamanzara243-hue.github.io/mobil-egitim-video-studyo/

## Ücretsiz render sunucusu

Render ücretsiz deneme kurulumu için:
1. https://render.com/ adresinde hesap açın ve GitHub hesabınızı bağlayın.
2. Render panelinde New → Blueprint seçin.
3. Bu depoyu seçin: https://github.com/dogamanzara243-hue/mobil-egitim-video-studyo
4. render.yaml ayarlarını inceleyip Blueprint'i oluşturun.
5. Servis dağıtımı bitince /health adresinde ffmpeg=true olduğunu doğrulayın.
6. Render servisinin Environment bölümünden oluşturulan API_TOKEN değerini alın.
7. Uygulamada Render API adresi alanına servis adresini, güvenlik anahtarı alanına API_TOKEN değerini girin.

Ayrıntılı talimatlar ve ücretsiz planın sınırlamaları için backend/README.md dosyasına bakın.

## AI üretim atölyesi

Arayüzdeki AI üretim atölyesi görsel ve animasyon araçlarına yapıştırılabilecek komutlar hazırlar. Bu özellik henüz bir AI sağlayıcısına otomatik bağlanmaz; görsel/video üretimi seçilen harici araçta yapılır. API anahtarı veya ücretli AI hesabı gerektirmez.

## Güvenlik ve bilinen sınırlar

Gerçek API_TOKEN değerini GitHub'a veya herkese açık dosyalara koymayın. Render ücretsiz servisleri 15 dakika trafik almadığında uykuya geçebilir; yerel dosyalar uyku, yeniden başlatma veya yeniden dağıtımda kaybolabilir. Ücretsiz servis uzun 10 dakikalık videolar için güvenilir bir üretim ortamı değildir. Önce 10–20 saniyelik deneme videosu kullanın ve sonucu hemen indirin. Hassas veya gizli materyal yüklemeyin.

Şu anki backend üretim ortamı için hazır değildir:
- İş durumu bellekte tutulur; sunucu yeniden başlatılırsa işler kaybolabilir.
- Kalıcı kuyruk, kullanıcı hesapları, kullanıcı başına kota, hız sınırı ve otomatik dosya temizliği henüz yoktur.
- Metin-only sahneler henüz MP4'e dönüştürülmez; her sahnede fotoğraf veya video gerekir.
- Otomatik Türkçe TTS, geçiş efektleri, pan/zoom ve fon müziği miksajı henüz yoktur.
- Medya dosyaları taslak kaydına dahil edilmez.

## Klasörler

- index.html — mobil web arayüzü
- manifest.webmanifest — PWA uygulama tanımı
- backend/main.py — FastAPI render API
- backend/Dockerfile — FFmpeg içeren konteyner
- backend/requirements.txt — Python bağımlılıkları
- backend/.env.example — örnek ortam değişkenleri
- backend/README.md — backend kurulum ve sınırları
- render.yaml — Render ücretsiz test servisi tanımı
- .github/workflows/pages.yml — GitHub Pages yayınlama iş akışı
