from src.bank import BancoService
from datetime import datetime

def menu():
    print("""\n=== Sistema Bancário — CLI ===
1) Cadastrar cliente
2) Criar conta
3) Listar contas
4) Depositar
5) Sacar
6) Transferir
7) Extrato
8) Sumarização (saldo total / top clientes)
0) Sair
""")
    return input("Escolha: ").strip()

def main():
    banco = BancoService()
    while True:
        op = menu()
        try:
            if op == "1":
                nome = input("Nome: ")
                doc = input("CPF: ")
                email = input("Email: ")
                cliente = banco.criar_cliente(nome, doc, email)
                print("Cliente criado:", cliente.model_dump())
            elif op == "2":
                cid = input("ID do cliente: ")
                conta = banco.criar_conta(cid)
                print("Conta criada:", conta.model_dump())
            elif op == "3":
                for c in banco.listar_contas():
                    print(c.model_dump())
            elif op == "4":
                num = input("Conta destino: ")
                valor = float(input("Valor: "))
                print(banco.depositar(num, valor).model_dump())
            elif op == "5":
                num = input("Conta origem: ")
                valor = float(input("Valor: "))
                print(banco.sacar(num, valor).model_dump())
            elif op == "6":
                o = input("Conta origem: ")
                d = input("Conta destino: ")
                v = float(input("Valor: "))
                txs = banco.transferir(o, d, v)
                for t in txs:
                    print(t.model_dump())
            elif op == "7":
                num = input("Conta: ")
                inicio = input("Início (YYYY-MM-DD, vazio para ignorar): ").strip() or None
                fim = input("Fim (YYYY-MM-DD, vazio para ignorar): ").strip() or None
                inicio = datetime.strptime(inicio, "%Y-%m-%d").date() if inicio else None
                fim = datetime.strptime(fim, "%Y-%m-%d").date() if fim else None
                for t in banco.extrato(num, inicio, fim):
                    print(t.model_dump())
            elif op == "8":
                print("Saldo total do banco:", banco.saldo_total_banco())
                print("Top clientes:", banco.top_clientes_por_movimento())
            elif op == "0":
                print("Saindo...")
                break
            else:
                print("Opção inválida.")
        except Exception as e:
            print("Erro:", e)

if __name__ == "__main__":
    main()