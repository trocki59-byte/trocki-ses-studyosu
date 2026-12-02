# Trocki Ses Stüdyosu

Hikâyelerini kendi Windows bilgisayarında seslendir. Türkçe web arayüzü,
masal / belgesel / doğal anlatım, hız ve duraklama ayarları, WAV dinleme ve indirme.
**Ücretli API veya abonelik gerekmez.** Metinler bir bulut servisine gönderilmez.

![Trocki Ses Stüdyosu](docs/ekran.png)

## Windows'ta başla

1. [Python 3.11 veya 3.12, Windows installer (64-bit)](https://www.python.org/downloads/windows/)
   kur. Kurulumda **Add python.exe to PATH** seçeneğini işaretle.
2. Bu depoda **Code → Download ZIP** seç; ZIP'i bir klasöre çıkar.
   Dosyaları ZIP'in içinden çalıştırma.
3. **KUR.cmd** dosyasına çift tıkla. İlk kurulum internet gerektirir.
4. Kurulum bitince **BASLAT.cmd** dosyasına çift tıkla.
   Tarayıcı otomatik açılır: **http://127.0.0.1:7860**.
5. Piper seçiliyken model lisansını oku, koşulları kabul ediyorsan işaretle ve
   **Ses modelini indir** düğmesine bas. Yaklaşık 63 MB indirilir.
6. Metnini yaz veya TXT aç, anlatım tarzını seç, **Hikâyeyi seslendir** düğmesine bas.
   Dinle ve **WAV indir** ile kaydet.

İlk indirmeden sonra Piper internet olmadan çalışır. Komut penceresi açık kalsın;
kapatmak için `Ctrl+C` kullan. Ekran kartı gerekmez. Windows 10/11 64-bit ve
16 GB RAM hedeflenmiştir. ARM Windows ve 32-bit Python destek kapsamı dışındadır.

## Daha doğal ses: isteğe bağlı XTTS v2

1. Uygulamayı kapat, **XTTS-KUR.cmd** dosyasını çalıştır.
   CPU sürümü PyTorch ve Coqui TTS kurulur; birkaç GB boş alan ve internet gerekir.
2. **BASLAT.cmd** ile yeniden aç ve **XTTS v2** motorunu seç.
3. [Coqui Public Model License](https://coqui.ai/cpml) koşullarını oku.
   Kabul ediyorsan işaretle ve modeli indir. İlk indirme/yükleme birkaç GB'dır,
   uzun sürebilir; ayrıntılı indirme durumu terminal penceresindedir.
4. İndirme bitince yerleşik anlatıcılar listelenir. Birini seçip **kısa bir Türkçe
   paragrafla** dene; telaffuz ve doğal anlatım sesler arasında değişir.

XTTS CPU'da Piper'dan çok daha yavaştır. 16 GB RAM'de diğer ağır programları
kapatmak yardımcı olur. Bu sürüm CPU kullanır; ekran kartı ayarı gerekmez.
Kurulum başarısız olursa temel Piper seçeneği çalışmaya devam eder.
XTTS isteğe bağlı entegrasyondur; aşağıdaki doğrulama durumuna bak.

## Ses kalitesi konusunda

- **Piper:** hafif ve hızlı sinir ağı sesi; DFKI Türkçe tek anlatıcı.
  İnsan oyunculuğuna yakın duygusal bir ses motoru değildir.
- **XTTS:** daha doğal konuşma üretebilir. Her sahnede istenen duyguyu ve
  kusursuz Türkçe telaffuzu garanti etmez.
- **Masal / belgesel / doğal tarzlar:** temel hız ve duraklamaları ayarlar.
  “Metne göre tempo”, ünlem ve üç noktaya göre hızı, boş satırlara göre duraklamayı
  değiştirir. Hikâyenin anlamını yorumlayan bir LLM veya duygu analizi yoktur.
- Metin yeniden yazılmaz. Uzun metinler 220 karakteri aşmayan parçalara ayrılır;
  bu geçişlerde sesin akışında farklar duyulabilir.
- En fazla 30.000 karakter, aynı anda tek işlem. İptal geçerli bölüm bitince uygulanır.
- Dışa aktarma **WAV** biçimindedir; MP3 dönüştürme bu sürümde yoktur.

## Lisanslar

Uygulama kodu: **GPL-3.0**; [LICENSE](LICENSE).

Model dosyaları depoya dahil edilmez, arayüzde onayından sonra indirilir:

| Bileşen | Lisans / kaynak | Kullanım |
|---|---|---|
| Piper motoru | [GPL-3.0](https://github.com/OHF-Voice/piper1-gpl) | Kod lisansına göre |
| Piper Türkçe DFKI modeli | [Model kartı](https://huggingface.co/rhasspy/piper-voices/blob/main/tr/tr_TR/dfki/medium/MODEL_CARD), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) | Ticari olmayan kullanım |
| XTTS v2 modeli | [Coqui Public Model License](https://coqui.ai/cpml) | Ticari olmayan kullanım |
| Coqui TTS kütüphanesi | [MPL-2.0](https://github.com/idiap/coqui-ai-TTS) | Kod lisansına göre |

Ücretsiz kişisel kullanım ile ticari yayın farklıdır. Gelir elde edilen videolar
veya ticari işler için model lisanslarını ayrıca değerlendir. Ses dosyasını
paylaşırken DFKI kaynağı ve model lisansına uygun atıf ver; örnek:
“Türkçe ses: Piper DFKI, CC BY-NC-SA 4.0; tempo/duraklama düzenlemesi: Trocki Ses Stüdyosu.”

## Dosyalar ve gizlilik

- Modeller: `data/models/` ve isteğe bağlı `data/coqui/`, `data/huggingface/`.
- Üretilen sesler: `data/outputs/`. Eski sesleri bu klasörden silebilirsin.
- Metinler bir dosyaya kaydedilmez; sayfa yenilenince silinir. TXT dosyanı sakla.
- İlk kurulum/model indirmede PyPI, PyTorch ve model sunucularına bağlanılır.
  Seslendirme sırasında ücretli API veya uzaktaki bir TTS servisi kullanılmaz.
- `data/`, sanal ortam ve ses kayıtları `.gitignore` ile GitHub dışında tutulur.
- Sunucu varsayılan olarak yalnızca `127.0.0.1` üzerinde dinler.
  İnternete açık çok kullanıcılı hizmet için tasarlanmamıştır.

## GitHub ve yayınlama

GitHub kodu paylaşmak, ZIP indirmek ve güncellemek içindir.
**GitHub Pages Python ses motorunu çalıştıramaz.** Uygulamayı bilgisayarında
başlatırsın; abonelikli bir barındırma hizmetine ihtiyacın yoktur.

Push sonrası Actions, Windows ve Linux'ta Python 3.11/3.12 ile testleri ve gerçek
Piper ses üretimini çalıştırır. Kontroller geçince ZIP paketi Actions çıktısında bulunur.

## Geliştirme ve doğrulama

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/smoke.py --download
python app.py
```

`--download` test için DFKI modelinin CC BY-NC-SA 4.0 koşullarını kabul ederek
indirir. Modeli arayüzden zaten indirdiysen bu seçeneği atla.
Gerçek üretim testi çıktısı `data/ornek-masal.wav` dosyasına yazılır.
İsteğe bağlı XTTS kurulumu yapıldıktan sonra
`python scripts/smoke.py --engine xtts --download` ile gerçek XTTS denemesi yapılabilir;
bu seçenek CPML koşullarını test için kabul eder ve `data/ornek-xtts.wav` üretir.

Temel testler: metin/paragraf korunması, parça sınırı, tempo, WAV birleştirme,
girdi doğrulama, lisans kabulü, eşzamanlı işlem engeli, iptal, hatadan sonra tekrar
üretim ve dosya erişimi. XTTS motoru isteğe bağlıdır; bağımlılıkları ve API
entegrasyonu ayrı tutulmuştur.

2 Aralık 2026 doğrulaması: Linux / Python 3.12 üzerinde gerçek Piper üretimi
(11,22 saniye ses, 0,82 saniye üretim) ve gerçek XTTS CPU üretimi
(5,99 saniye ses, 15,58 saniye üretim) geçti. Tarayıcıda seslendirme, oynatma,
WAV indirme ve 390 piksel genişlik kontrol edildi. Bunlar ses kalitesine dair
bir garanti veya Windows testi değildir. Windows kontrolleri GitHub Actions'ta
çalışır; kendi Windows bilgisayarındaki hız ve Türkçe ses kalitesi farklı olabilir.
Her iki motorun model indirildikten sonra ağ erişimi kapalıyken gerçek WAV
üretmesi de doğrulandı; XTTS yeniden yüklenirken model sunucusuna bağlanmaz.

Port kullanımdaysa önceki uygulama penceresini kapat veya:
`python app.py --port 7861` kullan. Linux'ta önizleme için
`python app.py --host 0.0.0.0 --port 3000 --no-browser` kullanılabilir;
kişisel Windows kullanımında varsayılan localhost ayarını koru.
