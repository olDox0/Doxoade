#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Diagnóstico do HTML do Bash Manual para ajustar o chunker.
"""
import urllib.request
import re
from pathlib import Path
from bs4 import BeautifulSoup

# Baixar o HTML
url = "https://tiswww.case.edu/php/chet/bash/bash.html"
print(f"[*] Baixando {url}...")

req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=30) as response:
    html = response.read().decode('utf-8')

print(f"[*] HTML baixado: {len(html)} bytes")

# Salvar para análise
output_path = Path.home() / ".doxoade" / "debug" / "bash_manual_sample.html"
output_path.parent.mkdir(parents=True, exist_ok=True)
output_path.write_text(html, encoding='utf-8')
print(f"[*] Salvo em: {output_path}")

# Analisar estrutura
soup = BeautifulSoup(html, 'html.parser')

print("\n[*] Análise de Headers:")
headers = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
print(f"    Total de headers encontrados: {len(headers)}")

# Mostrar os primeiros 20 headers
for i, h in enumerate(headers[:20], 1):
    text = h.get_text(strip=True)[:80]
    print(f"    {i}. <{h.name}> {text}")

# Verificar se há anchors com IDs numéricos
print("\n[*] Procurando anchors com IDs numéricos (ex: SEC1, SEC2):")
anchors = soup.find_all('a', id=True)
numeric_anchors = [a for a in anchors if re.match(r'^SEC\d+', a.get('id', ''))]
print(f"    Encontrados: {len(numeric_anchors)}")
for a in numeric_anchors[:10]:
    print(f"    - {a.get('id')}: {a.get_text(strip=True)[:50]}")

# Verificar divs com class específicas
print("\n[*] Procurando divs com classes relevantes:")
divs = soup.find_all('div', class_=True)
unique_classes = set()
for div in divs:
    classes = div.get('class', [])
    unique_classes.update(classes)

relevant = [c for c in unique_classes if any(kw in c.lower() for kw in ['section', 'chapter', 'content'])]
print(f"    Classes relevantes: {relevant[:10]}")

# Verificar estrutura de parágrafos
print("\n[*] Estatísticas de elementos:")
print(f"    Parágrafos: {len(soup.find_all('p'))}")
print(f"    Tabelas: {len(soup.find_all('table'))}")
print(f"    Códigos: {len(soup.find_all('code'))}")
print(f"    Pré: {len(soup.find_all('pre'))}")

print("\n[*] Amostra dos primeiros 2000 caracteres do HTML:")
print("=" * 80)
print(html[:2000])
print("=" * 80)

print("\n[*] Diagnóstico completo!")
