from flask import current_app, Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from extensions.database import db 
import base64
import os
import uuid
from models.modelo import Usuario, Categoria, Prato, Carrinho

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        senha = request.form['senha']

        usuario = Usuario.query.filter_by(email=email).first()
        if usuario and check_password_hash(usuario.senha_hash, senha):
            session['id'] = usuario.id
            session['nome'] = usuario.nome
            session['tipo_usuario'] = usuario.tipo_usuario
            session['photo'] = usuario.photo

            flash('login realizado com sucesso', 'success')
            return redirect(url_for('publico.index'))
        
        else:
            flash('Usuario ou senha invalidos', 'error')
            return redirect(url_for('auth.login'))
    
    return render_template('auth/login.html')

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        senha = request.form['senha']

        if Usuario.query.filter_by(email=email).first():
            flash('email já cadastrado', 'error')
            return redirect(url_for('auth.register'))

        senha_hash = generate_password_hash(senha)
        novo_usuario = Usuario(
            nome=nome,
            email=email,
            senha_hash=senha_hash
        )
        db.session.add(novo_usuario)
        db.session.commit()

        flash('Cadastro realizado com sucesso', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html')


@bp.route('/admin-secret', methods=['GET', 'POST'])
def register_admin():
    existe_admin = Usuario.query.filter_by(tipo_usuario='admin').first()

    if existe_admin:
        flash('já existe usuário administrador cadastrado', 'warning')
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        senha = request.form['senha']

        if Usuario.query.filter_by(email=email).first():
            flash('email já cadastrado', 'error')
            return redirect(url_for('auth.register_admin'))

        senha_hash = generate_password_hash(senha)
        novo_usuario = Usuario(
            nome=nome,
            email=email,
            tipo_usuario='admin',
            senha_hash=senha_hash
        )
        db.session.add(novo_usuario)
        db.session.commit()

        flash('Cadastro realizado com sucesso', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register_adm.html')

@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))


@bp.route('/perfil')
def perfil():
    if 'id' not in session:
        flash('Faça login para acessar seu perfil', 'warning')
        return redirect(url_for('auth.login'))
    
    usuario = Usuario.query.get(session['id'])
    return render_template('auth/perfil.html', usuario=usuario)


@bp.route('/atualizar-foto', methods=['POST'])
def atualizar_foto():
    if 'id' not in session:
        return jsonify({"erro": "Não autorizado"}), 401
    
    data = request.get_json()
    imagem_base64 = data.get('imagem')
    
    if not imagem_base64:
        return jsonify({"erro": "Nenhuma imagem enviada"}), 400

    try:
        # Remove o cabeçalho do base64 se existir
        if "," in imagem_base64:
            imagem_base64 = imagem_base64.split(",")[1]
        
        dados_imagem = base64.b64decode(imagem_base64)
        nome_arquivo = f"user_{session['id']}_{uuid.uuid4().hex[:8]}.jpg"
        
        # Caminho da pasta (garanta que a pasta exista)
        caminho_dir = os.path.join(current_app.static_folder, 'uploads/usuarios')
        if not os.path.exists(caminho_dir):
            os.makedirs(caminho_dir)

        caminho_completo = os.path.join(caminho_dir, nome_arquivo)
        
        with open(caminho_completo, "wb") as f:
            f.write(dados_imagem)

        # Atualiza no banco
        usuario = Usuario.query.get(session['id'])
        # Deletar foto antiga se não for a default
        if usuario.photo and usuario.photo != 'default_user.png':
            antiga = os.path.join(caminho_dir, usuario.photo)
            if os.path.exists(antiga): os.remove(antiga)
            
        usuario.photo = nome_arquivo
        db.session.commit()
        
        return jsonify({"mensagem": "Foto atualizada!"}), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500