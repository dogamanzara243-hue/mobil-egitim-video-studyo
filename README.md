# Mobil Eğitim Video Stüdyosu

Telefondan eğitim videoları hazırlamak için geliştirilen mobil öncelikli web uygulaması.

## İlk sürüm
- Telefon ekranlarına uyumlu arayüz
- Fotoğraf ve video dosyalarını sahne listesine ekleme
- Sahne başına altyazı ve süre belirleme
- Sahne sırasını değiştirme ve sahne silme
- Ses dosyası ve anlatım metni alanları
- Sahne önizlemesi
- Proje ayarlarını tarayıcıda taslak olarak saklama

## Durum
Bu aşama arayüz prototipidir. Gerçek MP4 üretimi henüz bağlı değildir. Sonraki geliştirme aşamasında medya yükleme, sunucu tarafında FFmpeg ile birleştirme, iş kuyruğu ve indirme eklenecektir. Uzun videoların oluşturulması telefon yerine sunucu tarafında yapılacak şekilde tasarlanır.

## Gizlilik ve medya
Mevcut sürüm medya dosyalarını sunucuya yüklemez. Seçilen medya geçici olarak tarayıcı oturumunda önizlenir; taslak kaydı yalnızca metin ve sahne ayarlarını içerir.

## Yol haritası
1. Medya yükleme ve kalıcı proje kaydı
2. Türkçe seslendirme veya kullanıcının kendi sesini kullanma
3. Altyazı zamanlama ve sahne geçişleri
4. Sunucu taraflı MP4 çıktısı (720p/1080p)
5. İşlem durumu, hata bildirimi ve çıktı indirme
6. PWA çevrimdışı kabuğu ve ana ekrana ekleme desteği

## Lisans
Henüz lisans belirlenmedi. Bir açık kaynak lisansı seçilene kadar tüm haklar saklıdır.
