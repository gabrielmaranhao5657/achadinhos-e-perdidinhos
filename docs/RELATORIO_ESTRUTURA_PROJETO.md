# Relatório de estrutura — Achadinhos e Perdidinhos

Relatório baseado na leitura do código e dos arquivos existentes em `C:\Users\gabri\Documents\ChatGPT\Trabalho Nerval`. As situações abaixo descrevem o que está implementado no código; esta análise não executou os testes nem validou a interface no navegador.

## 1. Estrutura de pastas

| Pasta | Para que serve e importância | Arquivos importantes | O que explicar ao professor |
|---|---|---|---|
| `app/` | Reúne a aplicação Flask e o código principal do sistema web. | `__init__.py`, `routes.py`, `models/`, `dao/`, `services/` | “A aplicação separa modelos, acesso ao banco e rotas para cada parte ter uma responsabilidade clara.” |
| `app/models/` | Define os objetos usados pelo menu e pelo site. | `pessoa.py`, `aluno.py`, `professor.py`, `tecnico_administrativo.py`, `item.py`, `publicacao.py` | “Os modelos representam pessoas, itens e anúncios; as subclasses reaproveitam a classe base Pessoa.” |
| `app/dao/` | Concentra SQL e conversão entre linhas do banco e objetos Python. | `pessoa_dao.py`, `usuario_dao.py`, `item_dao.py`, `publicacao_dao.py` | “As rotas não precisam escrever as consultas diretamente; chamam o DAO correspondente.” |
| `app/services/` | Contém a lógica do cadastro usado pelo menu CLI. | `sistema_de_cadastro.py` | “O SistemaDeCadastro encaminha cadastro, listagem e buscas para PessoaDAO.” |
| `database/` | Define e prepara o SQLite. | `schema.sql`, `conexao.py` | “O schema define tabelas e relações; a conexão controla commit e rollback.” |
| `templates/` | Contém o HTML que o Flask renderiza. | `base.html`, `inicio.html`, `criar_conta.html`, `entrar.html`, `formulario.html`, `detalhes.html`, `perfil.html`, `minhas_publicacoes.html`, `admin.html`, `erro.html` | “As rotas escolhem o template e enviam os dados para montar cada página.” |
| `static/` | Guarda arquivos servidos sem renderização. | `css/estilo.css`, `uploads/` | “O CSS define o visual; uploads guarda as imagens das publicações.” A pasta `uploads/` existe, mas pode estar vazia. |
| `tests/` | Reúne testes automatizados separados por assunto. | `test_poo.py`, `test_menu.py`, `test_sistema_de_cadastro.py`, `test_persistencia.py`, `test_autenticacao.py`, `test_aplicacao.py`, `test_criar_admin.py` | “Os testes exercitam modelos, menu, persistência, autenticação e rotas.” |
| `docs/` | Guarda material de apoio e diagramas. | `GUIA_APRESENTACAO.md`, `uml/` | “A documentação explica a implementação; o UML resume classes e relações.” |
| `.venv/` | Ambiente Python local com as dependências instaladas. | `Scripts/python.exe` e bibliotecas instaladas | É ambiente de execução local, não parte do código-fonte a explicar. |
| `.git/` | Dados internos do controle de versão. | Metadados do Git | Não é pasta da aplicação nem conteúdo que o site usa. |
| `__pycache__/` | Arquivos temporários gerados pelo Python. | Arquivos `.pyc` | Não contém a lógica do projeto; não é necessário apresentar. |

## 2. Arquivos principais

