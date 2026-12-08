# Guia de apresentação — Achadinhos e Perdidinhos

Este guia acompanha o código atual do projeto. Para estudar com pouco tempo, comece por `Pessoa` e suas subclasses, depois veja `SistemaDeCadastro`, os DAOs e o fluxo de uma rota de publicação.

## A. Visão geral

O projeto é um mural de achados e perdidos do IFMA. Visitantes consultam e pesquisam anúncios. Pessoas com conta podem publicar e gerenciar seus próprios anúncios. Administradores podem gerenciar anúncios de qualquer conta e desativar usuários.

O site usa Flask para receber requisições, templates HTML para mostrar páginas e SQLite para persistir os dados. As rotas validam os formulários e chamam os DAOs, que executam o SQL. Separadamente, `main.py` apresenta um menu de cadastro de pessoas e os conceitos de POO.

### Pastas e arquivos principais

- `app/models/`: modelos `Pessoa`, suas subclasses, `Item` e `Publicacao`.
- `app/services/`: `SistemaDeCadastro`, usado pelo menu POO.
- `app/dao/`: classes que leem e gravam dados no SQLite.
- `app/routes.py`: rotas web, validações, login e verificações de permissão.
- `database/schema.sql`: tabelas e chaves estrangeiras.
- `database/conexao.py`: conexão, transações e preparação/migração do banco.
- `templates/`: páginas HTML renderizadas pelo Flask.
- `static/`: CSS e arquivos usados pelo site, incluindo imagens enviadas.
- `tests/`: testes de POO, menu, banco, cadastro, permissões e rotas.
- `docs/uml/`: diagramas UML em MDJ, PDF e PNG.
- `main.py`: menu POO; `run.py`: inicia o site; `criar_admin.py`: cadastro manual de administrador.

## B. Onde encontrar cada coisa

| Parte | Arquivo e classe/função | O que faz |
|---|---|---|
| Dados comuns | `app/models/pessoa.py`, `Pessoa` | Guarda nome, idade e altura e oferece acesso por métodos. |
| Tipos de pessoa | `app/models/aluno.py`, `Aluno`; `professor.py`, `Professor`; `tecnico_administrativo.py`, `TecnicoAdministrativo` | Herda de `Pessoa`, acrescenta matrícula, disciplina ou setor e especializa `SeApresentar()`. |
| Anúncio | `app/models/item.py`, `Item`; `publicacao.py`, `Publicacao` | Separa os dados do objeto dos dados do anúncio, como tipo, responsável e situação. |
| Menu de cadastro | `app/services/sistema_de_cadastro.py`, `SistemaDeCadastro`; `main.py`, `menu()` | Encaminha cadastro, listagem e buscas ao `PessoaDAO` e oferece demonstração de polimorfismo. |
| Acesso aos dados | `app/dao/pessoa_dao.py`, `PessoaDAO`; `usuario_dao.py`, `UsuarioDAO`; `item_dao.py`, `ItemDAO`; `publicacao_dao.py`, `PublicacaoDAO` | Faz consultas e operações de gravação no banco e converte registros de volta em objetos. |
| Banco | `database/schema.sql`; `database/conexao.py`, `conectar()`, `obter_conexao()`, `inicializar_banco()` | Define as tabelas, abre conexão, confirma ou desfaz operações e prepara o schema. |
| Site | `app/__init__.py`, `create_app()`; `app/routes.py`, `paginas` | Configura o Flask e registra as rotas. |
| Conta e autorização | `app/routes.py`, `criar_conta()`, `entrar()`, `sair()`, `perfil()`, `login_requerido()`, `administrador_requerido()`, `_pode_gerenciar()` | Valida cadastro, controla a sessão e decide quem pode executar operações privadas. |
| Publicações | `app/routes.py`, `nova_publicacao()`, `editar_publicacao()`, `resolver_publicacao()`, `excluir_publicacao()` | Processa as operações web depois de validar os dados e a autorização. |

## C. POO

### Classe, objeto, atributos e métodos

