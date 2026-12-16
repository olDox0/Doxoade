# doxoade/commands/vitality_sys/crypto.py
"""DRAFT — Fronteira criptográfica e envelope de chaves do Vitality.

ML-KEM encapsula o segredo usado para proteger uma DEK; a cifra de registros é
AEAD. A DEK é por contexto/geração, não se executa KEM para cada registro.
Backend, parâmetros finais e custódia serão aprovados na Fase 2.
"""
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class KemKeyPair:
    """Par ML-KEM em memória; a chave privada nunca deve ser persistida em claro."""
    public_key: bytes
    private_key: bytes


@dataclass(frozen=True, slots=True)
class EncryptedKeyEnvelope:
    """Envelope versionado que protege uma DEK de contexto."""
    format_version: int
    key_version: int
    kem_parameter_set: str
    kem_ciphertext: bytes
    kdf_salt: bytes
    wrap_nonce: bytes
    wrapped_data_key: bytes


class KemBackend(Protocol):
    """Contrato de backend ML-KEM conforme versão/errata aprovadas."""
    def generate_keypair(self) -> KemKeyPair:
        """Gerar par de chaves pelo backend validado."""
        ...

    def encapsulate(self, public_key: bytes) -> tuple[bytes, bytes]:
        """Retornar ciphertext KEM e segredo compartilhado."""
        ...

    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """Recuperar segredo compartilhado."""
        ...


class KdfBackend(Protocol):
    """Derivação de chave com separação de domínio/contexto."""
    def derive(self, secret: bytes, salt: bytes, info: bytes, length: int) -> bytes:
        """Derivar KEK de tamanho solicitado por KDF aprovada."""
        ...


class AeadBackend(Protocol):
    """Contrato de criptografia autenticada."""
    def encrypt(self, plaintext: bytes, key: bytes, associated_data: bytes) -> tuple[bytes, bytes]:
        """Retornar nonce e ciphertext autenticado."""
        ...

    def decrypt(
        self, nonce: bytes, ciphertext: bytes, key: bytes, associated_data: bytes
    ) -> bytes:
        """Autenticar e descriptografar; falhar se houver adulteração."""
        ...


class KeyProvider(Protocol):
    """Custódia de chave privada por plataforma/contexto."""
    def load_keypair(self, context_id: str, key_version: int) -> KemKeyPair | None:
        """Carregar par existente; privada somente em memória protegida."""
        ...

    def store_keypair(
        self, context_id: str, key_version: int, keypair: KemKeyPair
    ) -> None:
        """Persistir privada por mecanismo seguro, nunca em texto claro."""
        ...

    def load_index_key(self, context_id: str) -> bytes:
        """Carregar chave independente usada para índices HMAC opacos."""
        ...


class EnvelopeCrypto:
    """Orquestrar DEK por contexto, KEM, KDF, AEAD e rotação de chaves."""
    def __init__(
        self, kem: KemBackend, kdf: KdfBackend,
        aead: AeadBackend, key_provider: KeyProvider,
    ) -> None:
        """Receber backends e key provider por injeção explícita."""
        raise NotImplementedError("DRAFT: Fase 2")

    def create_context_data_key(
        self, context_id: str, key_version: int
    ) -> tuple[bytes, EncryptedKeyEnvelope]:
        """Gerar DEK e envelope KEM-wrapped para uma geração de chave."""
        raise NotImplementedError("DRAFT: Fase 2")

    def unwrap_context_data_key(
        self, context_id: str, envelope: EncryptedKeyEnvelope
    ) -> bytes:
        """Desencapsular e recuperar DEK por meio da chave privada protegida."""
        raise NotImplementedError("DRAFT: Fase 2")

    def encrypt_record(
        self, data_key: bytes, plaintext: bytes, associated_data: bytes
    ) -> bytes:
        """Cifrar um registro com nonce único e AEAD."""
        raise NotImplementedError("DRAFT: Fase 2")

    def decrypt_record(
        self, data_key: bytes, envelope: bytes, associated_data: bytes
    ) -> bytes:
        """Autenticar e descriptografar um registro."""
        raise NotImplementedError("DRAFT: Fase 2")


class IndexDeriver:
    """Derivar identificadores opacos HMAC; não expor contexto/data no SQLite."""
    def __init__(self, key_provider: KeyProvider) -> None:
        """Usar chave de índice distinta das DEKs."""
        raise NotImplementedError("DRAFT: Fase 2")

    def context_index(self, context_id: str) -> str:
        """Derivar índice determinístico opaco de contexto."""
        raise NotImplementedError("DRAFT: Fase 2")

    def slot_index(self, context_id: str, local_day: str) -> str:
        """Derivar índice opaco do par contexto + dia local."""
        raise NotImplementedError("DRAFT: Fase 2")
