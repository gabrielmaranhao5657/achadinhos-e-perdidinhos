from contextlib import nullcontext

from app.models import Item, Publicacao
from app.dao.pessoa_dao import PessoaDAO
from database.conexao import obter_conexao


# Consulta e altera anúncios junto com os dados relacionados de item e pessoa.
class PublicacaoDAO:
    def __init__(self, caminho_banco=None):
        self.caminho_banco = caminho_banco

    @staticmethod
    def _criar_publicacao(registro):
        item = Item(
            registro["descricao"],
            registro["local"],
            registro["data"],
            registro["foto"],
            titulo=registro["titulo"],
            categoria=registro["categoria"],
        )
        dados_pessoa = dict(registro)
        dados_pessoa["tipo"] = registro["tipo_pessoa"]
        pessoa = PessoaDAO._criar_pessoa(dados_pessoa)
        publicacao = Publicacao(
            item,
            pessoa,
            registro["tipo"],
            registro["whatsapp"],
            registro["id"],
            registro["usuario_id"],
        )
        publicacao.setSituacao(registro["situacao"])
        return publicacao

    def _consultar(self, sql, parametros=()):
        with obter_conexao(self.caminho_banco) as conexao:
            registros = conexao.execute(sql, parametros).fetchall()
        return [self._criar_publicacao(registro) for registro in registros]

    def cadastrar(self, publicacao, pessoa_id, item_id=None, conexao=None, usuario_id=None):
        contexto = (
            nullcontext(conexao)
            if conexao is not None
            else obter_conexao(self.caminho_banco)
        )
        with contexto as conexao:
            if item_id is None:
                item = publicacao.getItem()
                cursor_item = conexao.execute(
                    """INSERT INTO itens
                       (titulo, descricao, categoria, local, data, foto)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        item.getTitulo(),
                        item.getDescricao(),
                        item.getCategoria(),
                        item.getLocal(),
                        item.getData(),
                        item.getFoto(),
                    ),
                )
                item_id = cursor_item.lastrowid
            cursor = conexao.execute(
                """INSERT INTO publicacoes
                   (item_id, pessoa_id, tipo, whatsapp, situacao, usuario_id)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    item_id,
                    pessoa_id,
                    publicacao.getTipo(),
                    publicacao.getWhatsapp(),
                    publicacao.getSituacao(),
                    usuario_id,
                ),
            )
            return cursor.lastrowid

    def listar(self):
        return self._consultar(
            """SELECT publicacoes.*, itens.titulo, itens.descricao, itens.categoria,
                      itens.local, itens.data, itens.foto,
                      pessoas.nome, pessoas.idade, pessoas.altura, pessoas.tipo AS tipo_pessoa,
                      pessoas.matricula, pessoas.disciplina, pessoas.setor
               FROM publicacoes
               JOIN itens ON itens.id = publicacoes.item_id
               JOIN pessoas ON pessoas.id = publicacoes.pessoa_id
               ORDER BY publicacoes.id"""
        )

    def listar_por_usuario(self, usuario_id):
        return self._consultar(
            """SELECT publicacoes.*, itens.titulo, itens.descricao, itens.categoria,
                      itens.local, itens.data, itens.foto,
                      pessoas.nome, pessoas.idade, pessoas.altura, pessoas.tipo AS tipo_pessoa,
                      pessoas.matricula, pessoas.disciplina, pessoas.setor
               FROM publicacoes
               JOIN itens ON itens.id = publicacoes.item_id
               JOIN pessoas ON pessoas.id = publicacoes.pessoa_id
               WHERE publicacoes.usuario_id = ? ORDER BY publicacoes.id""",
            (usuario_id,),
        )

    def listar_ativas(self, busca="", tipo="", categoria=""):
        consulta = """SELECT publicacoes.*, itens.titulo, itens.descricao,
                             itens.categoria, itens.local, itens.data, itens.foto,
                             pessoas.nome, pessoas.idade, pessoas.altura,
                             pessoas.tipo AS tipo_pessoa,
                             pessoas.matricula, pessoas.disciplina, pessoas.setor
                      FROM publicacoes
                      JOIN itens ON itens.id = publicacoes.item_id
                      JOIN pessoas ON pessoas.id = publicacoes.pessoa_id
                      WHERE publicacoes.situacao = 'ativa'"""
        parametros = []
        if busca:
            consulta += " AND (itens.titulo LIKE ? OR itens.descricao LIKE ?)"
            parametros.extend((f"%{busca}%", f"%{busca}%"))
        if tipo in ("perdido", "encontrado"):
            consulta += " AND publicacoes.tipo = ?"
            parametros.append(tipo)
        if categoria:
            consulta += " AND itens.categoria LIKE ?"
            parametros.append(f"%{categoria}%")
        consulta += " ORDER BY publicacoes.id"
        return self._consultar(consulta, tuple(parametros))

    def buscar(self, publicacao_id):
        consulta = """SELECT publicacoes.*, itens.titulo, itens.descricao,
                             itens.categoria, itens.local, itens.data, itens.foto,
                             pessoas.nome, pessoas.idade, pessoas.altura,
                             pessoas.tipo AS tipo_pessoa,
                             pessoas.matricula, pessoas.disciplina, pessoas.setor
                      FROM publicacoes
                      JOIN itens ON itens.id = publicacoes.item_id
                      JOIN pessoas ON pessoas.id = publicacoes.pessoa_id
                      WHERE publicacoes.id = ?"""
        resultados = self._consultar(consulta, (publicacao_id,))
        return resultados[0] if resultados else None

    def atualizar(self, publicacao_id, publicacao, pessoa_id=None, item_id=None):
        with obter_conexao(self.caminho_banco) as conexao:
            if pessoa_id is None or item_id is None:
                registro = conexao.execute(
                    "SELECT item_id, pessoa_id FROM publicacoes WHERE id = ?",
                    (publicacao_id,),
                ).fetchone()
                if registro is None:
                    return False
                item_id = registro["item_id"]
                pessoa_id = registro["pessoa_id"]
                item = publicacao.getItem()
                pessoa = publicacao.getPessoa()
                conexao.execute(
                    """UPDATE itens SET titulo = ?, descricao = ?, categoria = ?,
                       local = ?, data = ?, foto = ?
                       WHERE id = ?""",
                    (
                        item.getTitulo(),
                        item.getDescricao(),
                        item.getCategoria(),
                        item.getLocal(),
                        item.getData(),
                        item.getFoto(),
                        item_id,
                    ),
                )
                conexao.execute(
                    "UPDATE pessoas SET nome = ? WHERE id = ?",
                    (pessoa.getNome(), pessoa_id),
                )
            cursor = conexao.execute(
                """UPDATE publicacoes SET item_id = ?, pessoa_id = ?, tipo = ?,
                   whatsapp = ?, situacao = ? WHERE id = ?""",
                (
                    item_id,
                    pessoa_id,
                    publicacao.getTipo(),
                    publicacao.getWhatsapp(),
                    publicacao.getSituacao(),
                    publicacao_id,
                ),
            )
            return cursor.rowcount > 0

    def resolver(self, publicacao_id):
        with obter_conexao(self.caminho_banco) as conexao:
            cursor = conexao.execute(
                "UPDATE publicacoes SET situacao = 'resolvida' WHERE id = ?",
                (publicacao_id,),
            )
            return cursor.rowcount > 0

    def excluir(self, publicacao_id):
        with obter_conexao(self.caminho_banco) as conexao:
            registro = conexao.execute(
                "SELECT item_id FROM publicacoes WHERE id = ?", (publicacao_id,)
            ).fetchone()
            if registro is None:
                return False
            cursor = conexao.execute(
                "DELETE FROM publicacoes WHERE id = ?", (publicacao_id,)
            )
            if cursor.rowcount > 0:
                conexao.execute(
                    """DELETE FROM itens
                       WHERE id = ?
                         AND NOT EXISTS (
                             SELECT 1 FROM publicacoes WHERE item_id = ?
                         )""",
                    (registro["item_id"], registro["item_id"]),
                )
            return cursor.rowcount > 0
