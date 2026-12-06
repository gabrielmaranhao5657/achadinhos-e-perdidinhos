from datetime import date
from functools import wraps
from pathlib import Path
import re
import sqlite3
import uuid

from flask import Blueprint, current_app, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from app.dao import PublicacaoDAO, UsuarioDAO
from app.models import Aluno, Professor, TecnicoAdministrativo
from app.models import Item, Publicacao


# Agrupa as páginas web e as operações enviadas pelos formulários.
paginas = Blueprint("paginas", __name__)
EXTENSOES_DE_IMAGEM = {"jpg", "jpeg", "png", "gif", "webp"}


def _assinatura_da_imagem_e_valida(extensao, arquivo):
    cabecalho = arquivo.stream.read(12)
    arquivo.stream.seek(0)

    if extensao in ("jpg", "jpeg"):
        return cabecalho.startswith(b"\xff\xd8\xff")
    if extensao == "png":
        return cabecalho.startswith(b"\x89PNG\r\n\x1a\n")
    if extensao == "gif":
        return cabecalho.startswith((b"GIF87a", b"GIF89a"))
    if extensao == "webp":
        return cabecalho[:4] == b"RIFF" and cabecalho[8:12] == b"WEBP"
    return False


def _dao_publicacao():
    return PublicacaoDAO(current_app.config["DATABASE"])


def _dao_usuario():
    return UsuarioDAO(current_app.config["DATABASE"])


@paginas.before_request
def carregar_usuario_atual():
    # Busca a conta da sessão e disponibiliza o usuário autenticado para as rotas.
    usuario_id = session.get("usuario_id")
    g.usuario = _dao_usuario().buscar(usuario_id) if usuario_id else None
    if g.usuario and not g.usuario["ativo"]:
        session.clear()
        g.usuario = None
    elif g.usuario:
        g.usuario.pop("senha_hash", None)


@paginas.app_context_processor
def disponibilizar_usuario_atual():
    return {"usuario_atual": getattr(g, "usuario", None)}


def login_requerido(funcao):
    # Impede acesso a operações privadas quando não há usuário autenticado.
    @wraps(funcao)
    def verificar(*args, **kwargs):
        if g.usuario is None:
            flash("Entre na sua conta para continuar.", "aviso")
            return redirect(url_for("paginas.entrar", proxima=request.path))
        return funcao(*args, **kwargs)

    return verificar


def administrador_requerido(funcao):
    # Restringe a rota a contas administrativas.
    @wraps(funcao)
    def verificar(*args, **kwargs):
        if g.usuario is None:
            flash("Entre na sua conta para continuar.", "aviso")
            return redirect(url_for("paginas.entrar", proxima=request.path))
        if g.usuario["tipo"] != "Administrador":
            return _resposta_acesso_negado()
        return funcao(*args, **kwargs)

    return verificar


def _pode_gerenciar(publicacao):
    # A autorização compara a sessão com o autor real salvo no anúncio.
    return g.usuario and (
        g.usuario["tipo"] == "Administrador"
        or publicacao.getUsuarioId() == g.usuario["id"]
    )


