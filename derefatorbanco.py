import json
import textwrap
import datetime
from abc import ABC, abstractclassmethod, abstractproperty
from pathlib import Path

ARQUIVO_DADOS = "banco_dados.json"
ARQUIVO_LOG = "logs_transacoes.txt"


# ===================== UTIL =====================

def nome_exibicao(cliente):
    # Nome para exibir em listagens (PF = nome; PJ = razão social)
    return getattr(cliente, "Nome", getattr(cliente, "Razão_social", ""))


# ===================== ITERADOR DE CONTAS =====================

class ContasIterador:
    def __init__(self, contas):
        self.contas = contas
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        try:
            conta = self.contas[self._index]
            return f"""\
            Agência:\t{conta.agencia}
            Número:\t\t{conta.numero}
            Titular:\t{nome_exibicao(conta.cliente)}
            Saldo:\t\tR$ {conta.saldo:.2f}
        """
        except IndexError:
            raise StopIteration
        finally:
            self._index += 1


# ===================== CLIENTES =====================

class Cliente(ABC):
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []
        self.indice_conta = 0
    
    def realizar_transacao(self, conta, transacao):
        if len(conta.historico.transacoes_do_dia()) >= 3:
            print("\n ===Você excedeu o número de transações permitidas para hoje! ===")
            return

        transacao.registrar(conta)
    
    def adicionar_conta(self, conta):
        self.contas.append(conta)

    @abstractclassmethod
    def identificar(self):
        pass


class PessoaFisica(Cliente):
    def __init__(self, nome, cpf, data_nascimento, endereco):
        super().__init__(endereco)
        self.nome = nome
        self.cpf = cpf
        self.data_nascimento = data_nascimento

    def identificar(self):
        return f"Pessoa Física: {self.nome} (CPF: {self.cpf})"


class PessoaJuridica(Cliente):
    def __init__(self, razao_social, cnpj, endereco):
        super().__init__(endereco)
        self.razao_social = razao_social
        self.cnpj = cnpj

    def identificar(self):
        return f"Pessoa Jurídica: {self.razao_social} (CNPJ: {self.cnpj})"

    def to_dict(self):
        d = self._base_dict()
        d.update({
            "tipo": "PJ",
            "razao_social": self.razao_social,
            "cnpj": self.cnpj,
        })
        return d


# ===================== CONTA / HISTÓRICO =====================

class Conta(ABC):
    def __init__(self, agencia, numero, cliente):
        self._agencia = agencia
        self._numero = numero
        self._cliente = cliente
        self._saldo = 0
        self._historico = []
        self._saques_diarios = 0
        self._ultima_data_saque = None

    @property
    def numero(self):
        return self._numero

    @property
    def agencia(self):
        return self._agencia

    @property
    def cliente(self):
        return self._cliente

    @property
    def saldo(self):
        return self._saldo
   
    @property
    def historico(self):
        return self._historico

    def depositar(self, valor):
        if valor > 0:
            self._saldo += valor
            self._historico.append(f"{datetime.datetime.now()} - Depósito: R$ {valor:.2f}")
            print(f"=== Depósito de R$ {valor:.2f} Realizado na Conta {self._numero} ===")
        else:
            print("\nOperação falhou! Valor inválido.")

    def sacar(self, valor, limite=500, limite_saques=3):
        hoje = datetime.date.today()

        # resetar contagem se mudou o dia
        if self._ultima_data_saque != hoje:
           self._saques_diarios = 0
           self._ultima_data_saque = hoje

        if valor > self._saldo:
            print("\nOperação falhou! Saldo insuficiente.")
        elif valor > limite:
            print("\nOperação falhou! O saque excede o limite de R$ 500,00.")
        elif self._saques_diarios >= limite_saques:
            print("\nOperação falhou! Limite de 3 saques diários atingido.")
        elif valor > 0:
            self._saldo -= valor
            self._saques_diarios += 1
            self._historico.append(f"{datetime.datetime.now()} - Saque: R$ {valor:.2f}")
            print(f"=== Saque de R$ {valor:.2f} Realizado na conta {self._numero} ===")
        else:
            print("\nOperação falhou! Valor inválido.")

    def extrato(self):
        print("\n========= Extrato =========")
        for h in self._historico:
            print(h)
        print(f"Saldo atual: R$ {self._saldo:.2f}")
        print("===========================")


class ContaCorrente(Conta):
    def __init__(self, agencia, numero, cliente):
        super().__init__(agencia, numero, cliente)

