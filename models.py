from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(256), nullable=False)
    perfil = db.Column(db.String(20), nullable=False)  # admin, professor, aluno
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)

    emprestimos = db.relationship('Emprestimo', backref='usuario', lazy=True)
    sugestoes = db.relationship('Sugestao', backref='professor', lazy=True)

    def set_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)

    def check_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)

    @property
    def limite_emprestimos(self):
        return 5 if self.perfil == 'professor' else 3

    @property
    def prazo_devolucao(self):
        return 15 if self.perfil == 'professor' else 7

    @property
    def emprestimos_ativos(self):
        return [e for e in self.emprestimos if e.data_devolucao is None]

    @property
    def pode_emprestar(self):
        return len(self.emprestimos_ativos) < self.limite_emprestimos


class Livro(db.Model):
    __tablename__ = 'livros'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    autores = db.Column(db.String(200), nullable=False)
    isbn = db.Column(db.String(20), unique=True, nullable=False)
    categoria = db.Column(db.String(80), nullable=False)
    editora = db.Column(db.String(100), nullable=False)
    ano = db.Column(db.Integer, nullable=False)
    qtd_total = db.Column(db.Integer, nullable=False, default=1)
    qtd_disponivel = db.Column(db.Integer, nullable=False, default=1)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)

    emprestimos = db.relationship('Emprestimo', backref='livro', lazy=True)

    @property
    def disponivel(self):
        return self.qtd_disponivel > 0


class Emprestimo(db.Model):
    __tablename__ = 'emprestimos'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    livro_id = db.Column(db.Integer, db.ForeignKey('livros.id'), nullable=False)
    data_emprestimo = db.Column(db.DateTime, default=datetime.utcnow)
    data_prevista = db.Column(db.DateTime, nullable=False)
    data_devolucao = db.Column(db.DateTime, nullable=True)

    @property
    def atrasado(self):
        if self.data_devolucao is None:
            return datetime.utcnow() > self.data_prevista
        return False

    @property
    def ativo(self):
        return self.data_devolucao is None


class Sugestao(db.Model):
    __tablename__ = 'sugestoes'
    id = db.Column(db.Integer, primary_key=True)
    professor_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    autores = db.Column(db.String(200), nullable=True)
    observacao = db.Column(db.Text, nullable=True)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    avaliado = db.Column(db.Boolean, default=False)
