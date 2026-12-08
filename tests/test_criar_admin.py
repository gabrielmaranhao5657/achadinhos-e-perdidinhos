from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

from werkzeug.security import check_password_hash

from criar_admin import main
from app.models import Pessoa


class TestCriacaoDoAdministrador(unittest.TestCase):
    @patch("criar_admin.inicializar_banco")
    @patch("criar_admin.UsuarioDAO")
    def test_nao_cria_outro_admin_se_ja_existir(self, usuario_dao, inicializar):
        usuario_dao.return_value.tem_administrador.return_value = True
        saida = StringIO()
        with redirect_stdout(saida):
            main()

        inicializar.assert_called_once_with()
        usuario_dao.return_value.cadastrar.assert_not_called()
        self.assertIn("Já existe um administrador", saida.getvalue())

    @patch("criar_admin.inicializar_banco")
    @patch("criar_admin.UsuarioDAO")
    @patch("getpass.getpass", side_effect=["senha-admin-123", "senha-admin-123"])
    @patch("builtins.input", side_effect=["Admin IFMA", "admin@ifma.edu.br"])
    def test_cria_admin_com_hash_e_sem_senha_fixa(self, entrada, senha, usuario_dao, inicializar):
        usuario_dao.return_value.tem_administrador.return_value = False
        usuario_dao.return_value.buscar_por_email.return_value = None
        saida = StringIO()
        with redirect_stdout(saida):
            main()

        args = usuario_dao.return_value.cadastrar.call_args.args
        self.assertIsInstance(args[0], Pessoa)
        self.assertEqual(args[1], "admin@ifma.edu.br")
        self.assertTrue(check_password_hash(args[2], "senha-admin-123"))
        self.assertEqual(args[3], "Administrador")
        self.assertIn("A senha não será exibida enquanto você digita", saida.getvalue())


if __name__ == "__main__":
    unittest.main()
