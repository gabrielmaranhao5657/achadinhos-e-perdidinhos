from app.models import Item
from database.conexao import obter_conexao


# Implementa o CRUD de itens, mantendo SQL fora dos modelos e das rotas.
class ItemDAO:
    def __init__(self, caminho_banco=None):
        self.caminho_banco = caminho_banco

    @staticmethod
    def _criar_item(registro):
        return Item(
            registro["descricao"],
            registro["local"],
            registro["data"],
            registro["foto"],
            titulo=registro["titulo"],
            categoria=registro["categoria"],
        )

    def cadastrar(self, item):
        with obter_conexao(self.caminho_banco) as conexao:
            cursor = conexao.execute(
                """INSERT INTO itens (titulo, descricao, categoria, local, data, foto)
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
            return cursor.lastrowid

    def listar(self):
        with obter_conexao(self.caminho_banco) as conexao:
            registros = conexao.execute("SELECT * FROM itens ORDER BY id").fetchall()
        return [self._criar_item(registro) for registro in registros]

    def buscar(self, item_id):
        with obter_conexao(self.caminho_banco) as conexao:
            registro = conexao.execute(
                "SELECT * FROM itens WHERE id = ?", (item_id,)
            ).fetchone()
        return self._criar_item(registro) if registro else None

    def atualizar(self, item_id, item):
        with obter_conexao(self.caminho_banco) as conexao:
            cursor = conexao.execute(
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
            return cursor.rowcount > 0

    def excluir(self, item_id):
        with obter_conexao(self.caminho_banco) as conexao:
            cursor = conexao.execute("DELETE FROM itens WHERE id = ?", (item_id,))
            return cursor.rowcount > 0
