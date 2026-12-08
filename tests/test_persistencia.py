import tempfile
import sqlite3
import unittest
from pathlib import Path

from app.dao import ItemDAO, PessoaDAO, PublicacaoDAO
from app.models import Aluno, Item, Professor, Publicacao, TecnicoAdministrativo
from database.conexao import inicializar_banco


class TestPersistencia(unittest.TestCase):
    def setUp(self):
        self.pasta_temporaria = tempfile.TemporaryDirectory()
        self.caminho_banco = Path(self.pasta_temporaria.name) / "teste.db"
        inicializar_banco(self.caminho_banco)
        self.pessoas = PessoaDAO(self.caminho_banco)
        self.itens = ItemDAO(self.caminho_banco)
        self.publicacoes = PublicacaoDAO(self.caminho_banco)

    def tearDown(self):
        self.pasta_temporaria.cleanup()

    def test_crud_de_pessoa(self):
        pessoa_id = self.pessoas.cadastrar(Aluno("Ana", 16, 1.6, "2026001"))
        pessoa = self.pessoas.buscar(pessoa_id)
        self.assertIsInstance(pessoa, Aluno)
        self.assertEqual(pessoa.getMatricula(), "2026001")
        self.assertEqual(len(self.pessoas.listar()), 1)

        atualizada = Aluno("Ana Maria", 17, 1.61, "2026001")
        self.assertTrue(self.pessoas.atualizar(pessoa_id, atualizada))
        self.assertEqual(self.pessoas.buscar(pessoa_id).getNome(), "Ana Maria")
        self.assertTrue(self.pessoas.excluir(pessoa_id))
        self.assertIsNone(self.pessoas.buscar(pessoa_id))

    def test_dao_preserva_as_subclasses_de_pessoa(self):
        professor_id = self.pessoas.cadastrar(
            Professor("Bruno", 38, 1.75, "História")
        )
        tecnico_id = self.pessoas.cadastrar(
            TecnicoAdministrativo("Carla", 29, 1.68, "Biblioteca")
        )
        self.assertIsInstance(self.pessoas.buscar(professor_id), Professor)
        self.assertEqual(self.pessoas.buscar(professor_id).getDisciplina(), "História")
        self.assertIsInstance(
            self.pessoas.buscar(tecnico_id), TecnicoAdministrativo
        )
        self.assertEqual(self.pessoas.buscar(tecnico_id).getSetor(), "Biblioteca")

    def test_crud_de_item(self):
        item_id = self.itens.cadastrar(
            Item("Caderno azul", "Biblioteca", "2026-11-29",
                 titulo="Caderno", categoria="Material escolar")
        )
        item_salvo = self.itens.buscar(item_id)
        self.assertEqual(item_salvo.getDescricao(), "Caderno azul")
        self.assertEqual(item_salvo.getTitulo(), "Caderno")
        self.assertEqual(item_salvo.getCategoria(), "Material escolar")
        self.assertEqual(len(self.itens.listar()), 1)

        self.assertTrue(
            self.itens.atualizar(
                item_id, Item("Caderno azul grande", "Sala 2", "2026-11-30",
                              titulo="Caderno grande", categoria="Material escolar")
            )
        )
        self.assertEqual(self.itens.buscar(item_id).getLocal(), "Sala 2")
        self.assertTrue(self.itens.excluir(item_id))
        self.assertIsNone(self.itens.buscar(item_id))

    def test_crud_e_situacao_da_publicacao(self):
        pessoa_id = self.pessoas.cadastrar(Aluno("Ana", 16, 1.6, "2026001"))
        publicacao = Publicacao(
            Item("Chave", "Pátio", "2026-11-29", "chave.jpg"),
            Aluno("Ana", 16, 1.6, "2026001"),
            "perdido",
            "5599999999999",
        )
        publicacao_id = self.publicacoes.cadastrar(publicacao, pessoa_id)

        encontrada = self.publicacoes.buscar(publicacao_id)
        self.assertIsNotNone(encontrada)
        self.assertEqual(encontrada.getItem().getDescricao(), "Chave")
        self.assertEqual(len(self.publicacoes.listar()), 1)
        self.assertEqual(len(self.publicacoes.listar_ativas()), 1)

        item_id = self.itens.cadastrar(Item("Carteira", "Cantina", "2026-11-28"))
        alterada = Publicacao(
            Item("Carteira", "Cantina", "2026-11-28"),
            Aluno("Ana", 16, 1.6, "2026001"),
            "encontrado",
            "5511888888888",
        )
        self.assertTrue(
            self.publicacoes.atualizar(publicacao_id, alterada, pessoa_id, item_id)
        )
        self.assertEqual(self.publicacoes.buscar(publicacao_id).getTipo(), "encontrado")
        self.assertEqual(self.publicacoes.buscar(publicacao_id).getItem().getTitulo(), "Carteira")

        self.assertTrue(self.publicacoes.resolver(publicacao_id))
        self.assertEqual(self.publicacoes.buscar(publicacao_id).getSituacao(), "resolvida")
        self.assertEqual(self.publicacoes.listar_ativas(), [])
        self.assertTrue(self.publicacoes.excluir(publicacao_id))
        self.assertIsNone(self.publicacoes.buscar(publicacao_id))

    def test_chave_estrangeira_impede_publicacao_sem_pessoa(self):
        item_id = self.itens.cadastrar(Item("Óculos", "Pátio", "2026-11-29"))
        publicacao = Publicacao(
            Item("Óculos", "Pátio", "2026-11-29"),
            Aluno("Ana", 16, 1.6, "2026001"),
            "perdido",
            "5599999999999",
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.publicacoes.cadastrar(publicacao, 999, item_id)

    def test_excluir_preserva_item_compartilhado_e_remove_item_orfao(self):
        pessoa_id = self.pessoas.cadastrar(Aluno("Ana", 16, 1.6, "2026001"))
        segunda_pessoa_id = self.pessoas.cadastrar(
            Professor("Bruno", 38, 1.75, "História")
        )
        item_id = self.itens.cadastrar(Item("Chave", "Pátio", "2026-11-29"))
        primeira_publicacao = Publicacao(
            Item("Chave", "Pátio", "2026-11-29"),
            Aluno("Ana", 16, 1.6, "2026001"),
            "perdido",
            "5599999999999",
        )
        segunda_publicacao = Publicacao(
            Item("Chave", "Pátio", "2026-11-29"),
            Professor("Bruno", 38, 1.75, "História"),
            "encontrado",
            "5598888888888",
        )
        primeira_id = self.publicacoes.cadastrar(
            primeira_publicacao, pessoa_id, item_id
        )
        segunda_id = self.publicacoes.cadastrar(
            segunda_publicacao, segunda_pessoa_id, item_id
        )

        self.assertTrue(self.publicacoes.excluir(primeira_id))
        self.assertIsNotNone(self.itens.buscar(item_id))
        self.assertTrue(self.publicacoes.excluir(segunda_id))
        self.assertIsNone(self.itens.buscar(item_id))
        self.assertIsNotNone(self.pessoas.buscar(pessoa_id))
        self.assertIsNotNone(self.pessoas.buscar(segunda_pessoa_id))

    def test_migracao_adiciona_titulo_e_categoria_sem_apagar_dados(self):
        caminho_antigo = Path(self.pasta_temporaria.name) / "banco_antigo.db"
        conexao = sqlite3.connect(caminho_antigo)
        conexao.executescript(
            """CREATE TABLE itens (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   descricao TEXT NOT NULL,
                   local TEXT NOT NULL,
                   data TEXT NOT NULL,
                   foto TEXT
               );
               INSERT INTO itens (descricao, local, data, foto)
               VALUES ('Mochila azul', 'Biblioteca', '2026-11-30', NULL);"""
        )
        conexao.commit()
        conexao.close()

        inicializar_banco(caminho_antigo)

        conexao = sqlite3.connect(caminho_antigo)
        try:
            registro = conexao.execute(
                "SELECT titulo, descricao, categoria, local FROM itens WHERE id = 1"
            ).fetchone()
            self.assertEqual(registro, ("Mochila azul", "Mochila azul", "Outros", "Biblioteca"))
            self.assertEqual(conexao.execute("SELECT COUNT(*) FROM itens").fetchone()[0], 1)
        finally:
            conexao.close()

    def test_migracao_adiciona_contas_sem_apagar_publicacoes_antigas(self):
        caminho_antigo = Path(self.pasta_temporaria.name) / "banco_publicacao_antiga.db"
        conexao = sqlite3.connect(caminho_antigo)
        conexao.executescript(
            """PRAGMA foreign_keys = ON;
               CREATE TABLE pessoas (
                   id INTEGER PRIMARY KEY, nome TEXT NOT NULL, idade INTEGER,
                   altura REAL, tipo TEXT NOT NULL, matricula TEXT,
                   disciplina TEXT, setor TEXT
               );
               CREATE TABLE itens (
                   id INTEGER PRIMARY KEY, titulo TEXT NOT NULL,
                   descricao TEXT NOT NULL, categoria TEXT NOT NULL,
                   local TEXT NOT NULL, data TEXT NOT NULL, foto TEXT
               );
               CREATE TABLE publicacoes (
                   id INTEGER PRIMARY KEY, item_id INTEGER NOT NULL,
                   pessoa_id INTEGER NOT NULL, tipo TEXT NOT NULL,
                   whatsapp TEXT NOT NULL, situacao TEXT NOT NULL DEFAULT 'ativa',
                   FOREIGN KEY(item_id) REFERENCES itens(id) ON DELETE CASCADE,
                   FOREIGN KEY(pessoa_id) REFERENCES pessoas(id) ON DELETE CASCADE
               );
               INSERT INTO pessoas (id, nome, tipo) VALUES (1, 'Autora antiga', 'Pessoa');
               INSERT INTO itens (id, titulo, descricao, categoria, local, data)
                   VALUES (1, 'Chave antiga', 'Chave encontrada', 'Outros', 'Pátio', '2026-11-20');
               INSERT INTO publicacoes (id, item_id, pessoa_id, tipo, whatsapp)
                   VALUES (1, 1, 1, 'encontrado', '5598999991234');"""
        )
        conexao.commit()
        conexao.close()

        inicializar_banco(caminho_antigo)

        conexao = sqlite3.connect(caminho_antigo)
        try:
            self.assertEqual(conexao.execute("SELECT COUNT(*) FROM publicacoes").fetchone()[0], 1)
            self.assertEqual(conexao.execute("SELECT titulo FROM itens WHERE id = 1").fetchone()[0], "Chave antiga")
            colunas = {row[1] for row in conexao.execute("PRAGMA table_info(publicacoes)")}
            self.assertIn("usuario_id", colunas)
            self.assertIsNone(conexao.execute("SELECT usuario_id FROM publicacoes WHERE id = 1").fetchone()[0])
            self.assertEqual(conexao.execute("PRAGMA foreign_key_check").fetchall(), [])
        finally:
            conexao.close()


if __name__ == "__main__":
    unittest.main()
