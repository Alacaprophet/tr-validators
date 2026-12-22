import random

import pytest

from tr_validators import (
    format_iban, format_phone, format_plate, generate_tckn, generate_vkn,
    iban_bank_code, iban_bank_name, is_valid_iban, is_valid_phone,
    is_valid_plate, is_valid_tax_id, is_valid_tckn, is_valid_vkn, parse_phone,
)


# --- TCKN -------------------------------------------------------------------

@pytest.mark.parametrize("value", ["10000000146", 10000000146, " 100 000 001 46 "])
def test_tckn_valid(value):
    assert is_valid_tckn(value)


@pytest.mark.parametrize("value", [
    "10000000147",    # son hane yanlış
    "10000000156",    # 10. hane yanlış
    "01234567890",    # 0 ile başlıyor
    "1000000014",     # kısa
    "100000001466",   # uzun
    "1000000014a",
    "",
    None,
    True,
    10000000146.0,
    "١٠٠٠٠٠٠٠١٤٦",    # Arapça rakamlar, isdigit() True döner ama istemiyoruz
])
def test_tckn_invalid(value):
    assert not is_valid_tckn(value)


def test_generated_tckn_always_valid():
    rng = random.Random(1923)
    for _ in range(2000):
        n = generate_tckn(rng)
        assert len(n) == 11 and n[0] != "0"
        assert is_valid_tckn(n)


def test_single_digit_change_breaks_tckn():
    # Tek hane değişikliğini kontrol haneleri her zaman yakalamalı
    rng = random.Random(7)
    for _ in range(200):
        n = generate_tckn(rng)
        pos = rng.randrange(1, 11)
        new_digit = str((int(n[pos]) + rng.randint(1, 9)) % 10)
        broken = n[:pos] + new_digit + n[pos + 1:]
        assert not is_valid_tckn(broken)


# --- VKN --------------------------------------------------------------------

def test_generated_vkn_always_valid():
    rng = random.Random(5)
    for _ in range(2000):
        assert is_valid_vkn(generate_vkn(rng))


def test_vkn_last_digit_matters():
    rng = random.Random(11)
    for _ in range(200):
        n = generate_vkn(rng)
        wrong = n[:9] + str((int(n[9]) + 1) % 10)
        assert not is_valid_vkn(wrong)


@pytest.mark.parametrize("value", ["123456789", "12345678901", "abcdefghij", None])
def test_vkn_bad_shape(value):
    assert not is_valid_vkn(value)


def test_tax_id_accepts_both():
    assert is_valid_tax_id("10000000146")
    assert is_valid_tax_id(generate_vkn(random.Random(3)))
    assert not is_valid_tax_id("123")


# --- IBAN -------------------------------------------------------------------

GOOD_IBAN = "TR330006100519786457841326"


@pytest.mark.parametrize("value", [
    GOOD_IBAN,
    "TR33 0006 1005 1978 6457 8413 26",
    "tr33 0006 1005 1978 6457 8413 26",
    "TR33-0006-1005-1978-6457-8413-26",
])
def test_iban_valid(value):
    assert is_valid_iban(value)


@pytest.mark.parametrize("value", [
    "TR340006100519786457841326",   # kontrol hanesi yanlış
    "TR33000610051978645784132",    # kısa
    "DE89370400440532013000",       # geçerli ama Alman IBAN'ı
    "TR3300061105197864578413 26",  # rezerv hane 1 (ve kontrol bozuk)
    "",
    None,
])
def test_iban_invalid(value):
    assert not is_valid_iban(value)


def test_iban_format():
    assert format_iban("tr330006100519786457841326") == "TR33 0006 1005 1978 6457 8413 26"
    with pytest.raises(ValueError):
        format_iban("TR00")


def test_iban_bank():
    assert iban_bank_code(GOOD_IBAN) == "00061"
    assert iban_bank_name(GOOD_IBAN) is None  # listede yok
    assert iban_bank_name("bozuk") is None


# --- Plaka ------------------------------------------------------------------

@pytest.mark.parametrize("value", [
    "34 A 1234", "34 A 12345", "06 AB 123", "06 AB 1234", "35 ABC 12", "35 ABC 123",
    "34abc123", "01-A-1234", "81 ZZ 999",
])
def test_plate_valid(value):
    assert is_valid_plate(value)


@pytest.mark.parametrize("value", [
    "00 A 1234",    # il kodu 00
    "82 A 1234",    # il kodu 82
    "34 A 123",     # tek harf + 3 rakam
    "34 ABC 1234",  # üç harf + 4 rakam
    "34 A 123456",  # tek harf + 6 rakam
    "34 AB 12345",  # iki harf + 5 rakam
    "34 QW 123",    # Q, W kullanılmıyor
    "34 ÇA 123",
    "34 ABCD 12",
    "",
    None,
])
def test_plate_invalid(value):
    assert not is_valid_plate(value)


def test_plate_non_strict_only_checks_shape():
    assert is_valid_plate("34 QW 123", strict=False)
    assert not is_valid_plate("90 AB 123", strict=False)


def test_plate_format():
    assert format_plate("34abc123") == "34 ABC 123"


# --- Telefon ----------------------------------------------------------------

@pytest.mark.parametrize("value", [
    "0532 123 45 67", "05321234567", "5321234567", "+90 532 123 45 67",
    "905321234567", "(532) 123-4567", "+90.532.123.45.67", 5321234567,
])
def test_phone_mobile_variants(value):
    p = parse_phone(value)
    assert p is not None
    assert p.e164 == "+905321234567"
    assert p.kind == "mobile"


def test_phone_landline_and_service():
    assert parse_phone("0212 555 00 00").kind == "landline"
    assert parse_phone("0850 222 00 00").kind == "service"
    assert parse_phone("0800 211 00 00").kind == "service"


@pytest.mark.parametrize("value", [
    "0632 123 45 67",   # 6 ile başlayan ulusal numara yok
    "0900 123 45 67",
    "532 123 45",       # kısa
    "+1 532 123 4567",
    "0532 abc 45 67",
    "",
    None,
])
def test_phone_invalid(value):
    assert parse_phone(value) is None
    assert not is_valid_phone(value)


def test_phone_mobile_only():
    assert is_valid_phone("0532 123 45 67", mobile_only=True)
    assert not is_valid_phone("0212 555 00 00", mobile_only=True)


def test_phone_format():
    assert format_phone("+905321234567") == "0532 123 45 67"
