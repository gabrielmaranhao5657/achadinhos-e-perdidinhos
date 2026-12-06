from contextlib import nullcontext

from app.models import Aluno, Pessoa, Professor, TecnicoAdministrativo
from database.conexao import obter_conexao


# Converte Pessoa para registros e implementa seu CRUD no SQLite.
class PessoaDAO:
    def __init__(self, caminho_banco=None):
        self.caminho_banco = caminho_banco

    @staticmethod
    def _dados_da_pessoa(pessoa):
        if isinstance(pessoa, Aluno):
            tipo = "Aluno"
            matricula = pessoa.getMatricula()
            disciplina = setor = None
        elif isinstance(pessoa, Professor):
            tipo = "Professor"
            disciplina = pessoa.getDisciplina()
            matricula = setor = None
        elif isinstance(pessoa, TecnicoAdministrativo):
            tipo = "TecnicoAdministrativo"
            setor = pessoa.getSetor()
            matricula = disciplina = None
        elif isinstance(pessoa, Pessoa):
            tipo = "Pessoa"
            matricula = disciplina = setor = None
        else:
            raise TypeError("O valor deve ser uma Pessoa ou uma de suas subclasses.")

        return (
            pessoa.getNome(),
            pessoa.getIdade(),
            pessoa.getAltura(),
            tipo,
            matricula,
            disciplina,
            setor,
        )

    @staticmethod
    def _criar_pessoa(registro):
        # Restaura a subclasse correta usando o tipo salvo na tabela.
        tipo = registro["tipo"]
        argumentos = (registro["nome"], registro["idade"], registro["altura"])
        if tipo == "Aluno":
            return Aluno(*argumentos, registro["matricula"])
        if tipo == "Professor":
            return Professor(*argumentos, registro["disciplina"])
        if tipo == "TecnicoAdministrativo":
            return TecnicoAdministrativo(*argumentos, registro["setor"])
        return Pessoa(*argumentos)

    def cadastrar(self, pessoa, conexao=None):
        dados = self._dados_da_pessoa(pessoa)
        contexto = (
            nullcontext(conexao)
            if conexao is not None
            else obter_conexao(self.caminho_banco)
        )
        with contexto as conexao:
            cursor = conexao.execute(
                """INSERT INTO pessoas
                   (nome, idade, altura, tipo, matricula, disciplina, setor)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                dados,
            )
            return cursor.lastrowid

    def listar(self):
        with obter_conexao(self.caminho_banco) as conexao:
            registros = conexao.execute("SELECT * FROM pessoas ORDER BY id").fetchall()
        return [self._criar_pessoa(registro) for registro in registros]

    def buscar(self, pessoa_id):
        with obter_conexao(self.caminho_banco) as conexao:
            registro = conexao.execute(
                "SELECT * FROM pessoas WHERE id = ?", (pessoa_id,)
            ).fetchone()
        return self._criar_pessoa(registro) if registro else None

    def buscar_por_nome(self, nome):
        with obter_conexao(self.caminho_banco) as conexao:
            registro = conexao.execute(
                "SELECT * FROM pessoas WHERE nome = ? COLLATE NOCASE ORDER BY id LIMIT 1",
                (nome,),
            ).fetchone()
        return self._criar_pessoa(registro) if registro else None

    def buscar_por_matricula(self, matricula):
        with obter_conexao(self.caminho_banco) as conexao:
            registro = conexao.execute(
                "SELECT * FROM pessoas WHERE matricula = ? ORDER BY id LIMIT 1",
                (matricula,),
            ).fetchone()
        return self._criar_pessoa(registro) if registro else None

    def atualizar(self, pessoa_id, pessoa):
        dados = self._dados_da_pessoa(pessoa)
        with obter_conexao(self.caminho_banco) as conexao:
            cursor = conexao.execute(
                """UPDATE pessoas SET nome = ?, idade = ?, altura = ?, tipo = ?,
                   matricula = ?, disciplina = ?, setor = ? WHERE id = ?""",
                (*dados, pessoa_id),
            )
            return cursor.rowcount > 0

    def excluir(self, pessoa_id):
        with obter_conexao(self.caminho_banco) as conexao:
            cursor = conexao.execute("DELETE FROM pessoas WHERE id = ?", (pessoa_id,))
            return cursor.rowcount > 0