def _validar_publicacao(dados, foto, whatsapp_padrao=None):
    whatsapp_informado = (
        whatsapp_padrao
        if whatsapp_padrao is not None
        else dados.get("whatsapp", "")
    )
    campos = {
        "titulo": dados.get("titulo", "").strip(),
        "whatsapp": re.sub(r"\D", "", whatsapp_informado.strip()),
        "descricao": dados.get("descricao", "").strip(),
        "categoria": dados.get("categoria", "").strip(),
        "local": dados.get("local", "").strip(),
        "data": dados.get("data", "").strip(),
        "tipo": dados.get("tipo", "").strip(),
        "nome_foto": None,
    }
    erros = []

    if len(campos["titulo"]) < 3 or len(campos["titulo"]) > 120:
        erros.append("O título deve ter entre 3 e 120 caracteres.")
    if campos["whatsapp"] and not 10 <= len(campos["whatsapp"]) <= 15:
        erros.append("Informe um WhatsApp com DDD e entre 10 e 15 números.")
    elif len(campos["whatsapp"]) in (10, 11):
        campos["whatsapp"] = "55" + campos["whatsapp"]
    if len(campos["descricao"]) < 3 or len(campos["descricao"]) > 500:
        erros.append("A descrição deve ter entre 3 e 500 caracteres.")
    if len(campos["categoria"]) < 2 or len(campos["categoria"]) > 50:
        erros.append("A categoria deve ter entre 2 e 50 caracteres.")
    if len(campos["local"]) < 2 or len(campos["local"]) > 120:
        erros.append("Informe um local com até 120 caracteres.")
    try:
        data_validada = date.fromisoformat(campos["data"])
        if data_validada > date.today():
            erros.append("A data não pode estar no futuro.")
    except ValueError:
        erros.append("Informe uma data válida.")
    if campos["tipo"] not in ("perdido", "encontrado"):
        erros.append("Escolha se o item foi perdido ou encontrado.")

    if foto and foto.filename:
        nome_seguro = secure_filename(foto.filename)
        extensao = Path(nome_seguro).suffix.lower().lstrip(".")
        if extensao not in EXTENSOES_DE_IMAGEM:
            erros.append("A foto precisa ser JPG, PNG, GIF ou WEBP.")
        elif not _assinatura_da_imagem_e_valida(extensao, foto):
            erros.append("O conteúdo da foto não corresponde ao formato do arquivo.")
        else:
            campos["nome_foto"] = f"{uuid.uuid4().hex}.{extensao}"

    return campos, erros


def _dados_para_edicao(publicacao):
    item = publicacao.getItem()
    pessoa = publicacao.getPessoa()
    return {
        "titulo": item.getTitulo(),
        "tipo": publicacao.getTipo(),
        "descricao": item.getDescricao(),
        "categoria": item.getCategoria(),
        "local": item.getLocal(),
        "data": item.getData(),
        "nome": pessoa.getNome(),
        "whatsapp": publicacao.getWhatsapp(),
    }


def _resposta_acesso_negado():
    return render_template(
        "erro.html",
        titulo="Acesso não autorizado",
        mensagem="Você não tem permissão para alterar esta publicação.",
    ), 403


@paginas.route("/")
def inicio():
    busca = request.args.get("busca", "").strip()
    tipo = request.args.get("tipo", "")
    categoria = request.args.get("categoria", "").strip()
    if tipo not in ("perdido", "encontrado"):
        tipo = ""
    publicacoes = _dao_publicacao().listar_ativas(busca, tipo, categoria)
    return render_template(
        "inicio.html", publicacoes=publicacoes, busca=busca, tipo=tipo,
        categoria=categoria,
    )


@paginas.route("/conta/criar", methods=["GET", "POST"])
def criar_conta():
    # Valida o formulário e cria a pessoa e a conta usando o UsuarioDAO.
    if g.usuario:
        return redirect(url_for("paginas.inicio"))
    if request.method == "GET":
        return render_template("criar_conta.html", dados={})

    dados = request.form
    nome = dados.get("nome", "").strip()
    email = dados.get("email", "").strip().lower()
    whatsapp_informado = dados.get("whatsapp", "").strip()
    whatsapp = re.sub(r"\D", "", whatsapp_informado)
    senha = dados.get("senha", "")
    confirmacao = dados.get("confirmacao", "")
    tipo = dados.get("tipo", "").strip()
    erros = []

    if len(nome) < 3 or len(nome) > 100:
        erros.append("Informe o nome completo (3 a 100 caracteres).")
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        erros.append("Informe um e-mail válido.")
    if not re.fullmatch(r"[0-9+().\s-]+", whatsapp_informado) or not 10 <= len(whatsapp) <= 15:
        erros.append("Informe um WhatsApp válido com DDD.")
    elif len(whatsapp) in (10, 11):
        whatsapp = "55" + whatsapp
    if len(senha) < 8 or len(senha) > 128:
        erros.append("A senha deve ter entre 8 e 128 caracteres.")
    if senha != confirmacao:
        erros.append("A senha e a confirmação precisam ser iguais.")
    if tipo not in ("Aluno", "Professor", "TecnicoAdministrativo"):
        erros.append("Escolha um tipo de usuário válido.")

    pessoa = None
    if tipo == "Aluno":
        matricula = dados.get("matricula", "").strip()
        if not matricula:
            erros.append("Informe a matrícula.")
        else:
            pessoa = Aluno(nome, None, None, matricula)
    elif tipo == "Professor":
        disciplina = dados.get("disciplina", "").strip()
        if not disciplina:
            erros.append("Informe a disciplina.")
        else:
            pessoa = Professor(nome, None, None, disciplina)
    elif tipo == "TecnicoAdministrativo":
        setor = dados.get("setor", "").strip()
        if not setor:
            erros.append("Informe o setor.")
        else:
            pessoa = TecnicoAdministrativo(nome, None, None, setor)

    if _dao_usuario().buscar_por_email(email):
        erros.append("Já existe uma conta com esse e-mail.")
    if erros:
        for erro in erros:
            flash(erro, "erro")
        return render_template("criar_conta.html", dados=dados), 400

    try:
        _dao_usuario().cadastrar(
            pessoa, email, generate_password_hash(senha), tipo, whatsapp
        )
    except sqlite3.IntegrityError as erro:
        mensagem = (
            "Já existe uma conta com esse e-mail."
            if "email" in str(erro).lower()
            else "Essa matrícula já está cadastrada."
        )
        flash(mensagem, "erro")
        return render_template("criar_conta.html", dados=dados), 400

    flash("Conta criada. Agora você já pode entrar.", "sucesso")
    return redirect(url_for("paginas.entrar"))


