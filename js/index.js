'use strict';

// tr-validators — Python paketinin birebir JS karşılığı.
// Davranış farkı görürseniz bu bir hatadır, issue açın.

function onlyDigits(value) {
  if (typeof value === 'number') {
    if (!Number.isSafeInteger(value) || value < 0) return null;
    value = String(value);
  }
  if (typeof value !== 'string') return null;
  const s = value.trim().replace(/[\s-]/g, '');
  return /^[0-9]+$/.test(s) ? s : null;
}

// JS'te % negatif sayıda negatif sonuç verir, (-3 % 10) === -3.
// Python'daki gibi davranması için bunu kullanıyoruz.
const mod = (a, n) => ((a % n) + n) % n;

function randInt(min, max, rng) {
  return min + Math.floor(rng() * (max - min + 1));
}

// --- TCKN ------------------------------------------------------------------

function tcknCheckDigits(firstNine) {
  const odd = firstNine[0] + firstNine[2] + firstNine[4] + firstNine[6] + firstNine[8];
  const even = firstNine[1] + firstNine[3] + firstNine[5] + firstNine[7];
  const d10 = mod(odd * 7 - even, 10);
  const d11 = (firstNine.reduce((a, b) => a + b, 0) + d10) % 10;
  return [d10, d11];
}

function isValidTckn(value) {
  const s = onlyDigits(value);
  if (s === null || s.length !== 11 || s[0] === '0') return false;
  const d = s.split('').map(Number);
  const [d10, d11] = tcknCheckDigits(d.slice(0, 9));
  return d[9] === d10 && d[10] === d11;
}

function generateTckn(rng = Math.random) {
  const nine = [randInt(1, 9, rng)];
  for (let i = 0; i < 8; i++) nine.push(randInt(0, 9, rng));
  return nine.concat(tcknCheckDigits(nine)).join('');
}

// --- VKN -------------------------------------------------------------------

function vknCheckDigit(firstNine) {
  let total = 0;
  for (let i = 1; i <= 9; i++) {
    const t = (firstNine[i - 1] + 10 - i) % 10;
    total += t === 9 ? 9 : (t * 2 ** (10 - i)) % 9;
  }
  return (10 - (total % 10)) % 10;
}

function isValidVkn(value) {
  const s = onlyDigits(value);
  if (s === null || s.length !== 10) return false;
  const d = s.split('').map(Number);
  return d[9] === vknCheckDigit(d.slice(0, 9));
}

function isValidTaxId(value) {
  const s = onlyDigits(value);
  if (s === null) return false;
  if (s.length === 10) return isValidVkn(s);
  if (s.length === 11) return isValidTckn(s);
  return false;
}

function generateVkn(rng = Math.random) {
  const nine = [];
  for (let i = 0; i < 9; i++) nine.push(randInt(0, 9, rng));
  return nine.join('') + vknCheckDigit(nine);
}

// --- IBAN ------------------------------------------------------------------

const BANK_NAMES = {
  '00010': 'T.C. Ziraat Bankası',
  '00012': 'Türkiye Halk Bankası',
  '00015': 'Türkiye Vakıflar Bankası',
  '00032': 'Türk Ekonomi Bankası',
  '00046': 'Akbank',
  '00059': 'Şekerbank',
  '00062': 'Türkiye Garanti Bankası',
  '00064': 'Türkiye İş Bankası',
  '00067': 'Yapı ve Kredi Bankası',
  '00099': 'ING Bank',
  '00111': 'QNB Bank',
  '00123': 'HSBC Bank',
  '00134': 'Denizbank',
  '00203': 'Albaraka Türk Katılım Bankası',
  '00205': 'Kuveyt Türk Katılım Bankası',
  '00206': 'Türkiye Finans Katılım Bankası',
};

function compactIban(value) {
  if (typeof value !== 'string') return null;
  return value.replace(/[\s-]/g, '').toUpperCase();
}