| Caminho | Função e importância na apresentação |
|---|---|
| `run.py` | Importa `create_app()` e inicia o servidor Flask. O modo debug só é ativado se `FLASK_DEBUG=1`. |
| `main.py` | Executa o menu interativo POO: cadastro, listagem, busca por nome/matrícula e demonstração de polimorfismo. As operações usam o banco padrão do projeto. |
| `app/__init__.py` | `create_app()` configura caminhos de templates e arquivos estáticos, limite de upload, chave de sessão e banco; registra as rotas. |
| `app/models/pessoa.py` | `Pessoa` define nome, idade e altura, métodos de acesso e `SeApresentar()`. Os campos usam nomes com dois sublinhados. |
| `app/models/aluno.py` | `Aluno(Pessoa)` acrescenta matrícula; usa `super().__init__()` e sobrescreve `SeApresentar()`. |
| `app/models/professor.py` | `Professor(Pessoa)` acrescenta disciplina e sobrescreve `SeApresentar()`. |
| `app/models/tecnico_administrativo.py` | `TecnicoAdministrativo(Pessoa)` acrescenta setor e sobrescreve `SeApresentar()`. |
| `app/models/item.py` | Guarda título, categoria, descrição, local, data e foto de um objeto. |
| `app/models/publicacao.py` | Liga um `Item` a uma `Pessoa` e guarda tipo, WhatsApp, situação e IDs de publicação/conta. `resolver()` altera a situação no objeto. |
| `app/services/sistema_de_cadastro.py` | `SistemaDeCadastro` encaminha cadastro, listagem e buscas para `PessoaDAO`; é usado por `main.py`. |
| `app/dao/pessoa_dao.py` | `PessoaDAO` faz CRUD de pessoas e recria a subclasse adequada pelo campo `tipo` do banco. |
| `app/dao/usuario_dao.py` | `UsuarioDAO` cria e consulta contas, atualiza perfil/WhatsApp e ativa ou desativa usuários. Cadastro de pessoa e conta usa a mesma conexão. Contas são desativadas, não excluídas. |
| `app/dao/item_dao.py` | `ItemDAO` contém CRUD da tabela `itens`. O fluxo web de publicação, porém, é conduzido por `PublicacaoDAO`, que também grava o item relacionado. |
| `app/dao/publicacao_dao.py` | `PublicacaoDAO` consulta anúncios com seus itens e pessoas, filtra ativos, cadastra, atualiza, resolve e exclui. |
| `app/routes.py` | Blueprint `paginas`: valida formulários, coordena login/perfil/admin e chama os DAOs. As rotas de publicação verificam o dono ou a função administrativa. |
| `database/schema.sql` | Cria `pessoas`, `usuarios`, `itens` e `publicacoes`, com restrições e chaves estrangeiras. |
| `database/conexao.py` | Define o caminho padrão `database/achadinhos.db`, ativa chaves estrangeiras e oferece conexão com confirmação ou rollback. `inicializar_banco()` aplica schema e migrações compatíveis. |
| `templates/` e `static/css/estilo.css` | HTML das páginas e regras visuais. `base.html` compartilha cabeçalho e navegação; formulários e telas específicas ficam em templates próprios. |
| `tests/` | Testes em `unittest`, incluindo casos de permissões, operações dos DAOs e rotas. Nesta análise, os testes não foram executados. |
| `docs/GUIA_APRESENTACAO.md` | Guia didático já existente para preparar a explicação oral. |
| `docs/uml/diagrama_classes.mdj`, `.pdf`, `.png` | Arquivo editável e exportações do diagrama. Os três arquivos existem; o MDJ inclui os modelos, `SistemaDeCadastro` e os DAOs principais. A inspeção deste relatório não comparou visualmente as exportações. |
| `criar_admin.py` | Script manual que pede nome, e-mail e senha oculta e cria uma conta administrativa. Não há criação pública de administradores. |
| `requirements.txt` | Declara Flask como dependência Python (`Flask>=3.1,<4.0`). |
| `.gitignore` | Ignora ambiente virtual, caches, arquivos `.env`, bancos locais e uploads. |
| `README.md` | Documenta objetivo, instalação, execução do site e menu, testes, autenticação, POO e estrutura. |

## 3. Fluxo completo do sistema

