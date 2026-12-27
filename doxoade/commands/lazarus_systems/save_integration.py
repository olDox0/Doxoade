# -*- coding: utf-8 -*-
# doxoade/commands/lazarus_systems/save_integration.py
"""
Integração SimilarityMatcher + save.py
Sugere correções automáticas baseadas em padrões similares antes do commit.

Arquitetura:
1. Analisa arquivos staged
2. Busca erros conhecidos no SimilarityMatcher
3. Sugere correções automáticas (dry-run)
4. Aplica com confirmação do dev

Performance:
- Análise: <100ms por arquivo
- Busca: <50ms por erro
- Total: <2s para 20 arquivos
"""

import sys
import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

# Garante que o caminho raiz do projeto esteja no sys.path
project_root = Path(__file__).resolve().parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.tools.doxcolors import Fore, Style
from doxoade.commands.lazarus_systems.similarity_matcher import SimilarityMatcher


@dataclass
class CorrectionSuggestion:
    """Sugestão de correção para um arquivo."""
    file_path: str
    line_num: int
    error_msg: str
    category: str
    snippet_broken: str
    snippet_fixed: str
    similarity: float
    confidence: float
    source: str
    auto_applicable: bool  # True se pode ser aplicado automaticamente


class SaveIntegration:
    """Integra SimilarityMatcher com o fluxo de save/commit."""
    
    def __init__(self):
        self.matcher = SimilarityMatcher()
        self.matcher.initialize()
    
    def analyze_staged_files(self, staged_files: List[str]) -> List[CorrectionSuggestion]:
        """
        Analisa arquivos staged e sugere correções.
        
        Parâmetros:
        -----------
        staged_files : List[str]
            Lista de arquivos staged para commit.
        
        Retorna:
        --------
        List[CorrectionSuggestion]
            Lista de sugestões de correção.
        """
        suggestions = []
        
        for file_path in staged_files:
            if not file_path.endswith('.py'):
                continue
            
            file_suggestions = self._analyze_file(file_path)
            suggestions.extend(file_suggestions)
        
        return suggestions
    
    def _analyze_file(self, file_path: str) -> List[CorrectionSuggestion]:
        """Analisa um arquivo individual em busca de erros conhecidos."""
        suggestions = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # Tenta compilar para detectar SyntaxError
            try:
                compile(''.join(lines), file_path, 'exec')
            except SyntaxError as e:
                # Busca correção similar
                error_msg = str(e)
                line_num = e.lineno or 0
                
                if line_num > 0 and line_num <= len(lines):
                    snippet_broken = lines[line_num - 1].strip()
                    
                    match = self.matcher.get_best_correction(
                        error_msg=f"SyntaxError: {error_msg}",
                        snippet_broken=snippet_broken,
                        category="SYNTAX"
                    )
                    
                    if match:
                        suggestions.append(CorrectionSuggestion(
                            file_path=file_path,
                            line_num=line_num,
                            error_msg=error_msg,
                            category="SYNTAX",
                            snippet_broken=snippet_broken,
                            snippet_fixed=match.snippet_fixed,
                            similarity=match.similarity,
                            confidence=match.confidence,
                            source=match.source,
                            auto_applicable=match.similarity > 0.85
                        ))
            
            # Analisa padrões comuns (ex: imports não usados, variáveis não usadas)
            for i, line in enumerate(lines, 1):
                line_stripped = line.strip()
                
                # Padrão: import não usado
                if 'import' in line_stripped and not line_stripped.startswith('#'):
                    # Busca se há comentários indicando uso
                    if '# noqa' not in line and '# unused' not in line:
                        # Verifica se o import é usado no resto do arquivo
                        module_name = self._extract_module_name(line_stripped)
                        if module_name and not self._is_module_used(module_name, lines, i):
                            match = self.matcher.get_best_correction(
                                error_msg=f"'{module_name}' imported but unused",
                                snippet_broken=line_stripped,
                                category="DEADCODE"
                            )
                            
                            if match and match.similarity > 0.70:
                                suggestions.append(CorrectionSuggestion(
                                    file_path=file_path,
                                    line_num=i,
                                    error_msg=f"'{module_name}' imported but unused",
                                    category="DEADCODE",
                                    snippet_broken=line_stripped,
                                    snippet_fixed="",  # Remover linha
                                    similarity=match.similarity,
                                    confidence=match.confidence,
                                    source=match.source,
                                    auto_applicable=True
                                ))
        
        except Exception as e:
            print(f"{Fore.RED}[ER] Falha ao analisar {file_path}: {e}{Style.RESET_ALL}")
        
        return suggestions
    
    def _extract_module_name(self, import_line: str) -> Optional[str]:
        """Extrai nome do módulo de uma linha de import."""
        import re
        
        # from X import Y
        match = re.match(r'from\s+(\S+)\s+import', import_line)
        if match:
            return match.group(1)
        
        # import X
        match = re.match(r'import\s+(\S+)', import_line)
        if match:
            return match.group(1).split(',')[0].strip()
        
        return None
    
    def _is_module_used(self, module_name: str, lines: List[str], import_line: int) -> bool:
        """Verifica se um módulo é usado no arquivo."""
        # Extrai nome base do módulo
        base_name = module_name.split('.')[-1]
        
        # Busca uso nas linhas seguintes
        for i, line in enumerate(lines[import_line:], import_line + 1):
            # Ignora comentários
            if line.strip().startswith('#'):
                continue
            
            # Busca uso do módulo
            if base_name in line:
                return True
        
        return False
    
    def apply_corrections(self, suggestions: List[CorrectionSuggestion], auto_apply: bool = False) -> int:
        """
        Aplica correções sugeridas.
        
        Parâmetros:
        -----------
        suggestions : List[CorrectionSuggestion]
            Lista de sugestões.
        auto_apply : bool
            Se True, aplica automaticamente sem confirmação.
        
        Retorna:
        --------
        int
            Número de correções aplicadas.
        """
        applied = 0
        
        # Agrupa por arquivo
        by_file: Dict[str, List[CorrectionSuggestion]] = {}
        for s in suggestions:
            if s.file_path not in by_file:
                by_file[s.file_path] = []
            by_file[s.file_path].append(s)
        
        for file_path, file_suggestions in by_file.items():
            print(f"\n{Fore.CYAN}📄 {file_path}{Style.RESET_ALL}")
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                # Ordena por linha (decrescente) para não afetar índices
                file_suggestions.sort(key=lambda s: s.line_num, reverse=True)
                
                for suggestion in file_suggestions:
                    line_idx = suggestion.line_num - 1
                    
                    if line_idx >= len(lines):
                        continue
                    
                    # Mostra sugestão
                    print(f"\n  {Fore.YELLOW}Linha {suggestion.line_num}:{Style.RESET_ALL}")
                    print(f"    {Fore.RED}- {lines[line_idx].rstrip()}{Style.RESET_ALL}")
                    
                    if suggestion.snippet_fixed:
                        print(f"    {Fore.GREEN}+ {suggestion.snippet_fixed}{Style.RESET_ALL}")
                    else:
                        print(f"    {Fore.GREEN}+ (remover linha){Style.RESET_ALL}")
                    
                    print(f"    {Fore.CYAN}Similaridade: {suggestion.similarity:.2f} | Confiança: {suggestion.confidence:.2f}{Style.RESET_ALL}")
                    print(f"    {Fore.CYAN}Fonte: {suggestion.source}{Style.RESET_ALL}")
                    
                    # Aplica ou pede confirmação
                    if auto_apply and suggestion.auto_applicable:
                        apply = True
                    else:
                        response = input(f"  {Fore.YELLOW}Aplicar? [y/N]: {Style.RESET_ALL}").strip().lower()
                        apply = response == 'y'
                    
                    if apply:
                        if suggestion.snippet_fixed:
                            # Preserva indentação
                            indent = lines[line_idx][:len(lines[line_idx]) - len(lines[line_idx].lstrip())]
                            lines[line_idx] = indent + suggestion.snippet_fixed + '\n'
                        else:
                            # Remove linha
                            lines.pop(line_idx)
                        
                        applied += 1
                        print(f"  {Fore.GREEN}✔ Aplicado{Style.RESET_ALL}")
                    else:
                        print(f"  {Fore.DIM}⚠ Ignorado{Style.RESET_ALL}")
                
                # Salva arquivo modificado
                if applied > 0:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.writelines(lines)
                    print(f"\n  {Fore.GREEN}✔ Arquivo salvo{Style.RESET_ALL}")
            
            except Exception as e:
                print(f"  {Fore.RED}✘ Erro ao processar {file_path}: {e}{Style.RESET_ALL}")
        
        return applied
    
    def get_stats(self) -> Dict:
        """Retorna estatísticas da integração."""
        matcher_stats = self.matcher.get_stats()
        return {
            'matcher_initialized': matcher_stats['is_initialized'],
            'total_matches': matcher_stats['total_matches'],
            'lexicon_count': matcher_stats['lexicon_count'],
            'validated_count': matcher_stats['validated_count'],
        }


