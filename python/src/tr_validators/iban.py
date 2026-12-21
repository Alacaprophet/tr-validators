"""Türkiye IBAN doğrulama.

TR IBAN'ı 26 karakterdir:

    TR kk BBBBB 0 HHHHHHHHHHHHHHHH
    |  |  |     | |
    |  |  |     | +-- 16 haneli hesap numarası
    |  |  |     +---- rezerv alan, her zaman 0
    |  |  +---------- 5 haneli banka kodu (EFT kodu)
    |  +------------- 2 haneli kontrol
    +---------------- ülke kodu

Kontrol, ISO 13616'daki standart mod-97 hesabıdır.
"""

import re

# EFT banka kodları. Liste bilerek kısa tutuldu: sadece emin olduğumuz büyük
# bankalar var. Eksik gördüğünüz bir banka varsa PR açın, kaynağını
# (TCMB EFT katılımcı listesi) PR açıklamasına ekleyin.
BANK_NAMES = {
    "00010": "T.C. Ziraat Bankası",
    "00012": "Türkiye Halk Bankası",
    "00015": "Türkiye Vakıflar Bankası",
    "00032": "Türk Ekonomi Bankası",
    "00046": "Akbank",
    "00059": "Şekerbank",
    "00062": "Türkiye Garanti Bankası",
    "00064": "Türkiye İş Bankası",
    "00067": "Yapı ve Kredi Bankası",
    "00099": "ING Bank",
    "00111": "QNB Bank",
    "00123": "HSBC Bank",
    "00134": "Denizbank",
    "00203": "Albaraka Türk Katılım Bankası",
    "00205": "Kuveyt Türk Katılım Bankası",
    "00206": "Türkiye Finans Katılım Bankası",
}

_TR_IBAN = re.compile(r"^TR\d{24}$")


def _compact(value):
    if not isinstance(value, str):
        return None
    return re.sub(r"[\s-]", "", value).upper()


def _mod97(iban):
    rearranged = iban[4:] + iban[:4]
    # A=10, B=11, ... Z=35
    numeric = "".join(str(int(ch, 36)) for ch in rearranged)
    return int(numeric) % 97


def is_valid_iban(value):
    """TR IBAN biçim ve kontrol hanesi olarak geçerli mi?

    Boşluklu ("TR33 0006 1005 ...") ve küçük harfli girdiler kabul edilir.

    >>> is_valid_iban("TR33 0006 1005 1978 6457 8413 26")
    True
    """
    iban = _compact(value)
    if iban is None or not _TR_IBAN.match(iban):
        return False
    if iban[9] != "0":  # rezerv hane
        return False
    return _mod97(iban) == 1


def format_iban(value):
    """IBAN'ı 4'lü gruplar halinde yazar. Geçersizse ValueError."""
    iban = _compact(value)
    if not is_valid_iban(iban):
        raise ValueError("Geçersiz IBAN: %r" % (value,))
    return " ".join(iban[i:i + 4] for i in range(0, len(iban), 4))


def iban_bank_code(value):
    """IBAN içindeki 5 haneli banka kodunu döndürür (geçersizse None)."""
    iban = _compact(value)
    if not is_valid_iban(iban):
        return None
    return iban[4:9]


def iban_bank_name(value):
    """Bilinen bir bankaysa adını döndürür, değilse None."""
    code = iban_bank_code(value)
    return BANK_NAMES.get(code) if code else None
