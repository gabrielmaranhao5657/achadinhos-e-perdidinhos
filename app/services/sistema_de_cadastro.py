from app.dao import PessoaDAO


# Serviço usado pelo menu POO para concentrar ações do cadastro.
class SistemaDeCadastro:
    def __init__(self, pessoa_dao=None):
        self.__pessoa_dao = pessoa_dao or PessoaDAO()

    def cadastrarPessoa(self, pessoa):
        return self.__pessoa_dao.cadastrar(pessoa)

    def listarPessoas(self):
        return self.__pessoa_dao.listar()

    def buscarPessoa(self, nome):
        return self.__pessoa_dao.buscar_por_nome(nome.strip())

    def buscarPorMatricula(self, matricula):
        return self.__pessoa_dao.buscar_por_matricula(matricula.strip())
