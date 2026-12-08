PRAGMA foreign_keys = ON;

-- Guarda os dados comuns e o campo específico da subclasse.
CREATE TABLE IF NOT EXISTS pessoas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    idade INTEGER,
    altura REAL,
    tipo TEXT NOT NULL CHECK (tipo IN ('Pessoa', 'Aluno', 'Professor', 'TecnicoAdministrativo')),
    matricula TEXT,
    disciplina TEXT,
    setor TEXT
);

-- Cada conta pertence a uma Pessoa; os dois registros são criados juntos.
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pessoa_id INTEGER NOT NULL UNIQUE,
    email TEXT NOT NULL COLLATE NOCASE UNIQUE,
    senha_hash TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('Aluno', 'Professor', 'TecnicoAdministrativo', 'Administrador')),
    whatsapp TEXT NOT NULL DEFAULT '',
    ativo INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1)),
    FOREIGN KEY (pessoa_id) REFERENCES pessoas(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS itens (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    descricao TEXT NOT NULL,
    categoria TEXT NOT NULL,
    local TEXT NOT NULL,
    data TEXT NOT NULL,
    foto TEXT
);

-- A publicação liga um item e uma pessoa; usuario_id identifica o responsável autenticado.
CREATE TABLE IF NOT EXISTS publicacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    pessoa_id INTEGER NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('perdido', 'encontrado')),
    whatsapp TEXT NOT NULL,
    situacao TEXT NOT NULL DEFAULT 'ativa'
        CHECK (situacao IN ('ativa', 'resolvida')),
    usuario_id INTEGER,
    FOREIGN KEY (item_id) REFERENCES itens(id) ON DELETE CASCADE,
    FOREIGN KEY (pessoa_id) REFERENCES pessoas(id) ON DELETE CASCADE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE SET NULL
);