Uma classe descreve os dados e ações de um tipo. Um objeto é uma instância dessa classe. Em `main.py`, por exemplo, `Aluno("Ana", 16, 1.60, "2026001")` cria um objeto `Aluno`. Nome, idade e altura são atributos herdados; `getNome()` e `SeApresentar()` são métodos.

### Construtor e encapsulamento

`__init__()` é o construtor: recebe os valores iniciais. Em `Pessoa`, os atributos são escritos com dois sublinhados, como `self.__nome`. O projeto acessa esses valores por métodos como `getNome()` e `setNome()`, em vez de manipulá-los diretamente nos outros módulos. Em Python, isso dificulta o acesso direto e organiza o uso dos dados; não é uma barreira de segurança.

### Herança e `super()`

`Aluno(Pessoa)`, `Professor(Pessoa)` e `TecnicoAdministrativo(Pessoa)` herdam de `Pessoa`. Cada construtor chama `super().__init__(nome, idade, altura)` para inicializar os dados comuns e depois guarda seu próprio dado específico.

### Sobrescrita e polimorfismo

As três subclasses sobrescrevem `SeApresentar()`. Cada método usa `super().SeApresentar()` e acrescenta matrícula, disciplina ou setor. Em `main.py`, `_demonstrar_polimorfismo()` percorre objetos das três classes e chama `pessoa.SeApresentar()`: a chamada tem o mesmo nome, mas o resultado depende do tipo real do objeto.

`Pessoa` é uma classe base concreta, não uma classe abstrata feita com `ABC`. Ela é usada também para contas de administrador e registros sem um tipo acadêmico. Portanto, o código demonstra a ideia de abstração por uma classe base, mas não atende a uma exigência específica de classe abstrata formal.

### Associação entre classes

Uma `Publicacao` guarda referências a um `Item` e a uma `Pessoa`. No banco, a publicação se relaciona com `itens`, `pessoas` e, quando existe, com `usuarios`. Uma conta também está ligada a uma pessoa. São essas relações que permitem exibir o objeto, o responsável e as ações autorizadas.

## D. Banco de dados e DAO

O banco padrão é `database/achadinhos.db`. O schema define:

- `pessoas`: dados comuns e os campos de matrícula, disciplina e setor.
- `usuarios`: e-mail, hash da senha, tipo, WhatsApp, estado ativo e referência única a uma pessoa.
- `itens`: título, categoria, descrição, local, data e foto.
- `publicacoes`: referência ao item, responsável, tipo perdido/encontrado, WhatsApp, situação e, quando conhecida, conta responsável.

As chaves estrangeiras mantêm as relações: usuário→pessoa, publicação→item, publicação→pessoa e publicação→usuário. `usuario_id` pode ser nulo para preservar publicações antigas sem atribuir um dono que o sistema não conhece.

DAO significa objeto de acesso a dados. Cada DAO mantém SQL fora das rotas e dos modelos. `PessoaDAO`, `ItemDAO` e `PublicacaoDAO` têm operações de cadastro, consulta, atualização e exclusão. `UsuarioDAO` cadastra, consulta, lista e atualiza contas; contas são desativadas, não apagadas. `PublicacaoDAO.resolver()` marca um anúncio como resolvido.

`obter_conexao()` usa uma conexão para a operação, confirma com `commit` se termina normalmente e faz `rollback` quando ocorre uma exceção. Na criação de uma conta, `UsuarioDAO.cadastrar()` usa a mesma conexão para inserir a pessoa e o usuário, evitando deixar apenas um dos registros gravado.

## E. Funcionamento do site

