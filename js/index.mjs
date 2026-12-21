import lib from './index.js';

export const {
  isValidTckn, generateTckn,
  isValidVkn, isValidTaxId, generateVkn,
  isValidIban, formatIban, ibanBankCode, ibanBankName, BANK_NAMES,
  isValidPlate, formatPlate,
  parsePhone, isValidPhone, formatPhone,
} = lib;

export default lib;
