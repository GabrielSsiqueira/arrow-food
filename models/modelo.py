from extensions.database import db 

from datetime import datetime

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    photo = db.Column(db.String(255), nullable=True)
    tipo_usuario = db.Column(db.String(20), default='cliente') # 'admin' ou 'cliente'
    senha_hash = db.Column(db.String(128), nullable=False)
    criado_em =  db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamento para acessar os itens do carrinho do usuário
    carrinho = db.relationship('Carrinho', backref='usuario', lazy=True)

class Carrinho(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    id_prato = db.Column(db.Integer, db.ForeignKey('prato.id'), nullable=False)
    quantidade = db.Column(db.Integer, default=1) # Sugestão: adicione este campo
    status = db.Column(db.String(50), default='pendente') # pendente, finalizado, cancelado
    data = db.Column(db.DateTime, default=datetime.utcnow)

    prato = db.relationship('Prato', backref='itens_no_carrinho')

# Tabela de Categorias
class Categoria(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text)
    imagem = db.Column(db.String(255)) # Caminho da imagem
    
    # Relacionamento para acessar os pratos a partir da categoria
    pratos = db.relationship('Prato', backref='categoria', lazy=True)

# Tabela de Pratos
class Prato(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text)
    preco = db.Column(db.Float, nullable=False)
    imagem = db.Column(db.String(255)) # Caminho da imagem
    
    # Chave Estrangeira ligando o Prato à Categoria
    categoria_id = db.Column(db.Integer, db.ForeignKey('categoria.id'), nullable=False)