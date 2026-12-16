# -*- coding: utf-8 -*-
# research/language/scripts/08_fetch_tatoeba.py
"""
Baixa o corpus EN-PT (manythings.org/anki/por-eng.zip), extrai, salva em
research/language/data/tatoeba_en_pt/, e cria LICENSE/ATTRIBUTION/meta.

Modos:
  (sem args)     baixa se não existir; valida se existir
  --force        re-baixa
  --selftest     valida arquivos existentes
"""
import hashlib
import json
import sys
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "tatoeba_en_pt"
TSV = DATA_DIR / "sentences.tsv"
ZIP = DATA_DIR / "por-eng.zip"
META = DATA_DIR / "download_meta.json"
LICENSE = DATA_DIR / "LICENSE.md"
ATTRIBUTION = DATA_DIR / "ATTRIBUTION.md"

URL = "https://www.manythings.org/anki/por-eng.zip"

LICENSE_TEXT = """# Licença — Corpus EN-PT (Tatoeba via manythings.org)

Este corpus é derivado do **Tatoeba** (https://tatoeba.org), distribuído sob
**Creative Commons Attribution 2.0 France (CC-BY 2.0 FR)**.

Texto completo: https://creativecommons.org/licenses/by/2.0/fr/legalcode

**Resumo:**
- Pode copiar, distribuir, exibir, executar e criar obras derivadas.
- **Atribuição obrigatória** ao Tatoeba como fonte.
- Sem restrições adicionais sobre a obra derivada.

**Uso neste projeto:** treinar modelos de desambiguação (pesquisa). Não é
redistribuído como parte do Doxoade.
"""

ATTRIBUTION_TEXT = """# Atribuição — Corpus EN-PT

**Fonte:** Tatoeba (https://tatoeba.org), via manythings.org/anki
**Licença:** CC-BY 2.0 FR
**Data de acesso:** {date}
**URL:** {url}
**SHA-256:** {sha256}

**Agradecimento formal (ProDeNov 6.1.7):** Agradecemos à comunidade Tatoeba
pela disponibilização deste corpus sob licença permissiva.
"""


def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try:
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def download_zip() -> bool:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if ZIP.exists() and not ("--force" in sys.argv):
        safe_print(f"[INFO] ZIP já existe: {ZIP} ({ZIP.stat().st_size} bytes)")
        return True
    safe_print(f"[INFO] Baixando {URL} ...")
    headers = {
        "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/125.0.0.0 Safari/537.36")
    }
    try:
        req = urllib.request.Request(URL, headers=headers)
        with urllib.request.urlopen(req, timeout=60) as resp, \
             open(ZIP, "wb") as out:
            import shutil
            shutil.copyfileobj(resp, out)
        safe_print(f"[OK] Baixado: {ZIP} ({ZIP.stat().st_size} bytes)")
        return True
    except Exception as e:
        safe_print(f"[ER] Falha no download: {type(e).__name__}: {e}")
        return False


def extract_tsv() -> bool:
    if TSV.exists() and not ("--force" in sys.argv):
        safe_print(f"[INFO] TSV já existe: {TSV} ({TSV.stat().st_size} bytes)")
        return True
    if not ZIP.exists():
        return False
    try:
        with zipfile.ZipFile(ZIP) as zf:
            names = zf.namelist()
            safe_print(f"[INFO] Conteúdo do ZIP: {names}")
            # pega o primeiro .txt (manythings usa por.txt)
            # Prefere 'por.txt' (corpus); ignora '_about.txt' (readme)
            candidates = [n for n in names if n.endswith(".txt")]
            txt = None
            for c in candidates:
                if c.lower() == "por.txt":
                    txt = c
                    break
            if txt is None:
                # fallback: primeiro .txt que não começa com '_'
                for c in candidates:
                    if not c.startswith("_"):
                        txt = c
                        break
            if txt is None and candidates:
                txt = candidates[0]
            with zf.open(txt) as src, open(TSV, "wb") as dst:
                dst.write(src.read())
        safe_print(f"[OK] TSV extraído: {TSV} ({TSV.stat().st_size} bytes)")
        return True
    except Exception as e:
        safe_print(f"[ER] Falha na extração: {type(e).__name__}: {e}")
        return False


def write_license_and_attribution() -> None:
    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sha = sha256_file(TSV) if TSV.exists() else "unknown"
    LICENSE.write_text(LICENSE_TEXT, encoding="utf-8")
    ATTRIBUTION.write_text(
        ATTRIBUTION_TEXT.format(date=date, url=URL, sha256=sha),
        encoding="utf-8",
    )
    meta = {
        "source": "Tatoeba via manythings.org/anki",
        "url": URL,
        "license": "CC-BY 2.0 FR",
        "accessed_at": datetime.now(timezone.utc).isoformat(),
        "sha256": sha,
        "bytes": TSV.stat().st_size if TSV.exists() else 0,
    }
    META.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    safe_print("[OK] LICENSE.md, ATTRIBUTION.md, download_meta.json")


def _selftest() -> int:
    safe_print("[SELFTEST] Validando corpus...")
    fails = []
    for p in (TSV, LICENSE, ATTRIBUTION, META):
        if not p.exists():
            fails.append(f"arquivo ausente: {p}")
    if TSV.exists() and TSV.stat().st_size == 0:
        fails.append("TSV vazio")
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails:
            safe_print(f"  - {f}")
        return 2
    safe_print(f"[SELFTEST OK] TSV={TSV.stat().st_size}B, licença presente")
    return 0


def main() -> int:
    if "--selftest" in sys.argv:
        return _selftest()
    if not download_zip():
        return 1
    if not extract_tsv():
        return 1
    write_license_and_attribution()
    return _selftest()


if __name__ == "__main__":
    sys.exit(main())