1. **Acesso ao site:** `run.py` chama `create_app()` em `app/__init__.py`. O Flask registra o blueprint `paginas`; `/` chama `inicio()` em `app/routes.py`, consulta as publicações ativas em `PublicacaoDAO` e renderiza `templates/inicio.html`.
2. **Cadastro:** o navegador envia o formulário de `templates/criar_conta.html` para `criar_conta()`. A rota valida nome, e-mail, tipo, dado específico, senha e WhatsApp, instancia `Aluno`, `Professor` ou `TecnicoAdministrativo` e chama `UsuarioDAO.cadastrar()`. O DAO grava pessoa e conta na mesma conexão SQLite. A senha é armazenada como hash.
3. **Login:** `entrar()` consulta `UsuarioDAO` pelo e-mail, compara a senha informada com o hash e guarda o ID da conta na sessão Flask. No início das requisições, `carregar_usuario_atual()` busca a conta da sessão.
4. **Publicação:** `nova_publicacao()` exige login e WhatsApp válido. A rota valida os campos e, se enviada, a imagem; constrói `Item` e `Publicacao` e chama `PublicacaoDAO.cadastrar()` com IDs da pessoa e da conta autenticadas.
5. **Salvamento:** `PublicacaoDAO` insere o item e a publicação relacionada. A conexão em `database/conexao.py` confirma a transação se tudo termina normalmente ou desfaz a operação em caso de exceção.
6. **Consulta e pesquisa:** `inicio()` passa busca, tipo e categoria a `PublicacaoDAO.listar_ativas()`. `detalhes()` busca um anúncio por ID e renderiza `detalhes.html`; o contato usa o WhatsApp registrado na publicação.
7. **Edição e resolução:** `editar_publicacao()`, `resolver_publicacao()` e `excluir_publicacao()` buscam a publicação e verificam autorização antes de alterar dados. A resolução atualiza a situação para `resolvida`.
8. **Permissões:** `login_requerido()` protege ações de usuário conectado; `administrador_requerido()` restringe o painel. `_pode_gerenciar()` permite alterar publicação ao administrador ou à conta cujo ID está salvo como responsável. A autorização ocorre no servidor, não só no template.
9. **DAOs:** as rotas não fazem a persistência diretamente. Chamam `UsuarioDAO` para contas e `PublicacaoDAO` para anúncios; o menu usa `SistemaDeCadastro`, que chama `PessoaDAO`.

## 4. Requisitos acadêmicos

Situação avaliada pela presença e estrutura do código; ela não substitui execução de demonstração ou validação manual.

| Requisito | Onde está implementado | Como demonstrar | Como explicar oralmente | Situação |
|---|---|---|---|---|
| Classe base Pessoa | `app/models/pessoa.py` | Mostrar o construtor e `getNome()` | “Pessoa reúne os dados comuns.” | Atendido |
| Encapsulamento | `Pessoa` e subclasses, atributos `__nome`, `__matricula` etc. | Mostrar campo privado e método getter/setter | “Os atributos são acessados pelos métodos da classe.” | Atendido |
| Herança | `Aluno`, `Professor`, `TecnicoAdministrativo` | Apontar `class Aluno(Pessoa)` e equivalentes | “As subclasses reaproveitam a classe base.” | Atendido |
| Construtores e `super()` | `__init__()` das três subclasses | Abrir um construtor | “`super()` inicializa nome, idade e altura herdados.” | Atendido |
| Sobrescrita e polimorfismo | `SeApresentar()` nas subclasses; `main.py`, `_demonstrar_polimorfismo()` | Menu → opção 4 | “A mesma chamada retorna apresentação adequada ao tipo do objeto.” | Atendido |
| Abstração formal | `Pessoa` é classe base concreta; não há `ABC`/`abstractmethod` | Mostrar declaração de `Pessoa` | “A classe organiza dados comuns, mas não é abstrata formalmente.” | Parcial |
| SistemaDeCadastro | `app/services/sistema_de_cadastro.py` | Menu: cadastrar, listar, buscar | “O serviço encaminha as ações ao DAO.” | Atendido |
| Associação entre classes | `Publicacao` contém `Item` e `Pessoa`; `UsuarioDAO` liga usuário a pessoa | Mostrar construtor e FKs do schema | “O anúncio referencia o objeto, o responsável e, quando conhecido, a conta.” | Atendido |
| SQLite e schema | `database/achadinhos.db`, `database/schema.sql` | Mostrar tabelas no schema | “O banco relacional persiste contas, pessoas, itens e anúncios.” | Atendido |
| SQL | Métodos dos DAOs; consultas usam parâmetros `?` | Mostrar uma consulta em `pessoa_dao.py` ou `publicacao_dao.py` | “Os valores são passados separados do comando SQL.” | Atendido |
| DAO | `app/dao/` | Comparar rota e método DAO chamado | “O DAO separa acesso ao banco das regras da rota.” | Atendido |
| CRUD | `PessoaDAO`, `ItemDAO`, `PublicacaoDAO` | Mostrar métodos `cadastrar/listar/buscar/atualizar/excluir` | “Esses DAOs cobrem criar, consultar, atualizar e excluir.” | Atendido |
| Exclusão de contas | `UsuarioDAO.definir_ativo()` | Mostrar ação de desativação no painel | “Contas são desativadas; não há exclusão física de usuário.” | Parcial |