def test_save_integration():
    """Auto-teste da integração."""
    print("\n[TESTE] SaveIntegration")
    print("=" * 70)
    
    integration = SaveIntegration()
    
    stats = integration.get_stats()
    print(f"\n[STATS]")
    print(f"  Matcher initialized: {stats['matcher_initialized']}")
    print(f"  Total matches: {stats['total_matches']}")
    print(f"  - Lexicon: {stats['lexicon_count']}")
    print(f"  - Validated: {stats['validated_count']}")
    
    # Testa análise de arquivo com erro
    print("\n[TESTE 1] Análise de arquivo com SyntaxError")
    print("-" * 70)
    
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        test_file = f.name
        f.write("def test():\n")
        f.write("    x = 1\n")
        f.write("    rom test import something\n")  # Erro: 'rom' em vez de 'from'
        f.write("    return x\n")
    
    try:
        suggestions = integration._analyze_file(test_file)
        print(f"  Sugestões encontradas: {len(suggestions)}")
        
        for s in suggestions:
            print(f"\n  Sugestão:")
            print(f"    Linha: {s.line_num}")
            print(f"    Erro: {s.error_msg}")
            print(f"    Categoria: {s.category}")
            print(f"    Similaridade: {s.similarity:.3f}")
            print(f"    Confiança: {s.confidence:.2f}")
            print(f"    Fonte: {s.source}")
            print(f"    Auto-aplicável: {s.auto_applicable}")
            print(f"    Snippet broken: {s.snippet_broken}")
            print(f"    Snippet fixed: {s.snippet_fixed}")
        
        assert len(suggestions) > 0, "Deveria encontrar pelo menos uma sugestão"
        print("\n  ✅ Teste 1 passou")
    
    finally:
        import os
        if os.path.exists(test_file):
            os.remove(test_file)
    
    print("\n" + "=" * 70)
    print("✅ Teste da SaveIntegration concluído")
    print("=" * 70)


if __name__ == "__main__":
    test_save_integration()
