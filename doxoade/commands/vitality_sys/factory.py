# doxoade/commands/vitality_sys/factory.py
"""DRAFT — Composition root do Vitality System.

Único ponto que instancia configuração, backend criptográfico, repositório,
storage e serviço. Importações de dependências opcionais devem ser lazy.
"""
from doxoade.commands.vitality_sys.service import VitalityService


def build_vitality_service() -> VitalityService:
    """Construir grafo de dependências para CLI, IDE ou startup.

    Fluxo previsto:
    1. Carregar configurações sem abrir o banco se o módulo estiver desabilitado.
    2. Selecionar backend criptográfico validado para a plataforma.
    3. Construir KeyProvider, IndexDeriver, Repository, Storage e Service.
    4. Inicializar banco somente após autorização e configuração válida.
    """
    raise NotImplementedError("DRAFT: Fase 2/4")