# ========================
# Funções auxiliares
# ========================

def salvar_dados(clientes, contas, arquivo="banco.json"):
    dados = {
        "clientes": [c.__dict__ for c in clientes],
        "contas": [
            {
                "agencia": conta.agencia,
                "numero": conta.numero,
                "saldo": conta.saldo,
                "cliente": conta.cliente.identificar(),
            }
            for conta in contas
        ],
    }
    with open(arquivo, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)


def buscar_conta(agencia, numero, contas):
    for conta in contas:
        if conta.agencia == agencia and conta.numero == numero:
            return conta
    return None


def menu():
    menu = """\n
    ================ MENU ================
    [1] Depositar
    [2] Sacar
    [3] Extrato
    [4] Criar Cliente
    [5] Criar Conta
    [6] Listar Contas
    [0] Sair
    => """
    return input(textwrap.dedent(menu))



def filtrar_cliente(doc, clientes):
    for cliente in clientes:
        if isinstance(cliente, PessoaFisica) and cliente.cpf == doc:
            return cliente
        if isinstance(cliente, PessoaJuridica) and cliente.cnpj == doc:
            return cliente
    return None


def recuperar_conta_cliente(cliente):
    if not cliente.contas:
        print("\nCliente não possui conta!")
        return None

    if len(cliente.contas) == 1:
        return cliente.contas[0]

    print("\n--- Contas do cliente ---")
    for c in cliente.contas:
        print(f"Agência: {c.agencia} | Número: {c.numero} | Saldo: R$ {c.saldo:.2f}")
    numero = input("Informe o número da conta desejada: ").strip()
    for c in cliente.contas:
        if str(c.numero) == numero:
            return c

    print("\nConta não encontrada!")
    return None




#@log_transacao
def depositar(clientes, contas):
    #doc = input("Informe o CPF/CNPJ do cliente: ").strip()
    cliente = filtrar_cliente(clientes)

    if not cliente:
        print("\nCliente não encontrado!")
        return

    try:
        valor = float(input("Informe o valor do depósito: "))
    except ValueError:
        print("\nValor inválido!")
        return

    transacao = depositar(valor)

    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return

    cliente.realizar_transacao(conta, transacao)
    salvar_dados(clientes, contas)


#@log_transacao
def sacar(clientes, contas):
    #doc = input("Informe o CPF/CNPJ do cliente: ").strip()
    cliente = filtrar_cliente(clientes)

    if not cliente:
        print("\nCliente não encontrado!")
        return

    try:
        valor = float(input("Informe o valor do Saque: "))
    except ValueError:
        print("\nValor inválido!")
        return

    transacao = sacar(valor)

    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return

    cliente.realizar_transacao(conta, transacao)
    salvar_dados(clientes, contas)


#@log_transacao
def exibir_extrato(clientes, contas):
    #doc = input("Informe o CPF/CNPJ do cliente: ").strip()
    cliente = filtrar_cliente(clientes)

    if not cliente:
        print("\nCliente não encontrado!")
        return

    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return

    print("\n================ EXTRATO ================")
    movimentos = list(conta.historico.gerar_relatorio())
    if not movimentos:
        print("Não foram realizadas movimentações")
    '''else:
        for t in movimentos:
            print(f"{t['data']}\n{t['tipo']}:\n\tR$ {t['valor']:.2f}")
    print(f"\nSaldo:\n\tR$ {conta.saldo:.2f}")
    print("==========================================")'''


#@log_transacao
def criar_cliente(clientes, contas):
    tipo = input("Tipo de cliente [pf/pj]: ").strip().lower()
    if tipo not in ("pf", "pj"):
        print("\nTipo inválido! Use 'pf' ou 'pj'.")
        return

    if tipo == "pf":
        cpf = input("Informe o CPF (somente números): ").strip()
        if filtrar_cliente(cpf, clientes):
            print("\nJá existe cliente PF com esse CPF!")
            return
        nome = input("Informe o nome completo: ").strip()
        data_nascimento = input("Informe a data de nascimento (dd-mm-aaaa): ").strip()
        endereco = input("Informe o endereço (logradouro, nro - bairro - cidade/sigla estado): ").strip()
        cliente = PessoaFisica(nome=nome, data_nascimento=data_nascimento, cpf=cpf, endereco=endereco)
    else:
        cnpj = input("Informe o CNPJ (somente números): ").strip()
        if filtrar_cliente(cnpj, clientes):
            print("\nJá existe cliente PJ com esse CNPJ!")
            return
        razao = input("Informe a Razão Social: ").strip()
        endereco = input("Informe o Endereço (logradouro, nro - bairro - cidade/sigla estado): ").strip()
        cliente = PessoaJuridica(razao_social=razao, cnpj=cnpj, endereco=endereco)

    clients_before = len(clients := clients if 'clients' in globals() else [])  # no-op to avoid linter warning
    clientes.append(cliente)
    print("\n=== Cliente criado com sucesso! ===")
    salvar_dados(clientes, contas)


