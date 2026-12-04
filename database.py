import sqlite3
from sqlite3 import Error

### conexão com o banco de dados
def conectar():
    try:
        conn = sqlite3.connect("data.db")
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn
    except Error as e:
        print(e)
        return None


### criação das tabelas
#Aqui cada tabela é um objeto em uma lista
TABELAS = [
    """ CREATE TABLE IF NOT EXISTS usuarios (
            id_usuario      INTEGER PRIMARY KEY,
            nome            TEXT NOT NULL,
            email           TEXT NOT NULL UNIQUE,
            senha           TEXT NOT NULL,
            perfil          TEXT NOT NULL,
            ativo           INTEGER DEFAULT 1 CHECK (ativo IN (0,1)),
            cpf             TEXT UNIQUE,
            telefone        TEXT UNIQUE,
            data_nascimento TEXT,
            data_cadastro   TEXT NOT NULL DEFAULT CURRENT_DATE
        ); """,

    """ CREATE TABLE IF NOT EXISTS alunos (
            id_usuario         INTEGER PRIMARY KEY
                               REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
            registro_academico TEXT UNIQUE
        ); """,

    """ CREATE TABLE IF NOT EXISTS professores (
            id_usuario   INTEGER PRIMARY KEY
                         REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
            area_atuacao TEXT NOT NULL
        ); """,

    """ CREATE TABLE IF NOT EXISTS cursos (
            id_curso      INTEGER PRIMARY KEY,
            nome          TEXT NOT NULL,
            descricao     TEXT,
            carga_horaria INTEGER NOT NULL,
            id_professor  INTEGER REFERENCES professores(id_usuario) ON DELETE RESTRICT
        ); """,

    """ CREATE TABLE IF NOT EXISTS horarios_cursos (
            id_horario_curso INTEGER PRIMARY KEY,
            id_curso         INTEGER NOT NULL
                             REFERENCES cursos(id_curso) ON DELETE CASCADE,
            dia_semana       TEXT NOT NULL,
            hora_inicio      TEXT NOT NULL,  -- formato 'HH:MM'
            hora_fim         TEXT NOT NULL,
            CHECK (hora_fim > hora_inicio)
        ); """,

    """ CREATE TABLE IF NOT EXISTS matriculas (
            id_matricula   INTEGER PRIMARY KEY,
            id_aluno       INTEGER NOT NULL REFERENCES alunos(id_usuario) ON DELETE RESTRICT,
            id_curso       INTEGER NOT NULL REFERENCES cursos(id_curso)   ON DELETE RESTRICT,
            data_matricula TEXT NOT NULL DEFAULT CURRENT_DATE,
            UNIQUE (id_aluno, id_curso)
        ); """,

    """ CREATE TABLE IF NOT EXISTS notas (
            id_nota      INTEGER PRIMARY KEY,
            id_matricula INTEGER NOT NULL REFERENCES matriculas(id_matricula) ON DELETE CASCADE,
            avaliacao    TEXT NOT NULL,
            peso         INTEGER NOT NULL,
            valor        REAL NOT NULL,
            UNIQUE (id_matricula, avaliacao)
        ); """,
]


def criar_tabelas():
    """Cria todas as tabelas. Retorna True se o banco era novo (sem 'usuarios')."""
    conn = None #conexão sempre começa vazia e depoiis tenta fazer
    try:
        conn   = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'usuarios'")
        banco_novo = cursor.fetchone() is None

        for sql in TABELAS:
            cursor.execute(sql)

        conn.commit()
        return banco_novo
    except Error as e:
        print(e)
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

def criar_administrador_inicial():
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO usuarios (nome, email, senha, perfil) VALUES ('Admin', 'admin@admin.com', 'Admin', 'Administrador')")
        conn.commit()
    except Error as e:
        print(e)
    finally:
        if(conn):
            conn.close()

def autenticar_usuario(email,senha):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id_usuario, nome, email, perfil FROM usuarios WHERE email = ? and senha=?", (email,senha))
    dados = cursor.fetchone()
    conn.close()
    return dados

def cadastrar_usuario(nome, email, senha, perfil, cpf, telefone, data_nascimento):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO usuarios (nome, email, senha, perfil, cpf, telefone, data_nascimento) VALUES (?,?,?,?,?,?,?)", (nome, email, senha, perfil, cpf, telefone, data_nascimento))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()   

def cadastrar_aluno(id_aluno): # como foi mencionado que iriam remover o registro_acadêmico do diagrama fiz as mudanças nessa aba | alterações ma linha 134 e 143
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT perfil from usuarios where id_usuario = ?", (id_aluno,))
        check = cursor.fetchone()
        if(check[0] != "Aluno" or check is None):
            return False
        else:
            cursor.execute("INSERT INTO alunos (id_usuario) SELECT id_usuario, ? from usuarios where id_usuario = ?", (id_aluno))
            conn.commit()
            return True
    except Exception:
        return False
    finally:
        conn.close()   

def cadastrar_professor(id_usuario, area_atuacao):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT perfil from usuarios where id_usuario = ?", (id_usuario,))
        check = cursor.fetchone()
        if(check[0] != "Professor" or check is None):
            return False
        else:
            cursor.execute("INSERT INTO professores (id_usuario, area_atuacao) SELECT id_usuario, ? from usuarios where id_usuario = ?", (area_atuacao, id_usuario))
            conn.commit()
            return True
    except Exception:
        return False
    finally:
        conn.close() 
        
# listagem e deletar 
        
def listar_usuarios():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, email, perfil FROM usuarios")
    usuarios = cursor.fetchall()
    conn.close()
    return usuarios 

def deletar_usuario(id_usuario):
    try:
        conn = conectar()
        cursor = conn.cursor() 
        cursor.execute("DELETE FROM usuarios WHERE id = ?", (id_usuario,))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

#def cadastrar_curso():

if __name__ == "__main__": #teste de criação
    if criar_tabelas():
        print("Banco criado com sucesso.")
    else:
        print("Banco já existia; tabelas verificadas.")
    criar_administrador_inicial()