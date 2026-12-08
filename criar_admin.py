import getpass
import re
import sqlite3

from werkzeug.security import generate_password_hash

from app.dao import UsuarioDAO
from app.models import Pessoa
from database.conexao import inicializar_banco


def main():
    inicializar_banco()
    usuarios = UsuarioDAO()
    if usuarios.tem_administrador():
        print("Já existe um administrador ativo. Nenhuma conta foi criada.")
        return

    nome = input("Nome do administrador: ").strip()
    email = input("E-mail: ").strip().lower()
    print("A senha não será exibida enquanto você digita. Digite normalmente e pressione Enter.")
    senha = getpass.getpass("Senha (mínimo de 8 caracteres): ")
    confirmacao = getpass.getpass("Confirme a senha: ")
    if len(nome) < 3 or len(nome) > 100:
        print("Informe um nome entre 3 e 100 caracteres.")
        return
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        print("Informe um e-mail válido.")
        return
    if len(senha) < 8 or len(senha) > 128 or senha != confirmacao:
        print("A senha precisa ter entre 8 e 128 caracteres e as confirmações devem ser iguais.")
        return
    if usuarios.buscar_por_email(email):
        print("Já existe uma conta com esse e-mail.")
        return

    try:
        usuarios.cadastrar(Pessoa(nome), email, generate_password_hash(senha), "Administrador")
    except sqlite3.IntegrityError:
        print("Não foi possível criar a conta: e-mail ou dados já cadastrados.")
        return
    print("Administrador criado. Entre pelo site com o e-mail informado.")


if __name__ == "__main__":
    main()
