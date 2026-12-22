# Değişiklikler

Biçim [Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) ve
[Semantic Versioning](https://semver.org/lang/tr/) kurallarına uyar.

## [0.1.1] - 2026-12-22

### Düzeltildi
- Plaka: tek harfli plakalarda 5 rakam da geçerli (`34 A 12345`). Önceki sürüm bunları yanlışlıkla reddediyordu.

## [0.1.0] - 2026-12-20

İlk sürüm.

### Eklendi
- TC Kimlik No doğrulama ve test için üretme
- Vergi Kimlik No (VKN) doğrulama ve üretme, VKN/TCKN birleşik kontrol
- TR IBAN doğrulama, biçimlendirme ve banka kodu/adı
- Araç plakası doğrulama ve biçimlendirme
- Telefon numarası normalize etme (E.164), tür tespiti, biçimlendirme
- Python ve JavaScript için aynı API, TypeScript tipleri
- Python/JS davranış eşitliği testi (`scripts/parity.py`)
