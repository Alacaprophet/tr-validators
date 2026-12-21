"""T.C. Kimlik Numarası (TCKN) doğrulama.

Algoritma nüfus müdürlüğünün kullandığı bilinen kontrol hanesi kuralıdır:

  - 11 hane, ilk hane 0 olamaz
  - 10. hane = ((1+3+5+7+9. haneler) * 7 - (2+4+6+8. haneler)) mod 10
  - 11. hane = (ilk 10 hanenin toplamı) mod 10

Not: Bu kontrol numaranın *biçimsel* olarak geçerli olduğunu söyler,
numaranın gerçekten birine ait olduğunu değil. Gerçek kişi doğrulaması için
NVİ'nin KPS / TCKimlikNoDogrula servisini kullanmak gerekir.
"""

import random

from ._util import only_digits


def _check_digits(first_nine):
    odd = sum(first_nine[0:9:2])   # 1, 3, 5, 7, 9. haneler
    even = sum(first_nine[1:8:2])  # 2, 4, 6, 8. haneler
    d10 = (odd * 7 - even) % 10
    d11 = (sum(first_nine) + d10) % 10
    return d10, d11


def is_valid_tckn(value):
    """Verilen değer biçimsel olarak geçerli bir TCKN mi?

    >>> is_valid_tckn("10000000146")
    True
    >>> is_valid_tckn("12345678901")
    False
    """
    s = only_digits(value)
    if s is None or len(s) != 11 or s[0] == "0":
        return False

    digits = [int(c) for c in s]
    d10, d11 = _check_digits(digits[:9])
    return digits[9] == d10 and digits[10] == d11


def generate_tckn(rng=None):
    """Test verisi için algoritmaya uygun rastgele bir TCKN üretir.

    Üretilen numara gerçek bir kişiye ait olabilir de olmayabilir de;
    sadece test fixture'larında ve form denemelerinde kullanın.
    """
    rng = rng or random
    first_nine = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(8)]
    d10, d11 = _check_digits(first_nine)
    return "".join(map(str, first_nine + [d10, d11]))
