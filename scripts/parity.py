"""Python ve JS sürümlerini aynı rastgele girdilerle çalıştırıp karşılaştırır.

    python scripts/parity.py

Fark çıkarsa ilk birkaçını yazar ve 1 ile çıkar.
"""

import json
import os
import random
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python", "src"))

import tr_validators as p  # noqa: E402

JS = r"""
const v = require(process.argv[1]);
const cases = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = cases.map(c => [
  v.isValidTckn(c), v.isValidVkn(c), v.isValidIban(c), v.isValidPlate(c),
  (v.parsePhone(c) || { e164: null }).e164,
]);
process.stdout.write(JSON.stringify(out));
"""


def make_cases(rng):
    alpha = "0123456789 -+()ABCQWTRabc"
    cases = []
    for _ in range(20000):
        n = rng.choice([10, 11, 12, 13, 26])
        cases.append("".join(rng.choice(alpha) for _ in range(n)))
    cases += [p.generate_tckn(rng) for _ in range(500)]
    cases += [p.generate_vkn(rng) for _ in range(500)]
    cases += ["TR" + "".join(rng.choice("0123456789") for _ in range(24)) for _ in range(3000)]
    for _ in range(3000):
        letters = "".join(rng.choice("ABCQXZ") for _ in range(rng.randint(1, 4)))
        cases.append("%02d %s %s" % (rng.randint(0, 90), letters, rng.randint(1, 99999)))
    return cases


def main():
    cases = make_cases(random.Random(42))
    py = [[p.is_valid_tckn(c), p.is_valid_vkn(c), p.is_valid_iban(c),
           p.is_valid_plate(c), (p.parse_phone(c) or (None,))[0]] for c in cases]

    res = subprocess.run(
        ["node", "-e", JS, os.path.join(ROOT, "js")],
        input=json.dumps(cases), capture_output=True, text=True, check=True,
    )
    js = json.loads(res.stdout)

    diffs = [(c, a, b) for c, a, b in zip(cases, py, js) if a != b]
    print("%d girdi denendi, %d fark" % (len(cases), len(diffs)))
    for c, a, b in diffs[:10]:
        print("  %r\n    py: %s\n    js: %s" % (c, a, b))
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main())
