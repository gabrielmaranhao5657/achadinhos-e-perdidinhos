# Liga o item, a pessoa responsável e o tipo/situação do anúncio.
class Publicacao:
    def __init__(self, item, pessoa, tipo, whatsapp, publicacao_id=None, usuario_id=None):
        self.__id = publicacao_id
        self.__usuario_id = usuario_id
        self.__item = item
        self.__pessoa = pessoa
        self.__tipo = tipo
        self.__whatsapp = whatsapp
        self.__situacao = "ativa"

    def resolver(self):
        # A situação muda quando o responsável conclui o anúncio.
        self.setSituacao("resolvida")

    def estaAtiva(self):
        return self.__situacao == "ativa"

    def getItem(self):
        return self.__item

    def getPessoa(self):
        return self.__pessoa

    def getTipo(self):
        return self.__tipo

    def setTipo(self, novo_tipo):
        self.__tipo = novo_tipo

    def getWhatsapp(self):
        return self.__whatsapp

    def setWhatsapp(self, novo_whatsapp):
        self.__whatsapp = novo_whatsapp

    def getSituacao(self):
        return self.__situacao

    def setSituacao(self, nova_situacao):
        self.__situacao = nova_situacao

    def getId(self):
        return self.__id

    def setId(self, publicacao_id):
        self.__id = publicacao_id

    def getUsuarioId(self):
        return self.__usuario_id

    def setUsuarioId(self, usuario_id):
        self.__usuario_id = usuario_id