#@log_transacao
def criar_conta(clientes, contas):
    #doc = input("Informe o CPF/CNPJ do cliente: ").strip()
    cliente = filtrar_cliente(clientes)

    if not cliente:
        print("\nCliente não encontrado!")
        return

    numero_conta = (max([c.numero for c in contas], default=0) + 1)
    conta = ContaCorrente.nova_conta(cliente=cliente, numero=numero_conta, limite=500, limite_saques=3)
    contas.append(conta)
    cliente.adicionar_conta(conta)

    print("\n=== Conta criada com sucesso! ===")
    salvar_dados(clientes, contas)


def listar_contas(contas):
    if not contas:
        print("\nNão há contas cadastradas.")
        return
    for conta in ContasIterador(contas):
        print("=" * 100)
        print(textwrap.dedent(str(conta)))




def main():
    clientes = []
    contas = []
    numero_conta = 1

    while True:
        opcao = menu()

        if opcao == "1":
            agencia = input("Agência: ")
            numero = input("Número da conta: ")
            conta = buscar_conta(agencia, numero, contas)

            if conta:
                valor = float(input("Valor do depósito: "))
                conta.depositar(valor)
            else:
                print("Conta não encontrada.")

        elif opcao == "2":
            agencia = input("Agência: ")
            numero = input("Número da conta: ")
            conta = buscar_conta(agencia, numero, contas)

            if conta:
                valor = float(input("Valor do saque: "))
                conta.sacar(valor)
            else:
                print("Conta não encontrada.")

        elif opcao == "3":
            agencia = input("Agência: ")
            numero = input("Número da conta: ")
            conta = buscar_conta(agencia, numero, contas)
            print(f"\n\n\nAgência: {conta.agencia}  \nConta: {conta.numero}  \nCliente: {conta.cliente.identificar()} => Saldo: R$ {conta.saldo:.2f}")
               
            if conta:
                conta.extrato()
            else:
                print("Conta não encontrada.")

        elif opcao == "4":
            tipo = input("Cliente é [1] Pessoa Física ou [2] Pessoa Jurídica? ")
            

            if tipo == "1":
                nome = input("Nome: ")
                cpf = input("CPF: ")
                nascimento = input("Data de nascimento: ")
                endereco = input("Endereço: ")
                cliente = PessoaFisica(nome, cpf, nascimento, endereco)
            elif tipo == "2":
                razao = input("Razão Social: ")
                cnpj = input("CNPJ: ")
                endereco = input("Endereço: ")
                cliente = PessoaJuridica(razao, cnpj, endereco)
            else:
                print("Tipo inválido.")
                continue

            clientes.append(cliente)
            print("=== Cliente criado com sucesso! ===")

        elif opcao == "5":
            if not clientes:
                print("Crie um cliente antes de criar conta.")
                continue

            cliente_id = int(input("Informe um ID para o Cliente: "))
            if cliente_id < 0 or cliente_id >= len(clientes):
                print("Cliente inválido.")
                continue

            cliente = clientes[cliente_id]
            agencia = "0001"
            conta = ContaCorrente(agencia, str(numero_conta), cliente)
            cliente.adicionar_conta(conta)
            contas.append(conta)
            numero_conta += 1
            print("=== Conta criada com sucesso! ===")

        elif opcao == "6":
            for conta in contas:
                print(f"Agência: {conta.agencia} | Conta: {conta.numero} | Cliente: {conta.cliente.identificar()} | Saldo: R$ {conta.saldo:.2f}")
            if not contas:
                print("Não Existem Contas Cadastradas.")    
        elif opcao == "0":
            salvar_dados(clientes, contas)
            print("Saindo... Dados salvos em banco.json")
            break

        else:
            print("Opção inválida, tente novamente.")


if __name__ == "__main__":
    main()