@paginas.route("/entrar", methods=["GET", "POST"])
def entrar():
    # Confere o hash da senha e guarda somente o ID do usuário na sessão.
    if g.usuario:
        return redirect(url_for("paginas.inicio"))
    if request.method == "GET":
        return render_template("entrar.html", proxima=request.args.get("proxima", ""))

    usuario = _dao_usuario().buscar_por_email(request.form.get("email", ""))
    senha = request.form.get("senha", "")
    if not usuario or not usuario["ativo"] or not check_password_hash(usuario["senha_hash"], senha):
        flash("E-mail ou senha incorretos.", "erro")
        return render_template(
            "entrar.html", proxima=request.form.get("proxima", "")
        ), 401

    session.clear()
    session["usuario_id"] = usuario["id"]
    proxima = request.form.get("proxima", "")
    if proxima.startswith("/") and not proxima.startswith("//"):
        return redirect(proxima)
    return redirect(url_for("paginas.inicio"))


@paginas.route("/sair", methods=["POST"])
@login_requerido
def sair():
    # Limpa a sessão para voltar ao site como visitante.
    session.clear()
    flash("Você saiu da sua conta.", "sucesso")
    return redirect(url_for("paginas.inicio"))


@paginas.route("/perfil", methods=["GET", "POST"])
@login_requerido
def perfil():
    # O usuário só altera os dados da conta identificada pela própria sessão.
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        whatsapp_informado = request.form.get("whatsapp", "").strip()
        whatsapp = re.sub(r"\D", "", whatsapp_informado)
        erros = []
        if len(nome) < 3 or len(nome) > 100:
            erros.append("Informe um nome completo com até 100 caracteres.")
        if not re.fullmatch(r"[0-9+().\s-]+", whatsapp_informado) or not 10 <= len(whatsapp) <= 15:
            erros.append("Informe um WhatsApp válido com DDD.")
        if erros:
            for erro in erros:
                flash(erro, "erro")
        else:
            if len(whatsapp) in (10, 11):
                whatsapp = "55" + whatsapp
            _dao_usuario().atualizar_perfil(g.usuario["id"], nome, whatsapp)
            flash("Perfil atualizado.", "sucesso")
            return redirect(url_for("paginas.perfil"))
    return render_template("perfil.html", usuario=g.usuario)


@paginas.route("/minhas-publicacoes")
@login_requerido
def minhas_publicacoes():
    # Filtra os anúncios pelo ID da conta autenticada.
    publicacoes = _dao_publicacao().listar_por_usuario(g.usuario["id"])
    return render_template("minhas_publicacoes.html", publicacoes=publicacoes)


@paginas.route("/admin")
@administrador_requerido
def painel_admin():
    usuarios = _dao_usuario().listar()
    publicacoes = _dao_publicacao().listar()
    return render_template(
        "admin.html", usuarios=usuarios, publicacoes=publicacoes,
        total_usuarios=len(usuarios), total_publicacoes=len(publicacoes),
    )


