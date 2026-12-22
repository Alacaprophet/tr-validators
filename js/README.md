# tr-validators

[![CI](https://github.com/Alacaprophet/tr-validators/actions/workflows/ci.yml/badge.svg)](https://github.com/Alacaprophet/tr-validators/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/tr-validators)](https://pypi.org/project/tr-validators/)
[![npm](https://img.shields.io/npm/v/tr-validators)](https://www.npmjs.com/package/tr-validators)

**TC Kimlik No, Vergi Kimlik No (VKN), TR IBAN, araç plakası ve telefon numarası doğrulama.**
Python ve JavaScript için, sıfır bağımlılık, iki dilde de aynı davranış.

*English summary [below](#english).*

Her projede baştan yazılan o küçük doğrulama fonksiyonlarını tek yerde, testli
halde topladık. Form doğrulama, e-Fatura entegrasyonu, CRM/ERP kayıtları, ödeme
ekranları gibi yerlerde işe yarar.

| Ne | Python | JavaScript |
|----|--------|------------|
| TC Kimlik No | `is_valid_tckn` | `isValidTckn` |
| Vergi No (VKN) | `is_valid_vkn` | `isValidVkn` |
| VKN veya TCKN | `is_valid_tax_id` | `isValidTaxId` |
| IBAN | `is_valid_iban`, `format_iban`, `iban_bank_name` | `isValidIban`, `formatIban`, `ibanBankName` |
| Plaka | `is_valid_plate`, `format_plate` | `isValidPlate`, `formatPlate` |
| Telefon | `parse_phone`, `is_valid_phone`, `format_phone` | `parsePhone`, `isValidPhone`, `formatPhone` |
| Test verisi | `generate_tckn`, `generate_vkn` | `generateTckn`, `generateVkn` |

## Kurulum

```bash
pip install tr-validators
```

```bash
npm install tr-validators
```

## Kullanım

### Python

```python
from tr_validators import (
    is_valid_tckn, is_valid_vkn, is_valid_iban, iban_bank_name,
    is_valid_plate, parse_phone,
)

is_valid_tckn("10000000146")           # True
is_valid_tckn("100 000 001 46")        # True, boşluklar sorun değil
is_valid_vkn("1234567890")             # False

is_valid_iban("TR33 0006 1005 1978 6457 8413 26")   # True
iban_bank_name("TR...")                # "Akbank", "Türkiye İş Bankası" ...

is_valid_plate("34 ABC 123")           # True
is_valid_plate("82 A 1234")            # False (82 diye il yok)

parse_phone("0532 123 45 67")
# Phone(e164='+905321234567', national='5321234567', kind='mobile')
```

### JavaScript / TypeScript

```js
import { isValidTckn, isValidIban, parsePhone } from 'tr-validators';
// const { isValidTckn } = require('tr-validators');  // CommonJS da çalışır

isValidTckn('10000000146');                 // true
isValidIban('TR330006100519786457841326');  // true
parsePhone('+90 532 123 45 67');
// { e164: '+905321234567', national: '5321234567', kind: 'mobile' }
```

TypeScript tipleri pakete dahil.

### Form doğrulama örneği (Django)

```python
from django.core.exceptions import ValidationError
from tr_validators import is_valid_tckn

def validate_tckn(value):
    if not is_valid_tckn(value):
        raise ValidationError("Geçerli bir TC kimlik numarası girin.")

class Musteri(models.Model):
    tckn = models.CharField(max_length=11, validators=[validate_tckn])
```

### Pydantic örneği

```python
from pydantic import BaseModel, field_validator
from tr_validators import is_valid_iban, format_iban

class Odeme(BaseModel):
    iban: str

    @field_validator("iban")
    @classmethod
    def iban_kontrol(cls, v):
        if not is_valid_iban(v):
            raise ValueError("IBAN geçersiz")
        return format_iban(v)
```

## Neyi kontrol ediyor, neyi etmiyor?

Bu kütüphane **biçim ve kontrol hanesi** doğrulaması yapar. Yani bir numaranın
kurallara uygun yazılıp yazılmadığını söyler; o numaranın gerçekten var olup
olmadığını, kime ait olduğunu söylemez.

- **TCKN:** 11 hane, 0 ile başlamaz, 10. ve 11. haneler kontrol hanesidir.
  Gerçek kişi doğrulaması (ad-soyad-doğum yılı eşleşmesi) için NVİ'nin
  `TCKimlikNoDogrula` servisi gerekir; bu paket ona istek atmaz.
- **VKN:** 10 hane, son hane GİB algoritmasıyla hesaplanan kontrol hanesidir.
  Şahıslar için vergi numarası TCKN'dir; e-Fatura alıcısı gibi iki türü de
  kabul etmeniz gereken yerlerde `is_valid_tax_id` kullanın.
- **IBAN:** `TR` + 24 rakam, rezerv hane `0`, ISO 13616 mod-97 kontrolü.
  Sadece TR IBAN'ları kabul edilir.
- **Plaka:** İl kodu 01-81, harf/rakam kombinasyonu kurallara uygun mu
  (1 harf + 4-5 rakam, 2 harf + 3-4 rakam, 3 harf + 2-3 rakam). Türkçe karakter,
  Q, W, X kabul edilmez. Özel plakalar için `strict=False`.
- **Telefon:** Mobil (5xx), sabit hat (2xx/3xx/4xx) ve 0800/0850 numaraları.
  Çıktı her zaman E.164 (`+90...`) biçiminde.

`generate_tckn` / `generate_vkn` algoritmaya uygun rastgele numara üretir.
**Sadece test verisi için** kullanın.

## Sık sorulan sorular

**TC kimlik numarası nasıl doğrulanır?**
İlk 9 hanenin tek sıradakileri (1, 3, 5, 7, 9) toplanıp 7 ile çarpılır, çift
sıradakiler (2, 4, 6, 8) çıkarılır; sonucun 10'a bölümünden kalan 10. haneyi
verir. İlk 10 hanenin toplamının 10'a bölümünden kalan da 11. hanedir.
Kodu [`tckn.py`](python/src/tr_validators/tckn.py) içinde açıklamalı olarak
bulabilirsiniz.

**JavaScript'te TC kimlik doğrulama yaparken neden yanlış sonuç alıyorum?**
Çoğu zaman sebep JS'teki `%` operatörüdür: `(-3 % 10)` sonucu `7` değil `-3`
verir. 10. hane hesabında ara sonuç negatif olabildiği için bazı kopyala-yapıştır
kodlar geçerli numaraları reddeder. Bu paket bunu doğru hesaplar.

**Vergi numarası (VKN) algoritması nedir?**
Her hane için `(hane + 10 - sıra) mod 10` alınır, bu değer 2'nin kuvvetiyle
çarpılıp mod 9 alınır (sonuç 9 ise 9 kalır). Toplamdan kontrol hanesi
hesaplanır. Ayrıntısı [`vkn.py`](python/src/tr_validators/vkn.py) içinde.

**IBAN kontrol hanesi nasıl hesaplanır?**
İlk 4 karakter sona alınır, harfler sayıya çevrilir (A=10 ... Z=35), çıkan
büyük sayının 97'ye bölümünden kalan 1 olmalıdır.

**IBAN'dan banka adı bulunabilir mi?**
Evet, 5-9. karakterler EFT banka kodudur. `iban_bank_name` bilinen büyük
bankaların adını döndürür. Liste bilerek kısa; eksik bir banka görürseniz PR
açın.

**Gerçek kişiye ait olup olmadığını kontrol ediyor mu?**
Hayır. Bunun için resmi servisler gerekir. Bu paket çevrimdışı çalışır ve
hiçbir yere istek atmaz.

**python-stdnum varken neden bu paket?**
stdnum harika bir kütüphane ve TCKN/VKN'yi de destekliyor. Bu paket sadece
Türkiye'ye odaklanıyor: plaka, telefon, IBAN'dan banka adı gibi yerel
ihtiyaçları da kapsıyor, Türkçe hata mesajları var ve aynı API JavaScript'te
de mevcut. Geliştirme sırasında TCKN ve VKN sonuçları stdnum ile 200.000
rastgele numara üzerinde karşılaştırıldı, fark çıkmadı.

## Katkı

Hata bulduysanız veya eksik bir doğrulama varsa issue açın. Python ve JS
sürümlerinin aynı davranması önemli; bir tarafı değiştiren PR'ın diğer tarafı
da güncellemesi gerekiyor. Ayrıntılar [CONTRIBUTING.md](CONTRIBUTING.md) içinde.

---

## English

**Validators for Turkish identifiers: national ID number (TC Kimlik No / TCKN),
tax ID (Vergi Kimlik No / VKN), Turkish IBAN, vehicle license plates and phone
numbers.** Available for Python and JavaScript/TypeScript with identical
behaviour and zero dependencies.

```bash
pip install tr-validators   # or: npm install tr-validators
```

```python
from tr_validators import is_valid_tckn, is_valid_iban, parse_phone
is_valid_tckn("10000000146")                         # True
is_valid_iban("TR33 0006 1005 1978 6457 8413 26")    # True
parse_phone("0532 123 45 67").e164                   # '+905321234567'
```

The checks are offline format and checksum checks. They don't tell you whether
a number belongs to a real person.

## Lisans

MIT
