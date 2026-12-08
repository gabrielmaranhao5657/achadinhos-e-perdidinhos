# Achadinhos e Perdidinhos — IFMA

Aplicação escolar de achados e perdidos do IFMA Campus Santa Inês. O mural divulga itens perdidos e encontrados, permite pesquisar publicações e entrar em contato com o responsável.

## Tecnologias

Python 3.12 ou mais recente, Flask, SQLite, HTML e CSS. As imagens são verificadas pela extensão e pela assinatura do arquivo. O limite de upload é 4 MB.

## Instalação no Windows

Abra o PowerShell nesta pasta e crie o ambiente virtual. Depois instale as dependências:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Executar o site

```powershell
.venv\Scripts\python.exe run.py
```

Abra http://127.0.0.1:5000. O banco `database/achadinhos.db` é preparado automaticamente na primeira execução.

Ao iniciar, o sistema acrescenta título e categoria aos bancos antigos sem apagar publicações. O título antigo recebe a descrição e a categoria fica como “Outros”.

Para manter as sessões após reiniciar o processo, configure uma chave secreta privada na variável `SECRET_KEY`:

```powershell
$env:SECRET_KEY = (& .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))")
\.venv\Scripts\python.exe run.py
```

O modo de depuração fica desligado por padrão.

## Executar o menu POO

Em outro terminal:

```powershell
.venv\Scripts\python.exe main.py
```

O menu cadastra e lista alunos, professores e técnicos administrativos, busca por nome ou matrícula e demonstra `SeApresentar()` por polimorfismo. Ele usa o mesmo banco SQLite do projeto.

## Testes

```powershell
.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

Os testes de banco e aplicação criam bancos e uploads temporários e os removem ao terminar.

## Contas, login e permissões

Visitantes podem consultar e pesquisar o mural. Para publicar ou gerenciar anúncios próprios, crie uma conta de aluno, professor ou técnico administrativo e entre com e-mail e senha. O cadastro pede matrícula para aluno, disciplina para professor e setor para técnico. A senha é guardada em forma de hash, nunca em texto puro.

Cada conta está ligada a uma Pessoa ou subclasse. O cadastro exige um WhatsApp válido, que pode ser atualizado no perfil e é usado nas publicações. Assim, os anúncios usam o autor autenticado e não pedem o nome novamente. Usuários comuns só editam, resolvem e excluem anúncios ligados à sua conta. Administradores podem gerenciar todas as publicações e desativar outras contas. Um administrador não pode desativar a própria conta, e o sistema bloqueia a desativação do último administrador ativo. Contas são desativadas, não apagadas.

O primeiro administrador é criado localmente pelo script. O cadastro público não oferece essa opção:

```powershell
.\.venv\Scripts\python.exe criar_admin.py
```

O script solicita nome, e-mail e senha sem gravá-la no código. Ele verifica se já existe uma conta administradora.

## Classes, POO e acesso ao banco

`Pessoa` guarda nome, idade e altura em atributos privados. `Aluno`, `Professor` e `TecnicoAdministrativo` herdam de `Pessoa`, chamam `super().__init__()` e implementam sua própria versão de `SeApresentar()`. O cadastro de conta cria a subclasse escolhida e o DAO reconstrói o mesmo tipo ao consultar o banco. O menu também percorre objetos das três subclasses e chama o mesmo método, demonstrando polimorfismo. `Pessoa` permanece concreta porque o administrador e dados antigos podem não pertencer a uma dessas funções específicas.

`SistemaDeCadastro` usa `PessoaDAO` para o cadastro, a listagem e as buscas do menu. `UsuarioDAO` grava e consulta contas e suas Pessoas na mesma transação. Os DAOs concentram os comandos SQLite. O esquema e as migrações compatíveis estão em `database/`; as chaves estrangeiras relacionam contas às pessoas e publicações aos itens, pessoas e contas. Publicações antigas continuam no banco sem um usuário associado, pois o sistema não tem como descobrir com segurança qual conta seria dona delas. Os testes usam bancos temporários.

## Estrutura

- `app/models/`: `Pessoa` e subclasses, além de `Item` e `Publicacao`.
- `app/services/sistema_de_cadastro.py`: cadastro, listagem e buscas do menu POO.
- `app/dao/`: DAOs que consultam e alteram pessoas, contas, itens e publicações no SQLite.
- `app/routes.py`: rotas Flask para páginas, formulários, login, publicações e permissões.
- `app/__init__.py`: configura o Flask, os caminhos de templates e arquivos estáticos e o banco.
- `database/conexao.py`: abre conexões, trata falhas e prepara o banco; `schema.sql` define tabelas e relações.
- `templates/`: HTML das páginas. `static/css/estilo.css` contém os estilos.
- `main.py`: menu interativo do cadastro POO. `run.py`: inicialização do site. `criar_admin.py`: criação manual do primeiro administrador.
- `tests/`: testes de POO, menu, persistência, contas, permissões e rotas; usam bancos temporários.
- `docs/uml/`: diagrama UML em PDF, PNG e MDJ editável.

## UML

- [Diagrama de classes (PDF)](docs/uml/diagrama_classes.pdf)
- [Diagrama de classes (PNG)](docs/uml/diagrama_classes.png)
- [Arquivo editável (MDJ)](docs/uml/diagrama_classes.mdj)

## Fluxo do site

`run.py` inicia o Flask. As rotas de `app/routes.py` recebem as requisições, validam os formulários e chamam os DAOs. Os DAOs executam consultas parametrizadas no SQLite; a conexão confirma operações concluídas e faz rollback em caso de erro. O HTML fica em `templates/` e o CSS em `static/`.
