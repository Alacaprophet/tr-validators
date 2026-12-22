"""Türk araç plakası doğrulama.

Biçim: il kodu (01-81) + harf grubu + rakam grubu.

Harf/rakam kombinasyonları (sivil plakalar):

    1 harf  -> 4-5 rakam    34 A 1234, 34 A 12345
    2 harf  -> 3-4 rakam    06 AB 123, 06 AB 1234
    3 harf  -> 2-3 rakam    35 ABC 12, 35 ABC 123

Plakalarda Türkçe karakter (Ç, Ğ, İ, Ö, Ş, Ü) ve Q, W, X kullanılmıyor.
Resmi, askeri, diplomatik ve geçici plakalar bu modülün kapsamında değil;
strict=False verirseniz sadece genel şekle bakılır.
"""

import re

_SHAPE = re.compile(r"^(\d{2})([A-Z]{1,3})(\d{2,5})$")
_ALLOWED_LETTERS = set("ABCDEFGHIJKLMNOPRSTUVYZ")
_DIGITS_FOR_LETTERS = {1: (4, 5), 2: (3, 4), 3: (2, 3)}


def _split(value):
    if not isinstance(value, str):
        return None
    s = re.sub(r"[\s-]", "", value).upper()
    m = _SHAPE.match(s)
    if not m:
        return None
    return m.group(1), m.group(2), m.group(3)


def is_valid_plate(value, strict=True):
    """Plaka geçerli mi?

    >>> is_valid_plate("34 ABC 123")
    True
    >>> is_valid_plate("82 A 1234")   # 82 diye il yok
    False
    """
    parts = _split(value)
    if parts is None:
        return False
    city, letters, digits = parts

    if not 1 <= int(city) <= 81:
        return False
    if not strict:
        return True

    if not set(letters) <= _ALLOWED_LETTERS:
        return False
    return len(digits) in _DIGITS_FOR_LETTERS[len(letters)]


def format_plate(value, strict=True):
    """"34abc123" -> "34 ABC 123". Geçersizse ValueError."""
    if not is_valid_plate(value, strict=strict):
        raise ValueError("Geçersiz plaka: %r" % (value,))
    return " ".join(_split(value))
