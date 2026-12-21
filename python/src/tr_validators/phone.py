"""Türkiye telefon numarası normalize etme ve doğrulama.

Kullanıcıların yazdığı her şeyi kabul etmeye çalışıyoruz:

    0532 123 45 67, (532) 123-4567, +90 532 123 45 67, 905321234567 ...

ve tek bir kanonik biçime (E.164, "+905321234567") çeviriyoruz.

Numara türleri ulusal numaranın ilk hanesine göre:

    5xx         -> mobile (GSM)
    2xx/3xx/4xx -> landline (sabit hat, alan kodlu)
    800, 850    -> service (ücretsiz hat / kurumsal tek numara)
"""

import re
from collections import namedtuple

Phone = namedtuple("Phone", "e164 national kind")


def _national_digits(value):
    if isinstance(value, int) and not isinstance(value, bool):
        value = str(value)
    if not isinstance(value, str):
        return None

    s = value.strip()
    if re.search(r"[^\d\s()+.\-]", s):
        return None
    s = re.sub(r"\D", "", s)

    if len(s) == 12 and s.startswith("90"):
        s = s[2:]
    elif len(s) == 11 and s.startswith("0"):
        s = s[1:]
    return s if len(s) == 10 else None


def _kind(national):
    first = national[0]
    if first == "5":
        return "mobile"
    if first in "234":
        return "landline"
    if national[:3] in ("800", "850"):
        return "service"
    return None


def parse_phone(value):
    """Numarayı çözümler, Phone(e164, national, kind) ya da None döner.

    >>> parse_phone("0532 123 45 67")
    Phone(e164='+905321234567', national='5321234567', kind='mobile')
    """
    national = _national_digits(value)
    if national is None:
        return None
    kind = _kind(national)
    if kind is None:
        return None
    return Phone("+90" + national, national, kind)


def is_valid_phone(value, mobile_only=False):
    p = parse_phone(value)
    if p is None:
        return False
    return p.kind == "mobile" if mobile_only else True


def format_phone(value):
    """Ekranda göstermek için: "0532 123 45 67". Geçersizse ValueError."""
    p = parse_phone(value)
    if p is None:
        raise ValueError("Geçersiz telefon numarası: %r" % (value,))
    n = p.national
    return "0%s %s %s %s" % (n[:3], n[3:6], n[6:8], n[8:])
