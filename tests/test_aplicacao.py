from datetime import date
import base64
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import create_app
from app.dao import PublicacaoDAO


class TestAplicacao(unittest.TestCase):
    def setUp(self):
        self.pasta_temporaria = tempfile.TemporaryDirectory()
        raiz_temporaria = Path(self.pasta_temporaria.name)
        self.caminho_banco = raiz_temporaria / "teste.db"
        app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "chave-de-teste",
                "DATABASE": str(self.caminho_banco),
                "UPLOAD_FOLDER": str(raiz_temporaria / "uploads"),
            }
        )
        self.app = app
        self.cliente = app.test_client()
        self._entrar_com_conta(
            self.cliente, "Maria Silva", "maria@ifma.edu.br", "2026001"
        )

    def _entrar_com_conta(self, cliente, nome, email, matricula):
        resposta = cliente.post(
            "/conta/criar",
            data={
                "nome": nome,
                "email": email,
                "senha": "senha-segura-123",
                "confirmacao": "senha-segura-123",
                "tipo": "Aluno",
                "matricula": matricula,
                "whatsapp": "98999991234",
            },
        )
        self.assertEqual(resposta.status_code, 302)
        resposta = cliente.post(
            "/entrar", data={"email": email, "senha": "senha-segura-123"}
        )
        self.assertEqual(resposta.status_code, 302)
        cliente.post(
            "/perfil", data={"nome": nome, "whatsapp": "(98) 99999-1234"}
        )

    def _criar_publicacao(self, cliente, descricao="Mochila preta", tipo="perdido",
                          titulo="Mochila preta", categoria="Material escolar"):
        return cliente.post(
            "/publicacao/nova",
            data={
                "titulo": titulo,
                "descricao": descricao,
                "categoria": categoria,
                "local": "Biblioteca",
                "data": date.today().isoformat(),
                "tipo": tipo,
            },
        )

    def tearDown(self):
        self.pasta_temporaria.cleanup()

    def test_pagina_inicial_abre(self):
        resposta = self.cliente.get("/")
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Publica\u00e7\u00f5es ativas".encode("utf-8"), resposta.data)

    def test_cadastro_detalhe_e_resolucao(self):
        resposta = self.cliente.post(
            "/publicacao/nova",
            data={
                "titulo": "Mochila preta",
                "descricao": "Bolsa escolar preta com bolso frontal",
                "categoria": "Material escolar",
                "local": "Biblioteca",
                "data": date.today().isoformat(),
                "tipo": "perdido",
            },
            follow_redirects=True,
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertIn(b"Mochila preta", resposta.data)
        self.assertIn(b"Bolsa escolar preta com bolso frontal", resposta.data)
        self.assertIn(b"Material escolar", resposta.data)
        self.assertIn(b"wa.me/5598999991234", resposta.data)

        resposta_mural = self.cliente.get("/")
        self.assertIn(b"Mochila preta", resposta_mural.data)
        self.assertIn(b"Material escolar", resposta_mural.data)
        self.assertIn(b"Perdido", resposta_mural.data)
        self.assertIn(b"/publicacao/1", resposta_mural.data)

        resposta_resolvida = self.cliente.post(
            "/publicacao/1/resolver", follow_redirects=True
        )
        self.assertEqual(resposta_resolvida.status_code, 200)
        self.assertIn(b"marcado como resolvido", resposta_resolvida.data)
        self.assertNotIn(b"Mochila preta", self.cliente.get("/").data)

    def test_formulario_invalido_mostra_erro(self):
        resposta = self.cliente.post(
            "/publicacao/nova",
            data={
                "nome": "M",
                "whatsapp": "123",
                "descricao": "x",
                "local": "A",
                "data": "data-invalida",
                "tipo": "outro",
            },
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("título", resposta.get_data(as_text=True))
        self.assertIn("categoria", resposta.get_data(as_text=True))
        self.assertIn(b"Informe uma data v\xc3\xa1lida", resposta.data)

    def test_foto_opcional_e_upload_de_imagem(self):
        from io import BytesIO

        resposta = self.cliente.post(
            "/publicacao/nova",
            data={
                "titulo": "Garrafa verde",
                "descricao": "Garrafa verde",
                "categoria": "Acessórios",
                "local": "Pátio",
                "data": date.today().isoformat(),
                "tipo": "encontrado",
                "foto": (
                    BytesIO(
                        base64.b64decode(
                            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1Pe"
                            "AAAADUlEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC"
                        )
                    ),
                    "garrafa.png",
                ),
            },
            content_type="multipart/form-data",
            follow_redirects=True,
        )
        self.assertEqual(resposta.status_code, 200)
        uploads = list((Path(self.pasta_temporaria.name) / "uploads").iterdir())
        self.assertEqual(len(uploads), 1)
        self.assertIn(b"Encontrado", self.cliente.get("/").data)

    def test_texto_com_extensao_png_e_rejeitado(self):
        from io import BytesIO

        resposta = self.cliente.post(
            "/publicacao/nova",
            data={
                "titulo": "Garrafa verde",
                "descricao": "Garrafa verde",
                "categoria": "Acessórios",
                "local": "Pátio",
                "data": date.today().isoformat(),
                "tipo": "encontrado",
                "foto": (BytesIO(b"isto e texto, nao uma imagem"), "garrafa.png"),
            },
            content_type="multipart/form-data",
        )

        self.assertEqual(resposta.status_code, 400)
        self.assertIn(
            "O conteúdo da foto não corresponde ao formato do arquivo.".encode("utf-8"),
            resposta.data,
        )
        uploads = list((Path(self.pasta_temporaria.name) / "uploads").iterdir())
        self.assertEqual(uploads, [])

    def test_falha_ao_salvar_publicacao_reverte_pessoa(self):
        with patch(
            "app.routes.PublicacaoDAO.cadastrar",
            side_effect=RuntimeError("falha simulada ao salvar publicação"),
        ):
            resposta = self.cliente.post(
                "/publicacao/nova",
                data={
                    "nome": "Maria Silva",
                    "whatsapp": "(98) 99999-1234",
                    "titulo": "Mochila preta",
                    "descricao": "Mochila preta",
                    "categoria": "Material escolar",
                    "local": "Biblioteca",
                    "data": date.today().isoformat(),
                    "tipo": "perdido",
                },
            )

        self.assertEqual(resposta.status_code, 500)
        self.assertEqual(PublicacaoDAO(self.caminho_banco).listar(), [])

    def test_responsavel_pode_resolver_publicacao(self):
        self._criar_publicacao(self.cliente)

        resposta = self.cliente.post("/publicacao/1/resolver")

        self.assertEqual(resposta.status_code, 302)
        self.assertNotIn(b"Mochila preta", self.cliente.get("/").data)

    def test_visitante_nao_pode_resolver_publicacao_de_outra_sessao(self):
        self._criar_publicacao(self.cliente)
        visitante = self.app.test_client()

        resposta = visitante.post("/publicacao/1/resolver")

        self.assertEqual(resposta.status_code, 302)
        self.assertIn(b"Mochila preta", visitante.get("/").data)

    def test_busca_por_titulo_categoria_e_tipo(self):
        self._criar_publicacao(self.cliente)
        self._criar_publicacao(
            self.cliente, "Garrafa verde", "encontrado", "Garrafa térmica", "Acessórios"
        )

        por_titulo = self.cliente.get("/?busca=térmica")
        por_categoria = self.cliente.get("/?categoria=acessórios")
        por_tipo = self.cliente.get("/?tipo=encontrado")

        self.assertIn("Garrafa térmica".encode("utf-8"), por_titulo.data)
        self.assertNotIn(b"Mochila preta", por_titulo.data)
        self.assertIn(b"Garrafa verde", por_categoria.data)
        self.assertNotIn(b"Mochila preta", por_categoria.data)
        self.assertIn(b"Garrafa verde", por_tipo.data)
        self.assertNotIn(b"Mochila preta", por_tipo.data)

    def test_responsavel_pode_editar_publicacao(self):
        self._criar_publicacao(self.cliente)

        resposta = self.cliente.post(
            "/publicacao/1/editar",
            data={
                "nome": "Maria Silva",
                "whatsapp": "(98) 99999-1234",
                "titulo": "Mochila vermelha",
                "descricao": "Mochila com bolso externo",
                "categoria": "Material escolar",
                "local": "Pátio",
                "data": date.today().isoformat(),
                "tipo": "encontrado",
            },
        )

        self.assertEqual(resposta.status_code, 302)
        resposta_detalhes = self.cliente.get("/publicacao/1")
        self.assertIn(b"Mochila vermelha", resposta_detalhes.data)
        self.assertIn(b"Mochila com bolso externo", resposta_detalhes.data)
        self.assertIn(b"Material escolar", resposta_detalhes.data)
        self.assertIn(b"Encontrado", resposta_detalhes.data)

    def test_visitante_nao_pode_editar_ou_excluir_publicacao(self):
        self._criar_publicacao(self.cliente)
        visitante = self.app.test_client()

        resposta_edicao = visitante.post(
            "/publicacao/1/editar",
            data={
                "titulo": "Alteração indevida",
                "descricao": "Alteração indevida",
                "categoria": "Acessórios",
                "local": "Pátio",
                "data": date.today().isoformat(),
                "tipo": "encontrado",
            },
        )
        resposta_exclusao = visitante.post("/publicacao/1/excluir")

        self.assertEqual(resposta_edicao.status_code, 302)
        self.assertEqual(resposta_exclusao.status_code, 302)
        self.assertIn(b"Mochila preta", visitante.get("/").data)

    def test_responsavel_pode_excluir_publicacao(self):
        self._criar_publicacao(self.cliente)

        resposta = self.cliente.post("/publicacao/1/excluir")

        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(self.cliente.get("/publicacao/1").status_code, 404)


if __name__ == "__main__":
    unittest.main()
