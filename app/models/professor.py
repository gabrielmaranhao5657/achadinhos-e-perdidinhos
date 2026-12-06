from app.models.pessoa import Pessoa


# Professor herda os dados comuns de Pessoa e acrescenta a disciplina.
class Professor(Pessoa):
    def __init__(self, nome, idade, altura, disciplina):
        # Reaproveita a inicialização dos atributos comuns da classe base.
        super().__init__(nome, idade, altura)
        self.__disciplina = disciplina

    def SeApresentar(self):
        # Sobrescrita usada para demonstrar polimorfismo.
        return f"{super().SeApresentar()} Sou professor(a) de {self.__disciplina}."

    def getDisciplina(self):
        return self.__disciplina

    def setDisciplina(self, nova_disciplina):
        self.__disciplina = nova_disciplina
