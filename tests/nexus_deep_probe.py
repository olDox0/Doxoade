# nexus_deep_probe.py
import sys
import os
from pathlib import Path

# Ancoragem
root = os.getcwd()
if root not in sys.path:
    sys.path.insert(0, root)

def test_central_boot():
    print("\n" + "="*60)
    print("🧪 [NEXUS DEEP PROBE: SISTEMAS ADJACENTES V2.0]")
    print("="*60)

    # 1. Ignitar os Sistemas via Boot Manager
    try:
        from doxoade.boot import ignite_background_systems
        ignite_background_systems(root)
        print("✅ Boot Manager: INICIALIZAÇÃO BEM-SUCEDIDA")
    except Exception as e:
        print(f"❌ Boot Manager FALHOU: {e}")
        import traceback
        traceback.print_exc()
        return

    # 2. Avaliar a Topologia do MetaPath
    print("\n📊 Topologia sys.meta_path:")
    v_finder = None
    s_finder = None
    
    for i, f in enumerate(sys.meta_path):
        if type(f).__name__ == "VulcanMetaFinder":
            v_finder = f
            print(f"   {i}. VulcanMetaFinder   ✅ [TIER 1 - ALTA PRIORIDADE]")
        elif type(f).__name__ == "ShadowFinder":
            s_finder = f
            print(f"   {i}. ShadowFinder       ✅ [VIGILÂNCIA NSR]")
        elif isinstance(f, type):
            # Estes são os que a gente apagava sem querer!
            print(f"   {i}. {f.__name__:<18} 🔒 [NATIVO DO PYTHON PRESERVADO]")
        else:
            print(f"   {i}. {type(f).__name__:<18} 🔹 [OUTROS]")

    # 3. Teste de Redirecionamento (A Prova Real)
    print("\n🎯 Teste de Redirecionamento Vulcan (Módulo: check):")
    if v_finder:
        # Simulamos o que o Python faz quando lê: import doxoade.commands.check
        spec = v_finder.find_spec("doxoade.commands.check", None)
        if spec and "v_check" in str(spec.origin):
            print(f"   ✅ SUCESSO ABSOLUTO! Redirecionado para: {os.path.basename(spec.origin)}")
        else:
            print(f"   ❌ FALHA NO REDIRECIONAMENTO.")
            print(f"      Origin retornado: {spec.origin if spec else 'None'}")
            print(f"      (Verifique se o binário .pyd existe na pasta bin)")
    else:
        print("   ❌ VulcanMetaFinder não foi encontrado no sys.meta_path.")
        
    print("="*60 + "\n")

if __name__ == "__main__":
    test_redirection_logic = test_central_boot
    test_central_boot()