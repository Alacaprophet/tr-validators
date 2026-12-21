"""Vergi Kimlik Numarası (VKN) doğrulama.

Şirketlerin ve şahıs şirketlerinin 10 haneli vergi numarası. Gerçek kişiler
için vergi numarası olarak TCKN kullanılır, o yüzden e-Fatura gibi yerlerde
genelde ikisini birden kabul etmek gerekir (bkz. is_valid_tax_id).

Kontrol hanesi algoritması (GİB'in kullandığı):

    her i = 1..9 hanesi için:
        t = (hane + 10 - i) mod 10
        t == 9 ise v = 9
        değilse v = (t * 2^(10 - i)) mod 9
    10. hane = (10 - (toplam(v) mod 10)) mod 10
"""

import random

from ._util import only_digits
from .tckn import is_valid_tckn


def _check_digit(first_nine):
    total = 0
    for i, d in enumerate(first_nine, start=1):
        t = (d + 10 - i) % 10
        if t == 9:
            total += 9
        else:
            total += (t * 2 ** (10 - i)) % 9
    return (10 - total % 10) % 10


def is_valid_vkn(value):
    """10 haneli VKN biçimsel olarak geçerli mi?"""
    s = only_digits(value)
    if s is None or len(s) != 10:
        return False
    digits = [int(c) for c in s]
    return digits[9] == _check_digit(digits[:9])


def is_valid_tax_id(value):
    """VKN (10 hane) veya TCKN (11 hane) kabul eder.

    e-Fatura / e-Arşiv alıcı alanında karşınıza çıkan durum budur.
    """
    s = only_digits(value)
    if s is None:
        return False
    if len(s) == 10:
        return is_valid_vkn(s)
    if len(s) == 11:
        return is_valid_tckn(s)
    return False


def generate_vkn(rng=None):
    """Test verisi için algoritmaya uygun rastgele bir VKN üretir."""
    rng = rng or random
    first_nine = [rng.randint(0, 9) for _ in range(9)]
    return "".join(map(str, first_nine)) + str(_check_digit(first_nine))
