from app.models.pessoa import Pessoa


# Aluno herda os dados comuns de Pessoa e acrescenta sua matrícula.
class Aluno(Pessoa):
    def __init__(self, nome, idade, altura, matricula):
        # Reaproveita a inicialização dos atributos comuns da classe base.
        super().__init__(nome, idade, altura)
        self.__matricula = matricula

    def SeApresentar(self):
        # Sobrescrita usada para demonstrar polimorfismo.
        return f"{super().SeApresentar()} Sou aluno(a), matrícula {self.__matricula}."

    def getMatricula(self):
        return self.__matricula

    def setMatricula(self, nova_matricula):
        self.__matricula = nova_matricula