@paginas.route("/admin/usuarios/<int:usuario_id>/status", methods=["POST"])
@administrador_requerido
def alterar_status_usuario(usuario_id):
    dao = _dao_usuario()
    alvo = dao.buscar(usuario_id)
    if alvo is None:
        flash("Usuário não encontrado.", "erro")
    else:
        novo_status = not bool(alvo["ativo"])
        if (
            not novo_status
            and alvo["tipo"] == "Administrador"
            and dao.contar_administradores_ativos() <= 1
        ):
            flash("O último administrador ativo não pode ser desativado.", "erro")
        elif not novo_status and usuario_id == g.usuario["id"]:
            flash("Você não pode desativar sua própria conta.", "erro")
        else:
            if dao.definir_ativo(usuario_id, novo_status):
                flash("Situação da conta atualizada.", "sucesso")
            else:
                flash("O último administrador ativo não pode ser desativado.", "erro")
    return redirect(url_for("paginas.painel_admin"))


@paginas.route("/publicacao/nova", methods=["GET", "POST"])
@login_requerido
def nova_publicacao():
    # Cria um anúncio associando-o à conta autenticada.
    whatsapp = re.sub(r"\D", "", g.usuario["whatsapp"] or "")
    if not 10 <= len(whatsapp) <= 15:
        flash("Informe um WhatsApp válido no seu perfil antes de publicar.", "erro")
        return redirect(url_for("paginas.perfil"))
    if request.method == "GET":
        return render_template(
            "formulario.html", dados={}, hoje=date.today().isoformat(), modo_edicao=False
        )

    dados = request.form
    foto = request.files.get("foto")
    campos, erros = _validar_publicacao(
        dados, foto, g.usuario["whatsapp"]
    )

    if erros:
        for erro in erros:
            flash(erro, "erro")
        return render_template(
            "formulario.html", dados=dados, hoje=date.today().isoformat(), modo_edicao=False
        ), 400

    if foto and foto.filename and campos["nome_foto"]:
        pasta_upload = Path(current_app.config["UPLOAD_FOLDER"])
        foto.save(pasta_upload / campos["nome_foto"])

    try:
        pessoa = g.usuario["pessoa"]
        item = Item(
            campos["descricao"], campos["local"], campos["data"], campos["nome_foto"],
            titulo=campos["titulo"], categoria=campos["categoria"],
        )
        publicacao = Publicacao(item, pessoa, campos["tipo"], campos["whatsapp"])
        publicacao_id = _dao_publicacao().cadastrar(
            publicacao,
            g.usuario["pessoa_id"],
            usuario_id=g.usuario["id"],
        )
    except Exception:
        if campos["nome_foto"]:
            (Path(current_app.config["UPLOAD_FOLDER"]) / campos["nome_foto"]).unlink(
                missing_ok=True
            )
        current_app.logger.exception("Falha ao salvar uma publicação")
        flash("Não foi possível salvar a publicação. Tente novamente.", "erro")
        return render_template(
            "formulario.html", dados=dados, hoje=date.today().isoformat(), modo_edicao=False
        ), 500

    flash("Publicação cadastrada com sucesso!", "sucesso")
    return redirect(url_for("paginas.detalhes", publicacao_id=publicacao_id))


