# Trocki59 — yerel hikâye seslendirme

Kullanıcının isteği: Windows, 16 GB RAM, kişisel hikâye seslendirme,
tarayıcı arayüzü, ücretli API olmadan masal/belgesel anlatımı, GitHub deposu.
Kullanıcı ilk sürümün hazırlanmasını istedi. Sonraki adlandırma: Trocki Ses Stüdyosu;
GitHub deposu: trocki59-byte/trocki-ses-studyosu.

## Yaklaşım
Tarayıcı sesi ücretsiz ancak dışa aktarma ve anlatım kalitesi yetersiz.
Yerel Piper hızlı ve hafif, duygusal oyunculuk sınırlı.
Yerel XTTS v2 daha doğal, CPU'da yavaş ve birkaç GB indirme gerektiriyor.
Uygulama Piper ile hemen çalışır; isteğe bağlı XTTS kurulumu daha doğal ses verir.
Bu iki motor seçimi geliştirici kararıdır. Model kartları ve lisanslar ayrı gösterilir.

## Davranış
Türkçe metin, masal/belgesel/doğal tarz, hız, duraklama, otomatik noktalama
temelli cümle temposu, ilerleme, WAV dinleme ve indirme. XTTS'de yerleşik
anlatıcılar kullanılır; ses klonlama bu sürümün kapsamı dışında.
Tonlama gerçek bir dil modeliyle duygu analizi değildir; sonuç modelin
yeteneklerine ve metnin noktalamasına bağlıdır. İnsan oyunculuğu garanti edilmez.

## Sınırlar
Python 3.11/3.12, yalnızca localhost, API anahtarı yok. İlk kurulumda internet,
model indirildikten sonra çevrimdışı çalışma. Piper DFKI ses modeli
CC BY-NC-SA 4.0; XTTS Coqui Public Model License ve ticari olmayan kullanım.
XTTS indirilmeden önce açık lisans kabulü gerekir. Kod GPL-3.0.
GitHub Pages yerel Python motorunu çalıştıramaz. Depo kod dağıtımı içindir.
Windows başlangıcı .cmd dosyalarıyla; gerçek Windows kontrolü CI'da.
