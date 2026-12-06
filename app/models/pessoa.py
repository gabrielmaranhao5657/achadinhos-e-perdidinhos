# Classe base com os dados que todas as pessoas compartilham.
class Pessoa:
    def __init__(self, nome, idade=None, altura=None):
        # O prefixo duplo indica atributos privados da classe.
        self.__nome = nome
        self.__idade = idade
        self.__altura = altura

    def SeApresentar(self):
        # As subclasses sobrescrevem este método com sua apresentação específica.
        return f"Olá, meu nome é {self.__nome}."

    def getNome(self):
        return self.__nome

    def setNome(self, novo_nome):
        self.__nome = novo_nome

    def getIdade(self):
        return self.__idade

    def setIdade(self, nova_idade):
        self.__idade = nova_idade

    def getAltura(self):
        return self.__altura

    def setAltura(self, nova_altura):
        self.__altura = nova_altura
