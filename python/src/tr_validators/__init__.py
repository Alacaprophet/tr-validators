"""Türkiye'ye özgü kimlik ve numara doğrulamaları.

    >>> from tr_validators import is_valid_tckn, is_valid_iban
    >>> is_valid_tckn("10000000146")
    True
"""

from .iban import format_iban, iban_bank_code, iban_bank_name, is_valid_iban
from .phone import Phone, format_phone, is_valid_phone, parse_phone
from .plate import format_plate, is_valid_plate
from .tckn import generate_tckn, is_valid_tckn
from .vkn import generate_vkn, is_valid_tax_id, is_valid_vkn

__version__ = "0.1.0"

__all__ = [
    "is_valid_tckn", "generate_tckn",
    "is_valid_vkn", "is_valid_tax_id", "generate_vkn",
    "is_valid_iban", "format_iban", "iban_bank_code", "iban_bank_name",
    "is_valid_plate", "format_plate",
    "Phone", "parse_phone", "is_valid_phone", "format_phone",
]
