from contextlib import nullcontext

from app.dao.pessoa_dao import PessoaDAO
from database.conexao import obter_conexao


# Acessa contas e grava Pessoa e usuário juntos ao criar uma conta.
class UsuarioDAO:
    def __init__(self, caminho_banco=None):
        self.caminho_banco = caminho_banco
        self.pessoa_dao = PessoaDAO(caminho_banco)

    @staticmethod
    def _criar_usuario(registro):
        dados = dict(registro)
        dados_pessoa = dict(dados)
        dados_pessoa["tipo"] = dados_pessoa["tipo_pessoa"]
        dados["pessoa"] = PessoaDAO._criar_pessoa(dados_pessoa)
        return dados

    def _consultar_um(self, sql, parametros):
        with obter_conexao(self.caminho_banco) as conexao:
            registro = conexao.execute(sql, parametros).fetchone()
        return self._criar_usuario(registro) if registro else None

    @staticmethod
    def _consulta_base():
        return """SELECT usuarios.*, pessoas.nome, pessoas.idade, pessoas.altura,
                         pessoas.tipo AS tipo_pessoa, pessoas.matricula,
                         pessoas.disciplina, pessoas.setor
                  FROM usuarios JOIN pessoas ON pessoas.id = usuarios.pessoa_id"""

    def buscar(self, usuario_id):
        return self._consultar_um(
            self._consulta_base() + " WHERE usuarios.id = ?", (usuario_id,)
        )

    def buscar_por_email(self, email):
        return self._consultar_um(
            self._consulta_base() + " WHERE usuarios.email = ? COLLATE NOCASE",
            (email.strip().lower(),),
        )

    def cadastrar(self, pessoa, email, senha_hash, tipo, whatsapp="", conexao=None):
        # A mesma conexão mantém as duas inserções na mesma transação.
        contexto = nullcontext(conexao) if conexao is not None else obter_conexao(self.caminho_banco)
        with contexto as conexao:
            pessoa_id = self.pessoa_dao.cadastrar(pessoa, conexao=conexao)
            cursor = conexao.execute(
                """INSERT INTO usuarios
                   (pessoa_id, email, senha_hash, tipo, whatsapp)
                   VALUES (?, ?, ?, ?, ?)""",
                (pessoa_id, email.strip().lower(), senha_hash, tipo, whatsapp),
            )
            return cursor.lastrowid

    def listar(self):
        with obter_conexao(self.caminho_banco) as conexao:
            registros = conexao.execute(
                """SELECT usuarios.id, usuarios.pessoa_id, usuarios.email,
                          usuarios.tipo, usuarios.whatsapp, usuarios.ativo,
                          pessoas.nome, pessoas.idade, pessoas.altura,
                          pessoas.tipo AS tipo_pessoa, pessoas.matricula,
                          pessoas.disciplina, pessoas.setor
                   FROM usuarios JOIN pessoas ON pessoas.id = usuarios.pessoa_id
                   ORDER BY usuarios.id"""
            ).fetchall()
        return [self._criar_usuario(registro) for registro in registros]

    def contar(self):
        with obter_conexao(self.caminho_banco) as conexao:
            return conexao.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]

    def contar_administradores_ativos(self):
        with obter_conexao(self.caminho_banco) as conexao:
            return conexao.execute(
                "SELECT COUNT(*) FROM usuarios WHERE tipo = 'Administrador' AND ativo = 1"
            ).fetchone()[0]

    def tem_administrador(self):
        with obter_conexao(self.caminho_banco) as conexao:
            resultado = conexao.execute(
                "SELECT 1 FROM usuarios WHERE tipo = 'Administrador' LIMIT 1"
            ).fetchone()
        return resultado is not None

    def atualizar_perfil(self, usuario_id, nome, whatsapp):
        # Atualiza a pessoa, a conta e o contato das publicações do usuário.
        with obter_conexao(self.caminho_banco) as conexao:
            registro = conexao.execute(
                "SELECT pessoa_id FROM usuarios WHERE id = ?", (usuario_id,)
            ).fetchone()
            if registro is None:
                return False
            conexao.execute(
                "UPDATE pessoas SET nome = ? WHERE id = ?",
                (nome, registro["pessoa_id"]),
            )
            conexao.execute(
                "UPDATE usuarios SET whatsapp = ? WHERE id = ?",
                (whatsapp, usuario_id),
            )
            conexao.execute(
                "UPDATE publicacoes SET whatsapp = ? WHERE usuario_id = ?",
                (whatsapp, usuario_id),
            )
            return True

    def definir_ativo(self, usuario_id, ativo):
        # A condição SQL impede desativar o último administrador ativo.
        with obter_conexao(self.caminho_banco) as conexao:
            cursor = conexao.execute(
                """UPDATE usuarios SET ativo = ?
                   WHERE id = ? AND (
                       ? = 1 OR tipo <> 'Administrador' OR
                       (SELECT COUNT(*) FROM usuarios
                        WHERE tipo = 'Administrador' AND ativo = 1) > 1
                   )""",
                (int(ativo), usuario_id, int(ativo)),
            )
            return cursor.rowcount > 0
