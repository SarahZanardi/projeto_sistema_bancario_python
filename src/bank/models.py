from __future__ import annotations
from pydantic import BaseModel, Field, field_validator
from typing import Literal, Optional
from datetime import datetime
from enum import Enum
import uuid

class TipoTransacao(str, Enum):
    DEPOSITO = "DEPOSITO"
    SAQUE = "SAQUE"
    TRANSFERENCIA = "TRANSFERENCIA"

class Transacao(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    conta_origem: Optional[str] = None
    conta_destino: Optional[str] = None
    tipo: TipoTransacao
    valor: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    descricao: str = ""

    @field_validator("valor")
    @classmethod
    def valor_positivo(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Valor deve ser positivo.")
        return float(v)

class Cliente(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    nome: str
    documento: str  # CPF
    email: str

class Conta(BaseModel):
    numero: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    cliente_id: str
    saldo: float = 0.0
    limite_saque_diario: float = 1000.0
    saques_hoje: float = 0.0
    atualizacao: datetime = Field(default_factory=datetime.utcnow)

    def pode_sacar(self, valor: float) -> bool:
        if valor <= 0:
            return False
        if valor > self.saldo:
            return False
        if self.saques_hoje + valor > self.limite_saque_diario:
            return False
        return True

    def registrar_saque(self, valor: float) -> None:
        self.saldo -= valor
        self.saques_hoje += valor
        self.atualizacao = datetime.utcnow()

    def depositar(self, valor: float) -> None:
        if valor <= 0:
            raise ValueError("Depósito deve ser positivo.")
        self.saldo += valor
        self.atualizacao = datetime.utcnow()