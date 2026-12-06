import os
from pathlib import Path
import secrets

from flask import Flask, render_template

from database.conexao import CAMINHO_BANCO, inicializar_banco


RAIZ_PROJETO = Path(__file__).resolve().parent.parent


def create_app(configuracoes=None):
    # Centraliza configurações do Flask, caminhos do projeto e inicialização do banco.
    app = Flask(
        __name__,
        template_folder=RAIZ_PROJETO / "templates",
        static_folder=RAIZ_PROJETO / "static",
    )
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        DATABASE=str(CAMINHO_BANCO),
        UPLOAD_FOLDER=str(RAIZ_PROJETO / "static" / "uploads"),
        MAX_CONTENT_LENGTH=4 * 1024 * 1024,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if configuracoes:
        app.config.update(configuracoes)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    inicializar_banco(app.config["DATABASE"])

    from app.routes import paginas

    app.register_blueprint(paginas)

    @app.errorhandler(413)
    def arquivo_muito_grande(_erro):
        return render_template(
            "erro.html",
            titulo="Arquivo muito grande",
            mensagem="A foto deve ter no máximo 4 MB.",
        ), 413

    return app
