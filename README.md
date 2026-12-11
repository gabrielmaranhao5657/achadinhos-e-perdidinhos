# Achadinhos e Perdidos — IFMA Campus Santa Inês

Sistema web desenvolvido para facilitar o gerenciamento de objetos perdidos e encontrados no IFMA Campus Santa Inês.

O projeto foi desenvolvido como parte do Projeto Integrador do curso Técnico em Informática, utilizando Python, Flask, SQLite e Programação Orientada a Objetos (POO).

## Objetivo

Centralizar o registro, a divulgação e o gerenciamento de objetos perdidos e encontrados no campus, facilitando a comunicação entre alunos, professores e servidores.

## Tecnologias utilizadas

- **Python:** linguagem principal do projeto.
- **Flask:** framework utilizado no desenvolvimento do backend.
- **SQLite:** banco de dados relacional.
- **HTML:** estrutura das páginas.
- **CSS:** estilização e organização visual.
- **Werkzeug:** geração e verificação de hashes de senhas.
- **Git e GitHub:** controle de versão e hospedagem do código.

## Funcionalidades

- Cadastro e autenticação de usuários.
- Login e gerenciamento de perfil.
- Cadastro de objetos perdidos e encontrados.
- Publicação de imagens dos objetos.
- Pesquisa e filtragem de publicações.
- Visualização dos detalhes das publicações.
- Gerenciamento das próprias publicações.
- Controle de permissões e painel administrativo.
- Registro de WhatsApp para facilitar o contato.
- Proteção de senhas por hash.
- Validação dos arquivos de imagem enviados.

## Estrutura do projeto

```text
achadinhos-e-perdidinhos/
│
├── app/
│   ├── models/       # Classes e modelos do sistema
│   ├── dao/          # Operações de acesso ao banco de dados
│   ├── services/     # Serviços e regras de cadastro POO
│   ├── routes.py     # Rotas e funcionalidades web
│   └── __init__.py   # Inicialização da aplicação Flask
│
├── database/
│   ├── conexao.py    # Conexão com SQLite
│   └── schema.sql    # Estrutura das tabelas
│
├── templates/        # Páginas HTML
├── static/
│   └── css/          # Arquivos de estilização
│
├── tests/            # Testes automatizados
├── docs/             # Documentação e diagramas UML
│
├── run.py            # Inicialização do sistema web
├── main.py           # Menu interativo de cadastro POO
├── criar_admin.py    # Criação de usuário administrador
├── requirements.txt  # Dependências do projeto
└── README.md         # Documentação principal
```

## Arquitetura do sistema

O projeto utiliza uma organização em camadas:

- **Models:** representam as entidades do sistema, como Pessoa, Aluno, Professor, Item e Publicacao.
- **Routes:** recebem as requisições dos usuários, realizam validações e controlam as funcionalidades.
- **Services:** organizam operações e regras relacionadas ao cadastro de pessoas.
- **DAO (Data Access Object):** concentra as operações de consulta, inserção, atualização e exclusão dos dados.
- **Database:** responsável pela conexão e estrutura do banco SQLite.

O padrão DAO separa as operações de banco de dados das demais partes da aplicação, facilitando a manutenção e organização do código.

## Banco de dados

O sistema utiliza SQLite e possui quatro tabelas principais:

| Tabela | Finalidade |
|---|---|
| `pessoas` | Armazena os dados das pessoas. |
| `usuarios` | Armazena contas, credenciais e permissões. |
| `itens` | Armazena informações dos objetos cadastrados. |
| `publicacoes` | Relaciona pessoas, itens e publicações. |

## Como executar o projeto

### 1. Clonar o repositório

```bash
git clone https://github.com/gabrielmaranhao5657/achadinhos-e-perdidinhos.git
```

### 2. Entrar na pasta

```bash
cd achadinhos-e-perdidinhos
```

### 3. Criar ambiente virtual

```bash
python -m venv .venv
```

### 4. Ativar o ambiente virtual

No Windows:

```powershell
.venv\Scripts\activate
```

### 5. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 6. Executar o sistema web

```bash
.\.venv\Scripts\python.exe run.py
```

Após iniciar, acesse pelo navegador:

http://127.0.0.1:5000/

### Menu interativo POO

Para executar a versão de demonstração via terminal:

```bash
python main.py
```

### Criar administrador

Para executar o script de criação de administrador:

```bash
python criar_admin.py
```

## Testes

O projeto possui testes automatizados para verificar funcionalidades da aplicação, persistência, autenticação, POO e menu interativo.

Para executar:

```bash
python -m pytest
```

## Documentação

Os materiais complementares estão disponíveis na pasta `docs/`, incluindo:

- Diagrama de Classes UML.
apenas

