# Representa o objeto descrito em uma publicação de achado ou perda.
class Item:
    def __init__(self, descricao, local, data, foto=None, titulo=None, categoria="Outros"):
        self.__titulo = titulo or descricao
        self.__descricao = descricao
        self.__categoria = categoria
        self.__local = local
        self.__data = data
        self.__foto = foto

    def getTitulo(self):
        return self.__titulo

    def setTitulo(self, novo_titulo):
        self.__titulo = novo_titulo

    def getDescricao(self):
        return self.__descricao

    def setDescricao(self, nova_descricao):
        self.__descricao = nova_descricao

    def getCategoria(self):
        return self.__categoria

    def setCategoria(self, nova_categoria):
        self.__categoria = nova_categoria

    def getLocal(self):
        return self.__local

    def setLocal(self, novo_local):
        self.__local = novo_local

    def getData(self):
        return self.__data

    def setData(self, nova_data):
        self.__data = nova_data

    def getFoto(self):
        return self.__foto

    def setFoto(self, nova_foto):
        self.__foto = nova_foto
