import streamlit as st
import pandas as pd
from datetime import datetime, date
from src.bank import BancoService

st.set_page_config(page_title="Sistema Bancário - DIO", page_icon="💳", layout="wide")
st.title("💳 Sistema Bancário — Dashboard (Streamlit)")

banco = BancoService()

# Sidebar: ações
with st.sidebar:
    st.header("Ações")
    with st.expander("Cadastrar Cliente"):
        nome = st.text_input("Nome")
        doc = st.text_input("CPF")
        email = st.text_input("Email")
        if st.button("Criar Cliente"):
            try:
                cli = banco.criar_cliente(nome, doc, email)
                st.success(f"Cliente criado: {cli.nome} (id={cli.id})")
            except Exception as e:
                st.error(str(e))

    with st.expander("Criar Conta"):
        cid = st.text_input("ID do Cliente")
        if st.button("Criar Conta"):
            try:
                c = banco.criar_conta(cid)
                st.success(f"Conta criada: {c.numero}")
            except Exception as e:
                st.error(str(e))

    with st.expander("Depositar"):
        num = st.text_input("Conta destino (depósito)")
        val = st.number_input("Valor", min_value=0.01, step=0.01)
        if st.button("Depositar"):
            try:
                tx = banco.depositar(num, val, "Depósito via dashboard")
                st.success(f"Depósito OK: {tx.valor:.2f} -> {tx.conta_destino}")
            except Exception as e:
                st.error(str(e))

    with st.expander("Sacar"):
        numS = st.text_input("Conta origem (saque)")
        valS = st.number_input("Valor saque", min_value=0.01, step=0.01, key="saque")
        if st.button("Sacar"):
            try:
                tx = banco.sacar(numS, valS, "Saque via dashboard")
                st.success(f"Saque OK: {tx.valor:.2f} <- {tx.conta_origem}")
            except Exception as e:
                st.error(str(e))

    with st.expander("Transferir"):
        o = st.text_input("Conta origem (transferência)")
        d = st.text_input("Conta destino (transferência)")
        v = st.number_input("Valor transferência", min_value=0.01, step=0.01, key="transf")
        if st.button("Transferir"):
            try:
                txs = banco.transferir(o, d, v, "Transferência via dashboard")
                st.success(f"Transferência OK: {v:.2f} {o} -> {d}")
            except Exception as e:
                st.error(str(e))

# Dados
clientes = [c.model_dump() for c in banco.listar_clientes()]
contas = [c.model_dump() for c in banco.listar_contas()]

# Métricas principais
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Clientes", len(clientes))
with col2:
    st.metric("Contas", len(contas))
with col3:
    st.metric("Saldo Total do Banco", f"{banco.saldo_total_banco():.2f}")

# Tabelas
st.subheader("📋 Contas")
st.dataframe(pd.DataFrame(contas))

st.subheader("🏆 Top Clientes por Movimentação")
st.dataframe(pd.DataFrame(banco.top_clientes_por_movimento(10)))

# Extrato
st.subheader("📈 Extrato por Conta")
num_extrato = st.text_input("Informe o número da conta para extrato")
c1, c2 = st.columns(2)
with c1:
    inicio = st.date_input("Início (opcional)", value=None)
with c2:
    fim = st.date_input("Fim (opcional)", value=None)

if st.button("Carregar Extrato"):
    try:
        txs = banco.extrato(
            num_extrato,
            inicio if isinstance(inicio, date) else None,
            fim if isinstance(fim, date) else None,
        )
        df = pd.DataFrame([t.model_dump() for t in txs])
        if df.empty:
            st.info("Sem transações para o filtro informado.")
        else:
            st.dataframe(df)
            st.caption("Dica: use esse quadro para tirar um print bonito para o LinkedIn 😉")
    except Exception as e:
        st.error(str(e))

st.markdown("---")
st.caption("Projeto educacional — DIO • Python • Streamlit")