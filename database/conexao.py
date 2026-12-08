from contextlib import contextmanager
from pathlib import Path
import sqlite3


PASTA_DATABASE = Path(__file__).resolve().parent
CAMINHO_BANCO = PASTA_DATABASE / "achadinhos.db"
CAMINHO_SCHEMA = PASTA_DATABASE / "schema.sql"


def conectar(caminho_banco=None):
    caminho = caminho_banco or CAMINHO_BANCO
    try:
        conexao = sqlite3.connect(caminho)
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")
        return conexao
    except sqlite3.Error as erro:
        raise type(erro)(f"Não foi possível conectar ao banco: {erro}") from erro


@contextmanager
def obter_conexao(caminho_banco=None):
    # Confirma a operação ao sair normalmente e desfaz se ocorrer uma exceção.
    conexao = conectar(caminho_banco)
    try:
        yield conexao
        conexao.commit()
    except Exception as erro:
        conexao.rollback()
        if isinstance(erro, sqlite3.Error):
            raise type(erro)(f"Erro ao acessar o banco de dados: {erro}") from erro
        raise
    finally:
        conexao.close()


def inicializar_banco(caminho_banco=None):
    # Aplica o schema e adiciona campos ausentes sem recriar o banco.
    try:
        with CAMINHO_SCHEMA.open("r", encoding="utf-8") as arquivo:
            schema = arquivo.read()
        with obter_conexao(caminho_banco) as conexao:
            conexao.executescript(schema)
            colunas = {
                registro["name"]
                for registro in conexao.execute("PRAGMA table_info(itens)").fetchall()
            }
            if "titulo" not in colunas:
                conexao.execute(
                    "ALTER TABLE itens ADD COLUMN titulo TEXT NOT NULL DEFAULT ''"
                )
                conexao.execute("UPDATE itens SET titulo = descricao")
            if "categoria" not in colunas:
                conexao.execute(
                    "ALTER TABLE itens ADD COLUMN categoria TEXT NOT NULL DEFAULT 'Outros'"
                )
            colunas_publicacoes = {
                registro["name"]
                for registro in conexao.execute(
                    "PRAGMA table_info(publicacoes)"
                ).fetchall()
            }
            if "usuario_id" not in colunas_publicacoes:
                conexao.execute(
                    "ALTER TABLE publicacoes ADD COLUMN usuario_id INTEGER "
                    "REFERENCES usuarios(id) ON DELETE SET NULL"
                )
            conexao.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_pessoas_matricula_unica "
                "ON pessoas(matricula) WHERE matricula IS NOT NULL AND matricula <> ''"
            )
            conexao.execute(
                "CREATE INDEX IF NOT EXISTS idx_publicacoes_usuario "
                "ON publicacoes(usuario_id)"
            )
    except (OSError, sqlite3.Error) as erro:
        raise RuntimeError(f"Não foi possível inicializar o banco: {erro}") from erro
