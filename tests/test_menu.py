from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

from main import menu
from app.models import Aluno, Professor


class SistemaFalso:
    def __init__(self):
        self.pessoas = [
            Aluno("Ana", 16, 1.60, "2026001"),
            Professor("Bruno", 38, 1.75, "História"),
        ]
        self.pessoa_cadastrada = None
        self.nome_buscado = None
        self.matricula_buscada = None

    def cadastrarPessoa(self, pessoa):
        self.pessoa_cadastrada = pessoa
        return 1

    def listarPessoas(self):
        return self.pessoas

    def buscarPessoa(self, nome):
        self.nome_buscado = nome
        return self.pessoas[0]

    def buscarPorMatricula(self, matricula):
        self.matricula_buscada = matricula
        return self.pessoas[0]


class TestMenu(unittest.TestCase):
    def test_menu_cadastra_pessoa_e_permanece_em_loop(self):
        sistema = SistemaFalso()
        with patch("builtins.input", side_effect=["1", "1", "Ana", "16", "1,60", "2026001", "0"]):
            with redirect_stdout(StringIO()):
                menu(sistema)

        self.assertIsInstance(sistema.pessoa_cadastrada, Aluno)
        self.assertEqual(sistema.pessoa_cadastrada.getNome(), "Ana")
        self.assertEqual(sistema.pessoa_cadastrada.getAltura(), 1.60)

    def test_menu_lista_pessoas(self):
        saida = StringIO()
        with patch("builtins.input", side_effect=["2", "0"]):
            with redirect_stdout(saida):
                menu(SistemaFalso())

        self.assertIn("Olá, meu nome é Ana.", saida.getvalue())
        self.assertIn("professor(a) de História", saida.getvalue())

    def test_menu_busca_por_nome_e_matricula(self):
        sistema = SistemaFalso()
        with patch("builtins.input", side_effect=["3", "1", "Ana Silva", "3", "2", "2026001", "0"]):
            with redirect_stdout(StringIO()):
                menu(sistema)

        self.assertEqual(sistema.nome_buscado, "Ana Silva")
        self.assertEqual(sistema.matricula_buscada, "2026001")

    def test_opcao_de_polimorfismo_apresenta_as_tres_subclasses(self):
        saida = StringIO()
        with patch("builtins.input", side_effect=["4", "0"]):
            with redirect_stdout(saida):
                menu(sistema=object())

        self.assertIn("matrícula 2026001", saida.getvalue())
        self.assertIn("professor(a) de História", saida.getvalue())
        self.assertIn("setor Biblioteca", saida.getvalue())


if __name__ == "__main__":
    unittest.main()