function mod97(iban) {
  const rearranged = iban.slice(4) + iban.slice(0, 4);
  // Sayı Number'a sığmayacak kadar uzun, parça parça mod alıyoruz
  let rest = 0;
  for (const ch of rearranged) {
    const n = parseInt(ch, 36);
    rest = (rest * (n > 9 ? 100 : 10) + n) % 97;
  }
  return rest;
}

function isValidIban(value) {
  const iban = compactIban(value);
  if (iban === null || !/^TR\d{24}$/.test(iban)) return false;
  if (iban[9] !== '0') return false;
  return mod97(iban) === 1;
}

function formatIban(value) {
  if (!isValidIban(value)) throw new Error(`Geçersiz IBAN: ${value}`);
  return compactIban(value).match(/.{1,4}/g).join(' ');
}

function ibanBankCode(value) {
  return isValidIban(value) ? compactIban(value).slice(4, 9) : null;
}

function ibanBankName(value) {
  const code = ibanBankCode(value);
  return (code && BANK_NAMES[code]) || null;
}

// --- Plaka -----------------------------------------------------------------

const PLATE_SHAPE = /^(\d{2})([A-Z]{1,3})(\d{2,5})$/;
const PLATE_LETTERS = /^[ABCDEFGHIJKLMNOPRSTUVYZ]+$/;
const DIGITS_FOR_LETTERS = { 1: [4, 5], 2: [3, 4], 3: [2, 3] };

function splitPlate(value) {
  if (typeof value !== 'string') return null;
  const m = value.replace(/[\s-]/g, '').toUpperCase().match(PLATE_SHAPE);
  return m ? [m[1], m[2], m[3]] : null;
}

function isValidPlate(value, { strict = true } = {}) {
  const parts = splitPlate(value);
  if (!parts) return false;
  const [city, letters, digits] = parts;
  const c = Number(city);
  if (c < 1 || c > 81) return false;
  if (!strict) return true;
  if (!PLATE_LETTERS.test(letters)) return false;
  return DIGITS_FOR_LETTERS[letters.length].includes(digits.length);
}

function formatPlate(value, opts) {
  if (!isValidPlate(value, opts)) throw new Error(`Geçersiz plaka: ${value}`);
  return splitPlate(value).join(' ');
}

// --- Telefon ---------------------------------------------------------------

function nationalDigits(value) {
  if (typeof value === 'number') value = String(value);
  if (typeof value !== 'string') return null;
  const t = value.trim();
  if (/[^\d\s()+.\-]/.test(t)) return null;
  let s = t.replace(/\D/g, '');
  if (s.length === 12 && s.startsWith('90')) s = s.slice(2);
  else if (s.length === 11 && s.startsWith('0')) s = s.slice(1);
  return s.length === 10 ? s : null;
}

function phoneKind(national) {
  const first = national[0];
  if (first === '5') return 'mobile';
  if ('234'.includes(first)) return 'landline';
  if (['800', '850'].includes(national.slice(0, 3))) return 'service';
  return null;
}

function parsePhone(value) {
  const national = nationalDigits(value);
  if (national === null) return null;
  const kind = phoneKind(national);
  if (!kind) return null;
  return { e164: '+90' + national, national, kind };
}

function isValidPhone(value, { mobileOnly = false } = {}) {
  const p = parsePhone(value);
  if (!p) return false;
  return mobileOnly ? p.kind === 'mobile' : true;
}

function formatPhone(value) {
  const p = parsePhone(value);
  if (!p) throw new Error(`Geçersiz telefon numarası: ${value}`);
  const n = p.national;
  return `0${n.slice(0, 3)} ${n.slice(3, 6)} ${n.slice(6, 8)} ${n.slice(8)}`;
}

module.exports = {
  isValidTckn, generateTckn,
  isValidVkn, isValidTaxId, generateVkn,
  isValidIban, formatIban, ibanBankCode, ibanBankName, BANK_NAMES,
  isValidPlate, formatPlate,
  parsePhone, isValidPhone, formatPhone,
};