## 5. Preparação: apresentação de 10 a 15 minutos

| Tempo | Etapa | O que fazer e dizer |
|---|---|---|
| 1 min | Introdução | Apresentar o problema: objetos perdidos nem sempre retornam ao dono; o sistema organiza anúncios e contato. |
| 1 min | Objetivo e solução | Explicar mural, busca, contato por WhatsApp e anúncios de perdido/encontrado. |
| 2 min | Estrutura | Mostrar `app/models`, `app/dao`, `app/routes.py` e `database/schema.sql`; explicar responsabilidade de cada uma. |
| 4–5 min | Demonstração web | Como visitante, pesquisar e abrir detalhes; entrar com conta de demonstração; mostrar minhas publicações e, se preparado, criar ou editar anúncio. Mostrar resolução e contato. |
| 2–3 min | Explicação técnica | Demonstrar Pessoa/subclasses e opção 4 do menu; mostrar `super()`, `SeApresentar()` e `SistemaDeCadastro`. Depois apontar DAO e chaves estrangeiras. |
| 1 min | Conclusão | Resumir persistência, permissões e separar o que foi demonstrado do que é uma limitação conhecida. |

Use uma conta e anúncios preparados para a apresentação. O site e `main.py` usam por padrão `database/achadinhos.db`; cadastrar pelo menu grava nesse banco. O roteiro evita o cadastro pelo CLI quando não se quer inserir novos registros.

## 6. Pontos de atenção

- **Abstração formal:** `Pessoa` não herda de `ABC`; se o professor exigir classe abstrata, esse requisito não está formalmente implementado. O código usa `Pessoa` concreta inclusive para a conta de administrador.
- **Dados pessoais:** o menu CLI solicita idade e altura; no cadastro web, as subclasses são criadas com `idade=None` e `altura=None`. Explique essa diferença se o professor comparar os dois cadastros.
- **Publicações antigas:** `publicacoes.usuario_id` permite `NULL` para preservar anúncios legados sem autor autenticado conhecido. Não se deve inventar a conta responsável por eles.
- **Usuários:** a administração desativa contas, sem exclusão física. O banco impede desativação do último administrador ativo; a interface também oculta a ação sobre a própria conta.
- **ItemDAO e site:** `ItemDAO` oferece CRUD e tem testes de persistência, mas a publicação web grava item e anúncio coordenados por `PublicacaoDAO`. Explique que o DAO de item continua sendo exercitado pelo CRUD/testes, sem dizer que a rota web o chama.
- **UML:** MDJ, PDF e PNG estão presentes, e o MDJ lista as classes principais. A correspondência visual entre PDF e PNG não foi conferida nesta análise; abra os arquivos antes de projetar.
- **Testes:** há testes para POO, menu, DAO, autenticação e rotas. Eles não foram executados durante a elaboração deste relatório; não apresente um resultado de aprovação sem rodá-los.
- **Execução local:** `SECRET_KEY` pode ser configurada por variável de ambiente para manter sessões entre reinícios. O menu CLI e o site compartilham o banco padrão, portanto use dados preparados.