@paginas.route("/publicacao/<int:publicacao_id>/editar", methods=["GET", "POST"])
@login_requerido
def editar_publicacao(publicacao_id):
    # Verifica a autorização antes de exibir ou salvar a edição.
    dao = _dao_publicacao()
    publicacao = dao.buscar(publicacao_id)
    if publicacao is None:
        return render_template(
            "erro.html",
            titulo="Publicação não encontrada",
            mensagem="Este anúncio não existe ou já foi removido.",
        ), 404
    if not _pode_gerenciar(publicacao):
        return _resposta_acesso_negado()

    dados_atuais = _dados_para_edicao(publicacao)
    if request.method == "GET":
        return render_template(
            "formulario.html",
            dados=dados_atuais,
            hoje=date.today().isoformat(),
            modo_edicao=True,
            foto_atual=publicacao.getItem().getFoto(),
        )

    dados = request.form
    foto = request.files.get("foto")
    campos, erros = _validar_publicacao(
        dados, foto, publicacao.getWhatsapp()
    )
    if not foto or not foto.filename:
        campos["nome_foto"] = publicacao.getItem().getFoto()
    if erros:
        for erro in erros:
            flash(erro, "erro")
        return render_template(
            "formulario.html",
            dados=dados,
            hoje=date.today().isoformat(),
            modo_edicao=True,
            foto_atual=publicacao.getItem().getFoto(),
        ), 400

    if foto and foto.filename and campos["nome_foto"]:
        foto.save(Path(current_app.config["UPLOAD_FOLDER"]) / campos["nome_foto"])

    pessoa = publicacao.getPessoa()
    item = Item(
        campos["descricao"], campos["local"], campos["data"], campos["nome_foto"],
        titulo=campos["titulo"], categoria=campos["categoria"],
    )
    publicacao_atualizada = Publicacao(
        item, pessoa, campos["tipo"], campos["whatsapp"], publicacao_id,
        publicacao.getUsuarioId(),
    )
    publicacao_atualizada.setSituacao(publicacao.getSituacao())
    try:
        if not dao.atualizar(publicacao_id, publicacao_atualizada):
            if foto and foto.filename and campos["nome_foto"]:
                (Path(current_app.config["UPLOAD_FOLDER"]) / campos["nome_foto"]).unlink(
                    missing_ok=True
                )
            return render_template(
                "erro.html",
                titulo="Publicação não encontrada",
                mensagem="Este anúncio não existe ou já foi removido.",
            ), 404
    except Exception:
        if foto and foto.filename and campos["nome_foto"]:
            (Path(current_app.config["UPLOAD_FOLDER"]) / campos["nome_foto"]).unlink(
                missing_ok=True
            )
        current_app.logger.exception("Falha ao atualizar uma publicação")
        flash("Não foi possível atualizar a publicação. Tente novamente.", "erro")
        return render_template(
            "formulario.html",
            dados=dados,
            hoje=date.today().isoformat(),
            modo_edicao=True,
            foto_atual=publicacao.getItem().getFoto(),
        ), 500

    flash("Publicação atualizada com sucesso.", "sucesso")
    return redirect(url_for("paginas.detalhes", publicacao_id=publicacao_id))


@paginas.route("/publicacao/<int:publicacao_id>/excluir", methods=["POST"])
@login_requerido
def excluir_publicacao(publicacao_id):
    # Confere a permissão antes de remover o anúncio.
    publicacao = _dao_publicacao().buscar(publicacao_id)
    if publicacao is None:
        return render_template(
            "erro.html", titulo="Publicação não encontrada",
            mensagem="Este anúncio não existe ou já foi removido.",
        ), 404
    if not _pode_gerenciar(publicacao):
        return _resposta_acesso_negado()

    if not _dao_publicacao().excluir(publicacao_id):
        return render_template(
            "erro.html",
            titulo="Publicação não encontrada",
            mensagem="Este anúncio não existe ou já foi removido.",
        ), 404

    flash("Publicação excluída.", "sucesso")
    return redirect(url_for("paginas.inicio"))


@paginas.route("/publicacao/<int:publicacao_id>")
def detalhes(publicacao_id):
    # Exibe o anúncio e informa ao template quais ações o usuário pode executar.
    publicacao = _dao_publicacao().buscar(publicacao_id)
    if publicacao is None:
        return render_template(
            "erro.html",
            titulo="Publicação não encontrada",
            mensagem="Este anúncio não existe ou já foi removido.",
        ), 404
    pode_resolver = _pode_gerenciar(publicacao)
    return render_template(
        "detalhes.html", publicacao=publicacao, pode_resolver=pode_resolver,
        pode_editar=pode_resolver,
    )


@paginas.route("/publicacao/<int:publicacao_id>/resolver", methods=["POST"])
@login_requerido
def resolver_publicacao(publicacao_id):
    # Só o autor da publicação ou um administrador pode resolvê-la.
    dao = _dao_publicacao()
    publicacao = dao.buscar(publicacao_id)
    if publicacao is None:
        flash("Publicação não encontrada.", "erro")
        return redirect(url_for("paginas.inicio"))
    if not _pode_gerenciar(publicacao):
        return _resposta_acesso_negado()
    if publicacao.estaAtiva():
        dao.resolver(publicacao_id)
        flash("Item marcado como resolvido.", "sucesso")
    else:
        flash("Esta publicação já foi resolvida.", "aviso")
    return redirect(url_for("paginas.detalhes", publicacao_id=publicacao_id))
