"""Synthetic recovery-input transport verifier.

This tool never validates or restores a real recovery key. It checks that a
known 58-character ASCII fixture reaches Python unchanged and without a BOM.
"""
from __future__ import annotations

import sys

EXPECTED = b"A" * 58


def main() -> int:
    raw = sys.stdin.buffer.read()
    line_terminator = raw.endswith((bytes((10,)), bytes((13,))))
    checks = {
        "BYTE_COUNT_58": len(raw) == 58,
        "ASCII_ONLY": all(byte < 128 for byte in raw),
        "NO_UTF8_BOM": not raw.startswith(bytes.fromhex("efbbbf")),
        "NO_NUL": 0 not in raw,
        "NO_CR_LF": 10 not in raw and 13 not in raw,
        "EXACT_SYNTHETIC_FIXTURE": raw == EXPECTED,
    }
    for name, ok in checks.items():
        print(f"{name}={'OK' if ok else 'FAIL'}")
    print(f"RAW_BYTE_COUNT={len(raw)}")
    print(f"NON_ASCII_BYTE_COUNT={sum(byte >= 128 for byte in raw)}")
    print(f"UTF8_BOM_PRESENT={'YES' if raw.startswith(bytes.fromhex('efbbbf')) else 'NO'}")
    print(f"LINE_TERMINATOR_PRESENT={'YES' if line_terminator else 'NO'}")
    return 0 if all(checks.values()) else 2


if __name__ == "__main__":
    raise SystemExit(main())
