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
                               REFERENCES usuarios(id_usuario) ON DELETE CASCADE
        ); """,

    """ CREATE TABLE IF NOT EXISTS professores (
            id_usuario   INTEGER PRIMARY KEY
                         REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
            area_atuacao TEXT NOT NULL
        ); """,

    """ CREATE TABLE IF NOT EXISTS cursos (
            id_curso      INTEGER PRIMARY KEY,
            nome          TEXT NOT NULL,
            descricao     TEXT NOT NULL,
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
            situacao_acad  TEXT NOT NULL DEFAULT 'cursando' CHECK (situacao_acad in ('cursando','aprovado','reprovado')),
            data_matricula TEXT NOT NULL DEFAULT CURRENT_DATE
        ); """,

    """ CREATE TABLE IF NOT EXISTS notas (
            id_nota      INTEGER PRIMARY KEY,
            id_matricula INTEGER NOT NULL
                         REFERENCES matriculas(id_matricula) ON DELETE CASCADE,
            avaliacao    TEXT NOT NULL,  -- ex.: 'Prova 1', 'Trabalho final'
            peso         INTEGER NOT NULL CHECK (peso > 0),
            valor        REAL NOT NULL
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

def listar_usuarios():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * from usuarios")
    usuarios = cursor.fetchall()
    conn.close()
    return usuarios

def encontrar_usuario_por_id(id_usuario):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE id_usuario = ?", (id_usuario))
    usuario = cursor.fetchone()
    conn.close()
    return usuario

def atualizar_usuario(id_usuario, nome, email, senha, perfil):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("UPDATE usuarios SET nome = ?, email = ?, senha = ?, perfil = ? WHERE id_usuario = ?", (nome, email, senha, perfil, id_usuario))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def deletar_usuario(id_usuario):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM usuarios WHERE id_usuario = ?", (id_usuario))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()




def criar_administrador_inicial():
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO usuarios (nome, email, senha, perfil) VALUES ('Admin', 'admin@admin.com', 'Admin', 'Administrador')")
        conn.commit()
        return True
    except Exception:
        return False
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

def cadastrar_curso(nome, descricao, carga_horaria, id_professor):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO cursos (nome, descricao, carga_horaria, id_professor) VALUES (?,?,?,?)", (nome, descricao, carga_horaria, id_professor))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def cadastrar_horario_curso(id_curso, dia_semana, hora_inicio, hora_fim):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO horario_curso (id_curso, dia_semana, hora_inicio, hora_fim) VALUES (?,?,?,?)", (id_curso, dia_semana, hora_inicio, hora_fim))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def cadastrar_matricula(id_aluno, id_curso, data_matricula):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO matriculas (id_aluno, id_curso, data_matricula) VALUES (?,?,?,?)", (id_aluno, id_curso, data_matricula))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def lancar_nota(id_matricula, avaliacao, peso, valor):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO notas (id_matricula, avaliacao, peso, valor) VALUES (?,?,?,?)", (id_matricula, avaliacao, peso, valor))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def consultar_notas(id_matricula):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notas WHERE id_matricula = ?", (id_matricula))
    notas = cursor.fetchall()
    conn.close()
    return notas

def consultar_media_ponderada(id_matricula):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT valor, peso FROM notas where id_matricula = ?", (id_matricula,))
    notas = cursor.fetchall()

    if not notas:
        conn.close()
        return None

    soma_ponderada = sum(valor * peso for valor, peso in notas)
    soma_pesos = sum(peso for valor, peso in notas)

    media = soma_ponderada / soma_pesos

    conn.close()
    return media

def listar_matriculas_aluno(id_aluno):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""SELECT m.situacao_acad,
                      c.nome
                      FROM matriculas m
                      INNER JOIN cursos c
                        ON m.id_curso = c.id_curso  
                      WHERE m.id_aluno = ?""", (id_aluno,))
    situacao = cursor.fetchall()

    if not situacao:
        conn.close()
        return None

    conn.close()
    return situacao

def consultar_informacoes_cursos(id_aluno):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""SELECT m.data_matricula,
                      c.nome,
                      c.descricao,
                      c.carga_horaria,
                      u.nome AS professor,
                      h.dia_semana,
                      h.hora_inicio,
                      h.hora_fim,
                      a.nome AS aluno
                      FROM matriculas m
                      INNER JOIN cursos c
                          ON m.id_curso = c.id_curso
                      INNER JOIN horarios_cursos h
                          ON m.id_curso = h.id_curso
                      INNER JOIN usuarios u
                          ON c.id_professor = u.id_usuario
                      INNER JOIN matriculas m2
                          ON c.id_curso = m2.id_curso
                      INNER JOIN usuarios a
                          ON m2.id_aluno = a.id_usuario
                      WHERE m.id_aluno = ?""", (id_aluno,))
    informacoes = cursor.fetchall()

    if not informacoes:
        conn.close()
        return None

    conn.close()
    return informacoes

def consultar_informacoes_professores(id_aluno):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""SELECT u.nome AS professor,
                      c2.nome AS curso,
                      c2.descricao,
                      c2.carga_horaria
                      FROM matriculas m
                      INNER JOIN cursos c
                          ON m.id_curso = c.id_curso
                      INNER JOIN usuarios u
                          ON c.id_professor = u.id_usuario
                      INNER JOIN cursos c2
                          ON c.id_professor = c2.id_professor
                      WHERE m.id_aluno = ?""", (id_aluno,))
    informacoes = cursor.fetchall()

    if not informacoes:
        conn.close()
        return None

    conn.close()
    return informacoes

def listar_cursos_professor(id_professor):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT nome FROM cursos WHERE id_professor = ?", (id_professor,))
    cursos = cursor.fetchall()

    if not cursos:
        conn.close()
        return None

    conn.close()
    return cursos

def consultar_alunos_curso(id_professor):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""SELECT u.id_usuario,
                      m.id_matricula,
                      u.nome,
                      u.email,
                      m.situacao_acad,
                      n.id_nota,
                      n.avaliacao,
                      n.peso,
                      n.valor
                      FROM cursos c
                      INNER JOIN matriculas m
                        ON c.id_curso = m.id_curso
                      INNER JOIN usuarios u
                        ON m.id_aluno = u.id_usuario
                      LEFT JOIN notas n
                        ON n.id_matricula = m.id_matricula
                         WHERE c.id_professor = ?""", (id_professor,))
    alunos = cursor.fetchall()

    if not alunos:
        conn.close()
        return None

    conn.close()
    return alunos

def alterar_nota(id_nota,avaliacao, peso, valor):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE notas SET avaliacao = ?, peso = ?, valor = ? WHERE id_nota = ?", (avaliacao, peso, valor, id_nota))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def remover_notas(id_nota):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM notas WHERE id_nota = ?", (id_nota))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()

def consultar_notas_alunos_responsavel(id_matricula):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""SELECT n.id_nota,
                      n.avaliacao,
                      n.peso,
                      n.valor""")

if __name__ == "__main__": #teste de criação
    if criar_tabelas():
        print("Banco criado com sucesso.")
    else:
        print("Banco já existia; tabelas verificadas.")
    criar_administrador_inicial()