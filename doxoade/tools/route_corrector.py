# doxoade/tools/route_corrector.py
"""
Sistema de Correção Automática de Rotas de Comandos.
Objetivo: Sugerir caminhos corretos quando há erros de importação (typos, módulos renomeados).
Separação de Concerns: Apenas análise e sugestão. Não modifica arquivos.
"""
import difflib
from pathlib import Path
from typing import List, Tuple, Optional, Dict
import re

class RouteCorrector:
    """Analisa rotas quebradas e sugere correções baseadas em módulos existentes."""
    
    def __init__(self, base_dir: Optional[Path] = None):
        self.base_dir = base_dir or Path(__file__).resolve().parents[1]
        self.available_modules = self._scan_available_modules()
        self.cli_file = self.base_dir / "cli.py"
    
    def _scan_available_modules(self) -> List[str]:
        """
        Escaneia todos os módulos Python disponíveis no projeto.
        Fluxo:
        1. Busca todos os arquivos .py
        2. Converte caminhos em dotted paths (ex: doxoade/tools/foo.py -> doxoade.tools.foo)
        3. Retorna lista de módulos disponíveis
        """
        modules = []
        
        for py_file in self.base_dir.rglob("*.py"):
            # Ignorar __pycache__, venv, etc.
            if any(part in str(py_file) for part in ['__pycache__', '.git', 'venv', 'node_modules']):
                continue
            
            # Converter caminho em dotted path
            rel_path = py_file.relative_to(self.base_dir)
            parts = list(rel_path.parts)
            
            # Remover .py do último elemento
            if parts[-1].endswith('.py'):
                parts[-1] = parts[-1][:-3]
            
            # Remover __init__
            if parts[-1] == '__init__':
                parts = parts[:-1]
            
            if parts:
                dotted_path = '.'.join(parts)
                modules.append(dotted_path)
        
        return sorted(modules)
    
    def suggest_correction(self, broken_path: str, top_n: int = 5) -> List[Tuple[str, float]]:
        """
        Sugere correções para um caminho quebrado.
        Fluxo:
        1. Calcula similaridade com todos os módulos disponíveis
        2. Usa difflib para fuzzy matching
        3. Retorna top N sugestões com score de similaridade
        """
        suggestions = []
        
        for module in self.available_modules:
            # Calcular similaridade
            similarity = difflib.SequenceMatcher(None, broken_path, module).ratio()
            
            if similarity > 0.6:  # Threshold mínimo
                suggestions.append((module, similarity))
        
        # Ordenar por similaridade (decrescente)
        suggestions.sort(key=lambda x: x[1], reverse=True)
        
        return suggestions[:top_n]
    
    def analyze_broken_route(self, broken_route: str) -> dict:
        """
        Analisa uma rota quebrada e gera relatório de correção.
        Fluxo:
        1. Extrai module_path e attribute da rota (ex: "doxoade.foo:bar" -> "doxoade.foo", "bar")
        2. Busca correções para o module_path
        3. Retorna relatório estruturado
        """
        # Parsear rota
        if ':' in broken_route:
            module_path, attribute = broken_route.split(':', 1)
        else:
            module_path = broken_route
            attribute = None
        
        # Buscar sugestões
        suggestions = self.suggest_correction(module_path)
        
        # Gerar rotas corrigidas
        corrected_routes = []
        for suggested_module, similarity in suggestions:
            if attribute:
                corrected_route = f"{suggested_module}:{attribute}"
            else:
                corrected_route = suggested_module
            
            corrected_routes.append({
                'route': corrected_route,
                'similarity': similarity,
                'diff': self._generate_diff(module_path, suggested_module)
            })
        
        # Buscar linha no cli.py (se existir)
        cli_line_info = self._find_cli_line(module_path)
        
        return {
            'broken_route': broken_route,
            'broken_module': module_path,
            'attribute': attribute,
            'suggestions': corrected_routes,
            'total_available': len(self.available_modules),
            'cli_line_info': cli_line_info
        }
    
    def _find_cli_line(self, broken_module: str) -> Optional[Dict]:
        """
        Busca a linha no cli.py onde o módulo está registrado.
        Fluxo:
        1. Abre cli.py
        2. Busca linhas com o padrão 'comando': 'modulo:atributo'
        3. Retorna informação da linha encontrada
        """
        if not self.cli_file.exists():
            return None
        
        try:
            with open(self.cli_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            for i, line in enumerate(lines, 1):
                # Buscar padrão: 'comando': 'modulo_quebrado
                if broken_module in line and "'" in line:
                    return {
                        'line_number': i,
                        'line_content': line.strip(),
                        'file_path': str(self.cli_file)
                    }
        except Exception:
            pass
        
        return None
    
    def _generate_diff(self, original: str, suggested: str) -> str:
        """
        Gera diff visual entre caminho original e sugerido.
        Exemplo: "doxoade.research.machine_leaning" -> "doxoade.research.machine_learning"
        """
        # Encontrar diferença
        orig_parts = original.split('.')
        sugg_parts = suggested.split('.')
        
        diff_parts = []
        for i, (o, s) in enumerate(zip(orig_parts, sugg_parts)):
            if o != s:
                diff_parts.append(f"[{o} -> {s}]")
            else:
                diff_parts.append(o)
        
        # Adicionar partes extras
        if len(sugg_parts) > len(orig_parts):
            diff_parts.extend(sugg_parts[len(orig_parts):])
        
        return '.'.join(diff_parts)
    
    def format_report(self, analysis: dict) -> str:
        """Formata relatório de correção para exibição."""
        lines = []
        
        lines.append(f"\n{'='*70}")
        lines.append(f"🔧 CORREÇÃO DE ROTA SUGERIDA")
        lines.append(f"{'='*70}")
        lines.append(f"\n❌ Rota quebrada: {analysis['broken_route']}")
        lines.append(f"   Módulo não encontrado: {analysis['broken_module']}")
        
        # Mostrar linha no cli.py se encontrada
        if analysis['cli_line_info']:
            cli_info = analysis['cli_line_info']
            lines.append(f"\n📍 Arquivo: {cli_info['file_path']}")
            lines.append(f"   Linha {cli_info['line_number']}: {cli_info['line_content']}")
        
        if analysis['suggestions']:
            lines.append(f"\n✅ Sugestões de correção:")
            for i, sugg in enumerate(analysis['suggestions'], 1):
                similarity_pct = sugg['similarity'] * 100
                lines.append(f"\n   {i}. {sugg['route']}")
                lines.append(f"      Similaridade: {similarity_pct:.1f}%")
                lines.append(f"      Diff: {sugg['diff']}")
            
            # Dica específica se encontrou linha no cli.py
            if analysis['cli_line_info']:
                best_suggestion = analysis['suggestions'][0]['route']
                lines.append(f"\n💡 Ação recomendada:")
                lines.append(f"   Edite a linha {analysis['cli_line_info']['line_number']} em cli.py:")
                lines.append(f"   Substitua por: '{best_suggestion}'")
        else:
            lines.append(f"\n⚠️  Nenhuma sugestão encontrada.")
            lines.append(f"   Total de módulos disponíveis: {analysis['total_available']}")
        
        lines.append(f"\n{'='*70}\n")
        
        return '\n'.join(lines)


# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do route_corrector...")
    
    # Teste 1: Instanciação
    print("\n[TESTE 1] Instanciação do corrector")
    try:
        corrector = RouteCorrector()
        print(f"[OK] Corrector criado. {len(corrector.available_modules)} módulos disponíveis")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
    
    # Teste 2: Análise de rota quebrada (caso real do usuário)
    print("\n[TESTE 2] Análise de rota quebrada (machine_leaning -> machine_learning)")
    try:
        broken_route = "doxoade.research.machine_leaning.ml_cmd.clones_cli:clones_cli"
        analysis = corrector.analyze_broken_route(broken_route)
        report = corrector.format_report(analysis)
        print(report)
        print(f"[OK] Teste 2 passou. {len(analysis['suggestions'])} sugestões geradas")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
