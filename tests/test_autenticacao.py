from datetime import date
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash

from app import create_app
from app.dao import PublicacaoDAO, UsuarioDAO
from app.models import Aluno, Pessoa, Professor, TecnicoAdministrativo


class TestAutenticacaoEPermissoes(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        root = Path(self.temporary.name)
        self.database = root / "auth.db"
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "segredo-teste",
            "DATABASE": str(self.database),
            "UPLOAD_FOLDER": str(root / "uploads"),
        })
        self.client = self.app.test_client()

    def tearDown(self):
        self.temporary.cleanup()

    def criar_conta(self, client, nome, email, tipo="Aluno", extra=None):
        dados = {
            "nome": nome,
            "email": email,
            "senha": "senha-teste-123",
            "confirmacao": "senha-teste-123",
            "tipo": tipo,
            "whatsapp": "98999991234",
        }
        dados.update(extra or {})
        resposta = client.post("/conta/criar", data=dados)
        return resposta

    def entrar(self, client, email, senha="senha-teste-123"):
        return client.post("/entrar", data={"email": email, "senha": senha})

    def criar_admin(self, email="admin@ifma.edu.br"):
        return UsuarioDAO(self.database).cadastrar(
            Pessoa("Admin IFMA"), email, generate_password_hash("admin-teste-123"),
            "Administrador",
        )

    def publicar(self, client, titulo="Mochila azul"):
        return client.post("/publicacao/nova", data={
            "titulo": titulo,
            "categoria": "Material escolar",
            "descricao": "Mochila encontrada no campus",
            "local": "Biblioteca",
            "data": date.today().isoformat(),
            "tipo": "encontrado",
        })

    def test_cadastro_das_tres_subclasses_poo(self):
        casos = [
            ("Aluno", {"matricula": "A100"}, Aluno),
            ("Professor", {"disciplina": "História"}, Professor),
            ("TecnicoAdministrativo", {"setor": "Biblioteca"}, TecnicoAdministrativo),
        ]
        dao = UsuarioDAO(self.database)
        for i, (tipo, extra, classe) in enumerate(casos):
            email = f"pessoa{i}@ifma.edu.br"
            self.assertEqual(self.criar_conta(self.client, f"Pessoa {i}", email, tipo, extra).status_code, 302)
            usuario = dao.buscar_por_email(email)
            self.assertIsInstance(usuario["pessoa"], classe)
            self.assertEqual(usuario["whatsapp"], "5598999991234")

    def test_cadastro_exige_whatsapp_valido(self):
        resposta = self.client.post("/conta/criar", data={
            "nome": "Pessoa Teste", "email": "semfone@ifma.edu.br",
            "senha": "senha-teste-123", "confirmacao": "senha-teste-123",
            "tipo": "Aluno", "matricula": "A900", "whatsapp": "telefone 98999991234",
        })
        self.assertEqual(resposta.status_code, 400)
        self.assertIsNone(UsuarioDAO(self.database).buscar_por_email("semfone@ifma.edu.br"))

    def test_formulario_de_cadastro_exibe_whatsapp_obrigatorio(self):
        formulario = self.client.get("/conta/criar").get_data(as_text=True)
        formulario_real = formulario.split('<form class="formulario" method="post">', 1)[1].split("</form>", 1)[0]
        self.assertIn('<label for="whatsapp">WhatsApp</label>', formulario_real)
        self.assertIn('id="whatsapp" type="tel" name="whatsapp"', formulario_real)
        self.assertIn("required", formulario_real)
        self.assertLess(formulario_real.index('name="whatsapp"'), formulario_real.index('type="submit"'))

        dados = {
            "nome": "Pessoa Teste", "email": "semwhatsapp@ifma.edu.br",
            "senha": "senha-teste-123", "confirmacao": "senha-teste-123",
            "tipo": "Aluno", "matricula": "A901",
        }
        sem_whatsapp = self.client.post("/conta/criar", data=dados)
        self.assertEqual(sem_whatsapp.status_code, 400)
        dao = UsuarioDAO(self.database)
        self.assertIsNone(dao.buscar_por_email(dados["email"]))

        dados["whatsapp"] = "(98) 99999-1234"
        com_whatsapp = self.client.post("/conta/criar", data=dados)
        self.assertEqual(com_whatsapp.status_code, 302)
        usuario = dao.buscar_por_email(dados["email"])
        self.assertEqual(usuario["whatsapp"], "5598999991234")

    def test_email_duplicado_e_senha_confirmacao(self):
        self.criar_conta(self.client, "Ana Silva", "ana@ifma.edu.br", extra={"matricula": "A1"})
        duplicada = self.criar_conta(self.client, "Outra Ana", "ANA@ifma.edu.br", extra={"matricula": "A2"})
        self.assertEqual(duplicada.status_code, 400)
        self.assertIn("já existe uma conta", duplicada.get_data(as_text=True).lower())
        divergente = self.client.post("/conta/criar", data={
            "nome": "Joana Silva", "email": "joana@ifma.edu.br", "senha": "senha-teste-123",
            "confirmacao": "diferente", "tipo": "Aluno", "matricula": "A3",
        })
        self.assertEqual(divergente.status_code, 400)

    def test_matricula_unica_e_admin_nao_pode_ser_criado_publicamente(self):
        primeira = self.criar_conta(self.client, "Ana Silva", "ana@ifma.edu.br", extra={"matricula": "A1"})
        self.assertEqual(primeira.status_code, 302)
        duplicada = self.criar_conta(self.client, "Bia Silva", "bia@ifma.edu.br", extra={"matricula": "A1"})
        self.assertEqual(duplicada.status_code, 400)
        tentativa_admin = self.client.post("/conta/criar", data={
            "nome": "Admin Falso", "email": "falso@ifma.edu.br", "senha": "senha-teste-123",
            "confirmacao": "senha-teste-123", "tipo": "Administrador",
        })
        self.assertEqual(tentativa_admin.status_code, 400)

    def test_login_incorreto_correto_logout_e_hash(self):
        self.criar_conta(self.client, "Ana Silva", "ana@ifma.edu.br", extra={"matricula": "A1"})
        usuario = UsuarioDAO(self.database).buscar_por_email("ana@ifma.edu.br")
        self.assertNotEqual(usuario["senha_hash"], "senha-teste-123")
        self.assertTrue(check_password_hash(usuario["senha_hash"], "senha-teste-123"))
        self.assertEqual(self.entrar(self.client, "ana@ifma.edu.br", "errada").status_code, 401)
        self.assertEqual(self.entrar(self.client, "ANA@ifma.edu.br").status_code, 302)
        self.assertIn(b"Ana Silva", self.client.get("/").data)
        self.assertEqual(self.client.post("/sair").status_code, 302)
        self.assertEqual(self.client.get("/minhas-publicacoes").status_code, 302)

    def test_visitante_nao_pode_publicar(self):
        self.assertEqual(self.client.get("/publicacao/nova").status_code, 302)
        self.assertEqual(self.publicar(self.client).status_code, 302)

    def test_usuario_enxerga_perfil_e_publicacoes_proprias(self):
        self.criar_conta(self.client, "Ana Silva", "ana@ifma.edu.br", extra={"matricula": "A1"})
        self.entrar(self.client, "ana@ifma.edu.br")
        self.assertEqual(self.publicar(self.client).status_code, 302)
        perfil = self.client.get("/perfil")
        minhas = self.client.get("/minhas-publicacoes")
        self.assertIn(b"Ana Silva", perfil.data)
        self.assertIn(b"Aluno", perfil.data)
        self.assertIn(b"Mochila azul", minhas.data)
        publicacao = PublicacaoDAO(self.database).buscar(1)
        self.assertEqual(publicacao.getWhatsapp(), "5598999991234")
        self.client.post("/perfil", data={"nome": "Ana Silva", "whatsapp": "98988887777"})
        self.assertEqual(PublicacaoDAO(self.database).buscar(1).getWhatsapp(), "5598988887777")
        visitante = self.app.test_client()
        self.assertEqual(visitante.get("/publicacao/1").status_code, 200)

    def test_usuario_nao_pode_editar_publicacao_de_outra_conta(self):
        self.criar_conta(self.client, "Ana Silva", "ana@ifma.edu.br", extra={"matricula": "A1"})
        self.entrar(self.client, "ana@ifma.edu.br")
        self.publicar(self.client)
        outro = self.app.test_client()
        self.criar_conta(outro, "Bia Silva", "bia@ifma.edu.br", extra={"matricula": "A2"})
        self.entrar(outro, "bia@ifma.edu.br")
        self.assertEqual(outro.get("/publicacao/1/editar").status_code, 403)
        self.assertEqual(outro.post("/publicacao/1/excluir").status_code, 403)

    def test_usuario_pode_editar_propria_publicacao(self):
        self.criar_conta(self.client, "Ana Silva", "ana@ifma.edu.br", extra={"matricula": "A1"})
        self.entrar(self.client, "ana@ifma.edu.br")
        self.publicar(self.client)
        resposta = self.client.post("/publicacao/1/editar", data={
            "titulo": "Mochila verde", "categoria": "Material escolar", "descricao": "Atualizada",
            "local": "Pátio", "data": date.today().isoformat(), "tipo": "perdido",
        })
        self.assertEqual(resposta.status_code, 302)
        self.assertIn(b"Mochila verde", self.client.get("/publicacao/1").data)

    def test_admin_pode_editar_excluir_publicacao_alheia_e_abrir_painel(self):
        self.criar_conta(self.client, "Ana Silva", "ana@ifma.edu.br", extra={"matricula": "A1"})
        self.entrar(self.client, "ana@ifma.edu.br")
        self.publicar(self.client)
        self.criar_admin()
        admin = self.app.test_client()
        self.entrar(admin, "admin@ifma.edu.br", "admin-teste-123")
        self.assertEqual(admin.get("/admin").status_code, 200)
        editar = admin.post("/publicacao/1/editar", data={
            "titulo": "Item revisado", "categoria": "Material escolar", "descricao": "Descrição revisada",
            "local": "Pátio", "data": date.today().isoformat(), "tipo": "perdido",
        })
        self.assertEqual(editar.status_code, 302)
        self.assertEqual(admin.post("/publicacao/1/resolver").status_code, 302)
        excluir = admin.post("/publicacao/1/excluir")
        self.assertEqual(excluir.status_code, 302)

    def test_visitante_e_usuario_comum_nao_acessam_admin(self):
        self.assertEqual(self.client.get("/admin").status_code, 302)
        self.criar_conta(self.client, "Ana Silva", "ana@ifma.edu.br", extra={"matricula": "A1"})
        self.entrar(self.client, "ana@ifma.edu.br")
        self.assertEqual(self.client.get("/admin").status_code, 403)

    def test_ultimo_admin_e_admin_atual_nao_podem_ser_desativados(self):
        admin_id = self.criar_admin()
        admin = self.app.test_client()
        self.entrar(admin, "admin@ifma.edu.br", "admin-teste-123")
        resposta = admin.post(f"/admin/usuarios/{admin_id}/status")
        self.assertEqual(resposta.status_code, 302)
        self.assertTrue(UsuarioDAO(self.database).buscar(admin_id)["ativo"])
        self.assertFalse(UsuarioDAO(self.database).definir_ativo(admin_id, False))

    def test_admin_nao_pode_desativar_a_propria_conta_com_outro_admin_ativo(self):
        admin_id = self.criar_admin()
        self.criar_admin("segundo-admin@ifma.edu.br")
        admin = self.app.test_client()
        self.entrar(admin, "admin@ifma.edu.br", "admin-teste-123")
        admin.post(f"/admin/usuarios/{admin_id}/status")
        self.assertTrue(UsuarioDAO(self.database).buscar(admin_id)["ativo"])

    def test_admin_pode_desativar_conta_de_usuario(self):
        self.criar_conta(self.client, "Ana Silva", "ana@ifma.edu.br", extra={"matricula": "A1"})
        usuario = UsuarioDAO(self.database).buscar_por_email("ana@ifma.edu.br")
        self.criar_admin()
        admin = self.app.test_client()
        self.entrar(admin, "admin@ifma.edu.br", "admin-teste-123")
        self.assertEqual(admin.post(f"/admin/usuarios/{usuario['id']}/status").status_code, 302)
        self.assertFalse(UsuarioDAO(self.database).buscar(usuario["id"])["ativo"])
        self.assertEqual(self.client.get("/perfil").status_code, 302)


if __name__ == "__main__":
    unittest.main()