1. `run.py` chama `create_app()` em `app/__init__.py`, que configura templates, arquivos estáticos e banco e registra o blueprint `paginas`.
2. O navegador acessa uma URL. A rota correspondente em `app/routes.py` recebe a requisição e, antes dela, `carregar_usuario_atual()` consulta a sessão.
3. Em um cadastro, `criar_conta()` valida os campos, cria a subclasse escolhida e chama `UsuarioDAO`; a senha é armazenada como hash. O WhatsApp é obrigatório e fica associado à conta.
4. No login, `entrar()` compara a senha com o hash e grava o ID da conta na sessão. As rotas privadas verificam essa identificação no servidor.
5. Ao publicar, `nova_publicacao()` valida os campos e a imagem, cria `Item` e `Publicacao`, e chama `PublicacaoDAO`. O DAO salva os dados relacionados no SQLite.
6. Para editar, excluir ou resolver, a rota compara o usuário autenticado com o dono salvo na publicação; administradores também podem gerenciar anúncios alheios.
7. A rota entrega os objetos ao template correspondente em `templates/`, que monta o HTML da resposta.

O WhatsApp de uma publicação vem da conta. O botão de contato usa o endereço `wa.me` com esse número. O upload limita o tamanho e compara a extensão com a assinatura do arquivo.

## F. Roteiro de demonstração

Use uma conta de demonstração preparada e dados que possam permanecer no banco. `database/achadinhos.db` é o banco padrão do site e do menu CLI; não cadastre dados pessoais reais durante a apresentação.

1. **Página inicial como visitante:** mostre anúncios, busca e detalhes. Explique que visitantes podem consultar, mas não publicar.
2. **Entrar:** use a conta de demonstração. Mostre a navegação autenticada e explique que o servidor guarda o ID na sessão.
3. **Minhas publicações:** mostre o filtro pelo usuário conectado.
4. **Publicar ou abrir anúncio de demonstração:** explique título, categoria, descrição, tipo, responsável e WhatsApp usado no contato.
5. **Editar/resolver:** mostre as ações permitidas para o dono. Se houver uma segunda conta de demonstração, explique que ela não pode alterar o anúncio alheio.
6. **Administração:** se houver conta administradora de demonstração, mostre contagens, lista e gerenciamento. Explique a proteção contra desativar a própria conta ou o último administrador.
7. **POO no terminal:** execute `.venv\Scripts\python.exe main.py`. Escolha a opção 4 para mostrar as apresentações polimórficas sem inserir pessoas. As opções de cadastro gravam no banco padrão.

## G. Perguntas prováveis do professor

**Por que existem subclasses de `Pessoa`?**  
Para reutilizar nome, idade e altura e acrescentar o dado próprio de aluno, professor ou técnico.

**Onde aparece a herança?**  
Nas declarações `class Aluno(Pessoa)`, `class Professor(Pessoa)` e `class TecnicoAdministrativo(Pessoa)`.

**O que `super().__init__()` faz?**  
Chama o construtor da classe base para inicializar os atributos comuns.

**Como o projeto demonstra polimorfismo?**  
O menu chama `SeApresentar()` para objetos diferentes; cada subclasse fornece sua própria versão.

**O que o DAO resolve?**  
Separa o SQL do restante do programa e transforma registros do banco em objetos usados pelo sistema.

**Como a aplicação impede alteração por outra pessoa?**  
As rotas conferem a sessão e comparam o ID autenticado com o ID do dono armazenado na publicação. A interface sozinha não decide a permissão.

**A senha é guardada diretamente?**  
Não. O cadastro guarda um hash de senha; o login confere a senha informada com esse hash.

**`Pessoa` é abstrata?**  
Não. É concreta e pode ser instanciada. O projeto não usa `ABC` nem `abstractmethod`.

## Pendências para explicar com transparência

- Se o professor exigir uma classe abstrata formal, isso ainda não foi implementado: `Pessoa` não usa `ABC`.
- Publicações antigas podem ter `usuario_id` nulo. Sem informação histórica sobre o dono, o sistema não atribui essas publicações a uma conta.
- O menu POO e o site usam o banco padrão do projeto quando não recebem outro caminho. A opção de cadastro do menu grava dados; para a apresentação, use apenas dados preparados para demonstração.
- As operações CRUD de `ItemDAO` são testadas, mas o fluxo web de publicação é coordenado por `PublicacaoDAO`, que também grava a linha do item.
