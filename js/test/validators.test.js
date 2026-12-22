'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const v = require('..');

// Basit deterministik RNG, testler her çalıştırmada aynı sayıları görsün
function seeded(seed) {
  return () => {
    seed = (seed * 1103515245 + 12345) % 2147483648;
    return seed / 2147483648;
  };
}

test('tckn: geçerli örnekler', () => {
  assert.ok(v.isValidTckn('10000000146'));
  assert.ok(v.isValidTckn(10000000146));
  assert.ok(v.isValidTckn(' 100 000 001 46 '));
});

test('tckn: geçersiz örnekler', () => {
  for (const bad of ['10000000147', '10000000156', '01234567890', '1000000014',
    '1000000014a', '', null, undefined, true, 1.5]) {
    assert.equal(v.isValidTckn(bad), false, String(bad));
  }
});

test('tckn: üretilenler her zaman geçerli', () => {
  const rng = seeded(1923);
  for (let i = 0; i < 2000; i++) assert.ok(v.isValidTckn(v.generateTckn(rng)));
});

test('vkn: üretilenler geçerli, son hane bozulunca geçersiz', () => {
  const rng = seeded(5);
  for (let i = 0; i < 2000; i++) {
    const n = v.generateVkn(rng);
    assert.ok(v.isValidVkn(n), n);
    const wrong = n.slice(0, 9) + ((Number(n[9]) + 1) % 10);
    assert.equal(v.isValidVkn(wrong), false);
  }
});

test('vergi no: VKN ve TCKN birlikte', () => {
  assert.ok(v.isValidTaxId('10000000146'));
  assert.ok(v.isValidTaxId(v.generateVkn(seeded(3))));
  assert.equal(v.isValidTaxId('123'), false);
});

test('iban', () => {
  const good = 'TR330006100519786457841326';
  assert.ok(v.isValidIban(good));
  assert.ok(v.isValidIban('tr33 0006 1005 1978 6457 8413 26'));
  assert.equal(v.isValidIban('TR340006100519786457841326'), false);
  assert.equal(v.isValidIban('DE89370400440532013000'), false);
  assert.equal(v.isValidIban(null), false);
  assert.equal(v.formatIban(good), 'TR33 0006 1005 1978 6457 8413 26');
  assert.equal(v.ibanBankCode(good), '00061');
  assert.equal(v.ibanBankName(good), null);
  assert.throws(() => v.formatIban('TR00'));
});

test('plaka', () => {
  for (const ok of ['34 A 1234', '34 A 12345', '06 AB 123', '06 AB 1234', '35 ABC 12', '34abc123', '81 ZZ 999']) {
    assert.ok(v.isValidPlate(ok), ok);
  }
  for (const bad of ['00 A 1234', '82 A 1234', '34 A 123', '34 ABC 1234', '34 A 123456', '34 AB 12345', '34 QW 123', '34 ABCD 12', '']) {
    assert.equal(v.isValidPlate(bad), false, bad);
  }
  assert.ok(v.isValidPlate('34 QW 123', { strict: false }));
  assert.equal(v.formatPlate('34abc123'), '34 ABC 123');
});

test('telefon', () => {
  for (const ok of ['0532 123 45 67', '05321234567', '5321234567', '+90 532 123 45 67',
    '905321234567', '(532) 123-4567', 5321234567]) {
    const p = v.parsePhone(ok);
    assert.deepEqual(p, { e164: '+905321234567', national: '5321234567', kind: 'mobile' }, String(ok));
  }
  assert.equal(v.parsePhone('0212 555 00 00').kind, 'landline');
  assert.equal(v.parsePhone('0850 222 00 00').kind, 'service');
  for (const bad of ['0632 123 45 67', '0900 123 45 67', '532 123 45', '+1 532 123 4567', '0532 abc 45 67', null]) {
    assert.equal(v.parsePhone(bad), null, String(bad));
  }
  assert.equal(v.isValidPhone('0212 555 00 00', { mobileOnly: true }), false);
  assert.equal(v.formatPhone('+905321234567'), '0532 123 45 67');
});
