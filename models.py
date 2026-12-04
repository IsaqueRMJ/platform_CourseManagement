import database as db

class Usuario:
    def __init__(self, id_usuario, nome, email, perfil,ativo,cpf,telefone,data_nascimento):
        self.id_u            = id_usuario
        self.nome            = nome
        self.email           = email
        self.perfil          = perfil
        self.ativo           = ativo
        self.cpf             = cpf
        self.telefone        = telefone
        self.data_nascimento = data_nascimento

    # @staticmethod
    # def autenticar(email, senha):#Terminar de ajustar essa funç
    #     dados = db.autenticar_usuario(email,senha)
    #     if dados:
    #         id_u, nome, email, perfil = dados
    #         if perfil == 'admin':return Administrador(id_u, nome, email, perfil...)
    #         elif perfil == 'alun':return Aluno(id_u, nome, email, perfil...)
    #         elif perfil == 'prof':return Professor(id_u, nome, email, perfil...)
    #     return None
    
    
class Administrador(Usuario):
    def __init__(self, id_usuario, nome, email, perfil, ativo, cpf, telefone, data_nascimento, cargo_adm):
        super().__init__(id_usuario, nome, email, perfil, ativo, cpf, telefone, data_nascimento)
        self.cargo_adm       = cargo_adm    
    
    @staticmethod
    def cadastrar_usuario(nome, email, senha, perfil, cpf, telefone, data_nascimento):
        return db.cadastrar_usuario(nome, email, senha, perfil, cpf, telefone, data_nascimento)
        
    @staticmethod
    def cadastrar_aluno(id_aluno):
        return db.cadastrar_aluno(id_aluno) #tá um pouco diferente do exemplo que o olivindo trouxe, pois no cadastro ele colocava nome, email, senha e perfil
    
    @staticmethod 
    def cadastrar_professor(id_professor, area_atuacao):
        return db.cadastrar_professor(id_professor, area_atuacao)
    
    @staticmethod
    def listar_usuarios():
        usuarios = db.listar_usuarios()
        
    @staticmethod
    def deletar_usuario(id_usuario):
        return db.deletar_usuario(id_usuario)    
                
class Aluno(Usuario): # fazendo o _init_ das subclasses, usando como base o diagrama de classe
    def __init__(self, id_usuario, nome, email, perfil, ativo, cpf, telefone, data_nascimento, matriculas: list):
        super().__init__(id_usuario, nome, email, perfil, ativo, cpf, telefone, data_nascimento)
        self.matriculas      = matriculas
        
class Professor(Usuario):
    def __init__(self, id_usuario, nome, email, perfil, ativo, cpf, telefone, data_nascimento, especialidade, cursos: list):
        super().__init__(id_usuario, nome, email, perfil, ativo, cpf, telefone, data_nascimento)
        self.especialidade   = especialidade
        self.cursos          = cursos
     