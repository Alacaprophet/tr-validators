export type Rng = () => number;

export function isValidTckn(value: string | number): boolean;
export function generateTckn(rng?: Rng): string;

export function isValidVkn(value: string | number): boolean;
export function isValidTaxId(value: string | number): boolean;
export function generateVkn(rng?: Rng): string;

export function isValidIban(value: string): boolean;
export function formatIban(value: string): string;
export function ibanBankCode(value: string): string | null;
export function ibanBankName(value: string): string | null;
export const BANK_NAMES: Readonly<Record<string, string>>;

export interface PlateOptions { strict?: boolean }
export function isValidPlate(value: string, options?: PlateOptions): boolean;
export function formatPlate(value: string, options?: PlateOptions): string;

export type PhoneKind = 'mobile' | 'landline' | 'service';
export interface Phone {
  e164: string;
  national: string;
  kind: PhoneKind;
}
export function parsePhone(value: string | number): Phone | null;
export function isValidPhone(value: string | number, options?: { mobileOnly?: boolean }): boolean;
export function formatPhone(value: string | number): string;
