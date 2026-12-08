import tempfile
import unittest
from pathlib import Path

from app.dao import PessoaDAO
from app.models import Aluno, Professor, TecnicoAdministrativo
from app.services import SistemaDeCadastro
from database.conexao import inicializar_banco


class TestSistemaDeCadastro(unittest.TestCase):
    def setUp(self):
        self.pasta_temporaria = tempfile.TemporaryDirectory()
        caminho_banco = Path(self.pasta_temporaria.name) / "cadastro_teste.db"
        inicializar_banco(caminho_banco)
        self.sistema = SistemaDeCadastro(PessoaDAO(caminho_banco))

    def tearDown(self):
        self.pasta_temporaria.cleanup()

    def test_cadastra_e_lista_pessoas(self):
        pessoa_id = self.sistema.cadastrarPessoa(
            Aluno("Ana Silva", 16, 1.60, "2026001")
        )

        pessoas = self.sistema.listarPessoas()
        self.assertEqual(pessoa_id, 1)
        self.assertEqual(len(pessoas), 1)
        self.assertIsInstance(pessoas[0], Aluno)
        self.assertEqual(pessoas[0].getNome(), "Ana Silva")

    def test_busca_pessoa_por_nome(self):
        self.sistema.cadastrarPessoa(
            Professor("Bruno Costa", 38, 1.75, "História")
        )

        pessoa = self.sistema.buscarPessoa("  bruno costa  ")
        self.assertIsInstance(pessoa, Professor)
        self.assertEqual(pessoa.getDisciplina(), "História")

    def test_busca_aluno_por_matricula(self):
        self.sistema.cadastrarPessoa(
            Aluno("Ana Silva", 16, 1.60, "2026001")
        )

        pessoa = self.sistema.buscarPorMatricula("2026001")
        self.assertIsInstance(pessoa, Aluno)
        self.assertEqual(pessoa.getNome(), "Ana Silva")

    def test_trabalha_com_todas_as_subclasses(self):
        pessoas = [
            Aluno("Ana", 16, 1.60, "2026001"),
            Professor("Bruno", 38, 1.75, "História"),
            TecnicoAdministrativo("Carla", 29, 1.68, "Biblioteca"),
        ]
        for pessoa in pessoas:
            self.sistema.cadastrarPessoa(pessoa)

        cadastradas = self.sistema.listarPessoas()
        self.assertEqual(
            [type(pessoa) for pessoa in cadastradas],
            [Aluno, Professor, TecnicoAdministrativo],
        )
        self.assertIsInstance(self.sistema.buscarPessoa("Carla"), TecnicoAdministrativo)

    def test_buscas_sem_resultado_retornam_none(self):
        self.assertIsNone(self.sistema.buscarPessoa("Pessoa inexistente"))
        self.assertIsNone(self.sistema.buscarPorMatricula("0000000"))


if __name__ == "__main__":
    unittest.main()
