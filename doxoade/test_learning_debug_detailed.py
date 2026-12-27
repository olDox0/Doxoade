#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug Detalhado do _validate_with_lazaro
Mostra exatamente onde o método falha
"""
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.tools.doxcolors import Fore, Style

def test_validate_with_lazaro_detailed():
    print("=" * 70)
    print(f"{Fore.CYAN}{Style.BRIGHT}DEBUG DETALHADO: _validate_with_lazaro{Style.RESET_ALL}")
    print("=" * 70)
    
    from doxoade.core_database import get_db_connection
    from doxoade.learning import LearningEngine
    
    # Incidente de teste
    incident = {
        'finding_hash': 'test_debug_detailed_123',
        'file': 'doxoade/test_syntax_crash.py',
        'line': 3,  # CORRIGIDO: Linha 3, não 4!
        'message': "SyntaxError: invalid syntax",
        'category': 'SYNTAX'
    }
    
    # Código ANTES (com erro na linha 3)
    original_code = """def test():
    x = 1
    rom test import something  # Erro: 'rom' em vez de 'from'
    return x
"""
    
    # Código DEPOIS (corrigido na linha 3)
    corrected_code = """def test():
    x = 1
    from test import something  # Corrigido: 'from'
    return x
"""
    
    print(f"\n{Fore.YELLOW}Incidente:{Style.RESET_ALL}")
    print(f"  Linha: {incident['line']}")
    print(f"  Mensagem: {incident['message']}")
    
    print(f"\n{Fore.YELLOW}Código Original (linhas):{Style.RESET_ALL}")
    for i, line in enumerate(original_code.splitlines(), 1):
        marker = ">>>" if i == incident['line'] else "   "
        print(f"  {marker} {i:2} | {line}")
    
    print(f"\n{Fore.YELLOW}Código Corrigido (linhas):{Style.RESET_ALL}")
    for i, line in enumerate(corrected_code.splitlines(), 1):
        marker = ">>>" if i == incident['line'] else "   "
        print(f"  {marker} {i:2} | {line}")
    
    # Inicializa LearningEngine
    conn = get_db_connection()
    cursor = conn.cursor()
    engine = LearningEngine(cursor)
    
    # Testa _validate_with_lazaro passo a passo
    print(f"\n{Fore.CYAN}▶ Testando _validate_with_lazaro passo a passo:{Style.RESET_ALL}")
    print("-" * 70)
    
    lazaro = engine._get_lazaro()
    if not lazaro:
        print(f"  {Fore.RED}❌ Lázaro não disponível{Style.RESET_ALL}")
        return False
    
    print(f"  ✅ Lázaro disponível")
    
    line_num = incident.get('line', 0)
    print(f"  Line num: {line_num}")
    
    if not line_num:
        print(f"  {Fore.RED}❌ Line num é 0 ou None{Style.RESET_ALL}")
        return False
    
    orig_lines = original_code.splitlines()
    corr_lines = corrected_code.splitlines()
    
    print(f"  Original lines: {len(orig_lines)}")
    print(f"  Corrected lines: {len(corr_lines)}")
    
    if line_num > len(orig_lines) or line_num > len(corr_lines):
        print(f"  {Fore.RED}❌ Line num fora do range{Style.RESET_ALL}")
        return False
    
    orig_line = orig_lines[line_num - 1]
    corr_line = corr_lines[line_num - 1]
    
    print(f"\n  {Fore.YELLOW}Linha original (L{line_num}):{Style.RESET_ALL}")
    print(f"    '{orig_line}'")
    
    print(f"\n  {Fore.YELLOW}Linha corrigida (L{line_num}):{Style.RESET_ALL}")
    print(f"    '{corr_line}'")
    
    if orig_line == corr_line:
        print(f"\n  {Fore.RED}❌ Linhas são idênticas! Não há mudança para aprender.{Style.RESET_ALL}")
        return False
    
    print(f"\n  ✅ Linhas são diferentes")
    
    # Diagnostica com Lázaro
    error_msg = incident.get('message', '')
    error_type = incident.get('category', 'UNKNOWN')
    
    print(f"\n  {Fore.CYAN}▶ Diagnosticando com Lázaro v3.2:{Style.RESET_ALL}")
    print(f"    Error msg: {error_msg}")
    print(f"    Error type: {error_type}")
    
    diagnosis = lazaro.diagnose(error_msg, error_type)
    
    print(f"\n  {Fore.YELLOW}Diagnóstico do Lázaro:{Style.RESET_ALL}")
    print(f"    Categoria: {diagnosis.category}")
    print(f"    Confiança: {diagnosis.confidence:.2f}")
    print(f"    Fonte: {diagnosis.source}")
    print(f"    Diagnóstico: {diagnosis.diagnosis}")
    
    if diagnosis.confidence < 0.60:
        print(f"\n  {Fore.RED}❌ Confiança < 0.60{Style.RESET_ALL}")
        return False
    
    print(f"\n  ✅ Confiança >= 0.60")
    
    # Tenta registrar
    print(f"\n  {Fore.CYAN}▶ Tentando registrar no banco:{Style.RESET_ALL}")
    
    try:
        from doxoade.tools.alexandria.engine import alexandria_write, alexandria_flush
        from datetime import datetime, timezone
        
        # Registra em knowledge_lexicon
        alexandria_write("""
            INSERT OR REPLACE INTO knowledge_lexicon
            (finding_hash, message, category, snippet_broken, snippet_fixed,
             diff_patch, tags, first_seen, last_seen, occurrence_count)
            VALUES (?, ?, ?, ?, ?, ?, 'VALIDATED,LAZARO', ?, ?, 1)
        """, (
            incident.get('finding_hash', ''),
            incident.get('message', ''),
            incident.get('category', ''),
            orig_line,
            corr_line,
            f"-{orig_line}\n+{corr_line}",
            datetime.now(timezone.utc).isoformat(),
            datetime.now(timezone.utc).isoformat()
        ))
        
        print(f"  ✅ knowledge_lexicon registrado")
        
        # Registra em validated_corrections
        alexandria_write("""
            INSERT INTO validated_corrections
            (finding_hash, commit_hash, correction_type, validated_by,
             confidence, timestamp, file_path, line_num,
             error_type, error_message, original_code, corrected_code)
            VALUES (?, ?, 'INDUTIVE', ?, 0.85, ?, ?, ?, ?, ?, ?, ?)
        """, (
            incident.get('finding_hash', ''),
            'MANUAL',
            'LAZARO',
            datetime.now(timezone.utc).isoformat(),
            incident.get('file', ''),
            incident.get('line', 0),
            error_type,
            error_msg,
            orig_line,
            corr_line
        ))
        
        print(f"  ✅ validated_corrections registrado")
        
        # Flush
        print(f"\n  {Fore.CYAN}▶ Aguardando flush:{Style.RESET_ALL}")
        flush_ok = alexandria_flush(timeout=5.0)
        
        if flush_ok:
            print(f"  ✅ Flush completado")
        else:
            print(f"  {Fore.YELLOW}⚠️  Flush timeout{Style.RESET_ALL}")
        
        import time
        time.sleep(1.0)
        
        # Verifica se foi persistido
        print(f"\n  {Fore.CYAN}▶ Verificando persistência:{Style.RESET_ALL}")
        
        cursor = conn.execute("""
            SELECT COUNT(*) FROM validated_corrections WHERE finding_hash = ?
        """, (incident['finding_hash'],))
        vc_count = cursor.fetchone()[0]
        
        print(f"  validated_corrections: {vc_count} registros")
        
        cursor = conn.execute("""
            SELECT COUNT(*) FROM knowledge_lexicon
            WHERE finding_hash = ? AND tags LIKE '%VALIDATED%'
        """, (incident['finding_hash'],))
        kl_count = cursor.fetchone()[0]
        
        print(f"  knowledge_lexicon (VALIDATED): {kl_count} registros")
        
        if vc_count > 0 and kl_count > 0:
            print(f"\n  {Fore.GREEN}{Style.BRIGHT}✅ SUCESSO! Dados persistidos!{Style.RESET_ALL}")
            return True
        else:
            print(f"\n  {Fore.RED}❌ Dados NÃO persistidos{Style.RESET_ALL}")
            return False
        
    except Exception as e:
        print(f"\n  {Fore.RED}❌ Erro ao registrar: {e}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    try:
        success = test_validate_with_lazaro_detailed()
        
        print("\n" + "=" * 70)
        if success:
            print(f"{Fore.GREEN}{Style.BRIGHT}✅ DEBUG COMPLETO: Pipeline funcionando!{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}{Style.BRIGHT}❌ DEBUG COMPLETO: Pipeline com falhas{Style.RESET_ALL}")
        print("=" * 70)
        
        sys.exit(0 if success else 1)
        
    except Exception as e:
        print(f"\n{Fore.RED}❌ Erro fatal: {e}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
