from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime, date
from .models import Cliente, Conta, Transacao, TipoTransacao

class BancoService:
    def __init__(self, data_path: str = "data/banco.json"):
        self.data_path = Path(data_path)
        self.data_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.data_path.exists():
            self._save({"clientes": [], "contas": [], "transacoes": []})

    def _load(self) -> Dict:
        with open(self.data_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self, data: Dict) -> None:
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

    # ---------------- CRUD Cliente ----------------
    def criar_cliente(self, nome: str, documento: str, email: str) -> Cliente:
        db = self._load()
        if any(c["documento"] == documento for c in db["clientes"]):
            raise ValueError("Documento já cadastrado.")
        cliente = Cliente(nome=nome, documento=documento, email=email)
        db["clientes"].append(cliente.model_dump())
        self._save(db)
        return cliente

    def listar_clientes(self) -> List[Cliente]:
        db = self._load()
        return [Cliente(**c) for c in db["clientes"]]

    # ---------------- Conta ----------------
    def criar_conta(self, cliente_id: str) -> Conta:
        db = self._load()
        if not any(c["id"] == cliente_id for c in db["clientes"]):
            raise ValueError("Cliente não encontrado.")
        conta = Conta(cliente_id=cliente_id)
        db["contas"].append(conta.model_dump())
        self._save(db)
        return conta

    def listar_contas(self) -> List[Conta]:
        db = self._load()
        return [Conta(**c) for c in db["contas"]]

    def obter_conta(self, numero: str) -> Optional[Conta]:
        db = self._load()
        for c in db["contas"]:
            if c["numero"] == numero:
                return Conta(**c)
        return None

    def _atualizar_conta(self, conta: Conta) -> None:
        db = self._load()
        for i, c in enumerate(db["contas"]):
            if c["numero"] == conta.numero:
                db["contas"][i] = conta.model_dump()
                break
        self._save(db)

    # ---------------- Transações ----------------
    def depositar(self, conta_numero: str, valor: float, descricao: str = "") -> Transacao:
        conta = self.obter_conta(conta_numero)
        if not conta:
            raise ValueError("Conta não encontrada.")
        conta.depositar(valor)
        self._atualizar_conta(conta)
        tx = Transacao(tipo=TipoTransacao.DEPOSITO, conta_destino=conta.numero, valor=valor, descricao=descricao)
        self._registrar_transacao(tx)
        return tx

    def sacar(self, conta_numero: str, valor: float, descricao: str = "") -> Transacao:
        conta = self.obter_conta(conta_numero)
        if not conta:
            raise ValueError("Conta não encontrada.")
        if not conta.pode_sacar(valor):
            raise ValueError("Saque não permitido (saldo/limite).")
        conta.registrar_saque(valor)
        self._atualizar_conta(conta)
        tx = Transacao(tipo=TipoTransacao.SAQUE, conta_origem=conta.numero, valor=valor, descricao=descricao)
        self._registrar_transacao(tx)
        return tx

    def transferir(self, origem_numero: str, destino_numero: str, valor: float, descricao: str = "") -> List[Transacao]:
        if origem_numero == destino_numero:
            raise ValueError("Contas de origem e destino devem ser diferentes.")
        origem = self.obter_conta(origem_numero)
        destino = self.obter_conta(destino_numero)
        if not origem or not destino:
            raise ValueError("Conta de origem ou destino não encontrada.")
        if not origem.pode_sacar(valor):
            raise ValueError("Transferência não permitida (saldo/limite).")
        # efetiva
        origem.registrar_saque(valor)
        destino.depositar(valor)
        self._atualizar_conta(origem)
        self._atualizar_conta(destino)
        tx_out = Transacao(tipo=TipoTransacao.TRANSFERENCIA, conta_origem=origem.numero, conta_destino=destino.numero, valor=valor, descricao=descricao or "Transferência enviada")
        tx_in  = Transacao(tipo=TipoTransacao.TRANSFERENCIA, conta_origem=origem.numero, conta_destino=destino.numero, valor=valor, descricao="Transferência recebida")
        self._registrar_transacao(tx_out)
        self._registrar_transacao(tx_in)
        return [tx_out, tx_in]

    def _registrar_transacao(self, tx: Transacao) -> None:
        db = self._load()
        db["transacoes"].append(tx.model_dump())
        self._save(db)

    def extrato(self, conta_numero: str, inicio: Optional[date] = None, fim: Optional[date] = None) -> List[Transacao]:
        db = self._load()
        txs = []
        for t in db["transacoes"]:
            if t.get("conta_origem") == conta_numero or t.get("conta_destino") == conta_numero:
                txs.append(Transacao(**t))
        if inicio:
            txs = [t for t in txs if t.timestamp.date() >= inicio]
        if fim:
            txs = [t for t in txs if t.timestamp.date() <= fim]
        return sorted(txs, key=lambda x: x.timestamp, reverse=True)

    # ---------------- Relatórios ----------------
    def saldo_total_banco(self) -> float:
        return sum(c.saldo for c in self.listar_contas())

    def top_clientes_por_movimento(self, k: int = 5) -> List[dict]:
        db = self._load()
        valor_por_cliente = {}
        for t in db["transacoes"]:
            envolvidas = [t.get("conta_origem"), t.get("conta_destino")]
            for num in envolvidas:
                if not num:
                    continue
                conta = next((c for c in db["contas"] if c["numero"] == num), None)
                if conta:
                    cli_id = conta["cliente_id"]
                    valor_por_cliente[cli_id] = valor_por_cliente.get(cli_id, 0) + abs(t["valor"])
        # agrega com nomes
        clientes = {c["id"]: c["nome"] for c in db["clientes"]}
        ranking = [{"cliente_id": cid, "nome": clientes.get(cid, "Desconhecido"), "movimentado": v} for cid, v in valor_por_cliente.items()]
        ranking.sort(key=lambda x: x["movimentado"], reverse=True)
        return ranking[:k]