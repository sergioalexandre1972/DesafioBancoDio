# 🏦 Sistema Bancário em Python

Este projeto é um **sistema bancário simplificado**, desenvolvido em Python, que simula as principais operações de um banco real.  
O sistema foi estruturado em **Programação Orientada a Objetos (POO)** e utiliza **JSON** como base de dados para persistência das informações.

---

## 🚀 Funcionalidades

- 📥 **Depósito** em conta
- 💸 **Saque** com as seguintes regras:
  - Limite de **3 saques por dia**  
  - Limite de **R$ 500,00 por saque**
- 📜 **Extrato bancário** por conta
- 👤 **Cadastro de clientes**
  - Pessoa Física: Nome, CPF, Endereço, Data de Nascimento
  - Pessoa Jurídica: Razão Social, CNPJ, Endereço
- 🏦 **Criação de contas bancárias**
  - Associação de conta ao cliente
  - Numeração sequencial
- 📋 **Listagem de contas**
- 💾 **Persistência em JSON**
  - Clientes e contas são salvos automaticamente em arquivos `.json`
- ⏳ Registro da **data e hora de cada transação**

---

## 📂 Estrutura do Projeto


---

## 📖 Exemplo de Uso

### Menu Principal

Ao rodar o programa (`python banco.py`), o menu exibirá:

=============== MENU ================

[1] Depositar

[2] Sacar

[3] Extrato

[4] Nova conta

[5] Listar contas

[6] Novo usuário

[7] Sair


### Fluxo de Operações

1. Criar um usuário (Pessoa Física ou Jurídica)  
2. Criar uma conta associada ao usuário  
3. Realizar depósitos e saques  
4. Consultar extrato  

---

## 🔧 Tecnologias Utilizadas

- Python 3.x
- Módulos padrão:
  - `textwrap`
  - `abc` (classes abstratas)
  - `datetime`
  - `json`

---

## 📌 Regras de Negócio

- Cada conta está vinculada a um único cliente (PF ou PJ).
- O sistema permite múltiplas contas por cliente.
- O limite de saque é **3 saques diários** e **R$ 500,00 por saque**.
- O extrato exibe todas as movimentações da conta.

---

## 💡 Melhorias Futuras

- Autenticação com senha por cliente
- Tipos diferentes de conta (corrente, poupança)
- Transferências entre contas
- Relatórios financeiros
- Interface gráfica (GUI) ou versão web com Flask/Django

---

## 👨‍💻 Autor

Projeto desenvolvido como exercício de **Python e POO** para simular operações bancárias de forma didática e próxima da realidade.



