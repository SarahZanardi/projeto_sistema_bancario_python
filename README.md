# Criando um Sistema Bancário com Python (DIO) — Versão Aprimorada

Este projeto implementa um **Sistema Bancário** didático em Python com duas interfaces:
1. **CLI** (linha de comando) para operações rápidas.
2. **Dashboard com Streamlit** para visualização amigável e pronta para postar screenshots no LinkedIn.

## ⚙️ Funcionalidades
- Cadastro de clientes e contas (corrente).
- Depósito, saque, transferência.
- Extrato com histórico paginado.
- Validações e limites de segurança (ex.: valor mínimo, saldo insuficiente, limites diários de saque).
- Persistência simples em arquivo (`data/banco.json`).
- Relatórios/visões (saldo total do banco, top clientes por movimentação, filtros por período).

## 🧱 Arquitetura
- `src/bank/models.py`: Modelos de domínio (Cliente, Conta, Transação) com **Pydantic**.
- `src/bank/service.py`: Regras de negócio (operações bancárias).
- `app_cli.py`: Interface de linha de comando.
- `app_streamlit.py`: Dashboard com Streamlit.
- `data/banco.json`: Persistência local em JSON (criado automaticamente).
- `tests/` (opcional): esqueleto para testes.

## 🚀 Como rodar
```bash
# 1) Crie e ative um venv (opcional, mas recomendado)
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 2) Instale dependências
pip install -r requirements.txt

# 3) CLI (modo terminal)
python app_cli.py

# 4) Dashboard (modo visual)
streamlit run app_streamlit.py
```

## 💡 Dicas para o LinkedIn
- Faça uma captura do dashboard mostrando: saldo total, tabela de transações e um extrato filtrado por período.
- Sugestão de copy:
> Hoje finalizei meu projeto **Sistema Bancário em Python** (desafio DIO) 🚀
> Criei uma versão com **CLI e Dashboard (Streamlit)**, incluindo cadastros, depósitos, saques, transferências e extrato com filtros.  
> Reforcei práticas de **validação, persistência e design de domínio**.  
> Repo no GitHub: _[seu link aqui]_  
> #Python #DIO #Streamlit #DataApps #Portfólio

## 🗂 Estrutura de Pastas
```
projeto_sistema_bancario_python/
├─ app_cli.py
├─ app_streamlit.py
├─ requirements.txt
├─ README.md
├─ data/
│  └─ banco.json
└─ src/
   └─ bank/
      ├─ __init__.py
      ├─ models.py
      └─ service.py
```

## 🧪 Próximos Passos
- Adicionar testes unitários com `pytest`.
- Criptografar dados sensíveis (ex.: hashing de senhas) e autenticação de usuário.
- Substituir JSON por SQLite/PostgreSQL.
- Containerizar com Docker e publicar no Streamlit Community Cloud.

---

Projeto gerado automaticamente em: 2025-08-18