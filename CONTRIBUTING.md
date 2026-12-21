# Katkı rehberi

Katkı yapmak istediğiniz için teşekkürler. Kısa tutmaya çalıştım.

## Geliştirme ortamı

```bash
# Python
cd python
pip install -e . pytest
pytest

# JavaScript
cd js
npm test

# İkisinin aynı davrandığını kontrol et
python scripts/parity.py
```

## Kurallar

- **İki sürüm aynı davranmalı.** Python'da bir kuralı değiştiriyorsanız JS'te
  de değiştirin (ya da tam tersi). CI'daki `parity` adımı bunu kontrol ediyor.
- **Bağımlılık eklemeyin.** Paketin sıfır bağımlılıklı olması bilinçli bir tercih.
- **Kaynak gösterin.** Bir algoritmayı veya kuralı (ör. yeni bir banka kodu,
  plaka formatı) değiştiriyorsanız resmi kaynağını PR açıklamasına ekleyin.
- Her yeni davranış için en az bir geçerli, bir geçersiz test örneği ekleyin.
- Gerçek kişilere ait TCKN, telefon veya IBAN'ı test verisi olarak kullanmayın.
  `generate_tckn()` / `generate_vkn()` var.

## README

README kök dizinde. Yayınlamadan önce `python/` ve `js/` içine kopyalanıyor
(PyPI ve npm sayfalarında görünsün diye). README'yi sadece kökte düzenleyin.

## Yeni bir doğrulama eklemek

Önce bir issue açıp konuşalım. Eklemeye açık olduklarım: SGK sicil no, MERSİS no,
pasaport no biçimi, posta kodu. Şirket/kurum adı gibi serbest metinler kapsam dışı.
