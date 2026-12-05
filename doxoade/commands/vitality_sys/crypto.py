# doxoade/commands/vitality_sys/crypto.py
"""DRAFT — Fronteira criptográfica.

ML-KEM-768 é KEM, não cifra payloads diretamente. Backend, AEAD, KDF e key
provider serão escolhidos na Fase 2. Proibido implementar criptografia própria.
"""
from typing import Protocol


class KemBackend(Protocol):
    """Contrato para implementação ML-KEM compatível com FIPS 203."""
    def encapsulate(self, public_key: bytes) -> tuple[bytes, bytes]:
        """Retornar ciphertext KEM e segredo compartilhado."""
        ...

    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """Recuperar segredo compartilhado com backend validado."""
        ...


class AeadBackend(Protocol):
    """Contrato para criptografia autenticada de payload."""
    def encrypt(self, plaintext: bytes, key: bytes, associated_data: bytes) -> tuple[bytes, bytes]:
        """Retornar nonce e ciphertext autenticado."""
        ...

    def decrypt(
        self, nonce: bytes, ciphertext: bytes, key: bytes, associated_data: bytes
    ) -> bytes:
        """Autenticar e descriptografar; falhar se adulterado."""
        ...


class KeyProvider(Protocol):
    """Abstração de custódia da chave privada/contextual."""
    def load_private_key(self, context_id: str) -> bytes:
        """Carregar via mecanismo seguro da plataforma."""
        ...

    def store_private_key(self, context_id: str, protected_key: bytes) -> None:
        """Armazenar somente material de chave protegido."""
        ...


class EnvelopeCrypto:
    """Orquestrar KEM, KDF, proteção da DEK e AEAD."""
    def __init__(self, kem: KemBackend, aead: AeadBackend, key_provider: KeyProvider) -> None:
        """Receber dependências explícitas; nunca escolher backend implicitamente."""
        raise NotImplementedError("DRAFT: Fase 2")

    def encrypt_payload(self, context_id: str, plaintext: bytes, aad: bytes) -> bytes:
        """Produzir envelope versionado e autenticado."""
        raise NotImplementedError("DRAFT: Fase 2")

    def decrypt_payload(self, context_id: str, envelope: bytes, aad: bytes) -> bytes:
        """Validar envelope, recuperar DEK e autenticar payload."""
        raise NotImplementedError("DRAFT: Fase 2")
