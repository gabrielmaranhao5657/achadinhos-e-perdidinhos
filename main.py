from app.models import Aluno, Professor, TecnicoAdministrativo
from app.services import SistemaDeCadastro
from database.conexao import inicializar_banco


def _ler_inteiro(mensagem):
    while True:
        try:
            return int(input(mensagem))
        except ValueError:
            print("Digite um número inteiro.")


def _ler_altura():
    while True:
        try:
            return float(input("Altura em metros: ").replace(",", "."))
        except ValueError:
            print("Digite uma altura válida, por exemplo 1.70.")


def _cadastrar_pessoa(sistema):
    print("1 - Aluno\n2 - Professor\n3 - Técnico administrativo")
    tipo = input("Tipo de pessoa: ").strip()
    nome = input("Nome: ").strip()
    idade = _ler_inteiro("Idade: ")
    altura = _ler_altura()

    if tipo == "1":
        pessoa = Aluno(nome, idade, altura, input("Matrícula: ").strip())
    elif tipo == "2":
        pessoa = Professor(nome, idade, altura, input("Disciplina: ").strip())
    elif tipo == "3":
        pessoa = TecnicoAdministrativo(nome, idade, altura, input("Setor: ").strip())
    else:
        print("Tipo inválido.")
        return

    pessoa_id = sistema.cadastrarPessoa(pessoa)
    print(f"Pessoa cadastrada com o número {pessoa_id}.")


def _listar_pessoas(sistema):
    pessoas = sistema.listarPessoas()
    if not pessoas:
        print("Ainda não há pessoas cadastradas.")
        return

    for pessoa in pessoas:
        print(pessoa.SeApresentar())


def _buscar_pessoa(sistema):
    print("1 - Buscar por nome\n2 - Buscar por matrícula")
    opcao = input("Como deseja buscar? ").strip()
    if opcao == "1":
        pessoa = sistema.buscarPessoa(input("Nome: "))
    elif opcao == "2":
        pessoa = sistema.buscarPorMatricula(input("Matrícula: "))
    else:
        print("Opção inválida.")
        return

    if pessoa is None:
        print("Pessoa não encontrada.")
    else:
        print(pessoa.SeApresentar())


def _demonstrar_polimorfismo():
    # A mesma chamada produz uma apresentação diferente para cada subclasse.
    pessoas = [
        Aluno("Ana", 16, 1.60, "2026001"),
        Professor("Bruno", 38, 1.75, "História"),
        TecnicoAdministrativo("Carla", 29, 1.68, "Biblioteca"),
    ]
    for pessoa in pessoas:
        print(pessoa.SeApresentar())


def menu(sistema=None):
    sistema = sistema or SistemaDeCadastro()
    # O loop mantém o menu aberto até a opção de saída.
    while True:
        print(
            "\nSistema de Cadastro de Pessoas"
            "\n1 - Cadastrar pessoa"
            "\n2 - Listar pessoas"
            "\n3 - Buscar pessoa"
            "\n4 - Demonstrar apresentações (polimorfismo)"
            "\n0 - Sair"
        )
        opcao = input("Escolha: ").strip()

        if opcao == "1":
            _cadastrar_pessoa(sistema)
        elif opcao == "2":
            _listar_pessoas(sistema)
        elif opcao == "3":
            _buscar_pessoa(sistema)
        elif opcao == "4":
            _demonstrar_polimorfismo()
        elif opcao == "0":
            print("Até logo.")
            break
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    inicializar_banco()
    menu()
