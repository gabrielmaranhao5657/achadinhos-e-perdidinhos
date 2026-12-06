from app.models.pessoa import Pessoa


# Técnico herda os dados comuns de Pessoa e acrescenta o setor.
class TecnicoAdministrativo(Pessoa):
    def __init__(self, nome, idade, altura, setor):
        # Reaproveita a inicialização dos atributos comuns da classe base.
        super().__init__(nome, idade, altura)
        self.__setor = setor

    def SeApresentar(self):
        # Sobrescrita usada para demonstrar polimorfismo.
        return f"{super().SeApresentar()} Trabalho no setor {self.__setor}."

    def getSetor(self):
        return self.__setor

    def setSetor(self, novo_setor):
        self.__setor = novo_setor
