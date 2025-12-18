from flask import current_app, Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from extensions.database import db
import base64 
import os
import uuid
from models.modelo import Usuario, Categoria, Prato, Carrinho 

categoria_bp = Blueprint('categoria', __name__, url_prefix='/categoria')

# --- LISTAR ---
@categoria_bp.route('/listar')
def listar():
    if session.get('tipo_usuario') != 'admin':
        flash('Acesso restrito a administradores.', 'danger')
        return redirect(url_for('publico.index'))
    
    if request.method == 'GET':
        categorias = Categoria.query.all()
        return render_template('admin/listar_categoria.html', categorias=categorias)

@categoria_bp.route('/create')
def create_categoria():
    if session.get('tipo_usuario') != 'admin':
        flash('Acesso restrito a administradores.', 'danger')
        return redirect(url_for('publico.index'))
    
    if request.method == 'GET':
        return render_template('admin/cadastrar_categoria.html')


@categoria_bp.route('/cadastrar', methods=['POST'])
def cadastrar():
    data = request.get_json()
    
    try:
        # Recupera os dados do JSON
        nome = data.get('nome')
        descricao = data.get('descricao')
        imagem_base64 = data.get('imagem') # A string base64

        if not imagem_base64:
            return jsonify({"erro": "A imagem é obrigatória"}), 400

        # --- PROCESSO DE DECODIFICAÇÃO ---
        
        # 1. Limpa o cabeçalho do Base64 se ele existir (ex: data:image/png;base64,)
        if "," in imagem_base64:
            imagem_base64 = imagem_base64.split(",")[1]

        # 2. Decodifica para binário
        dados_imagem = base64.b64decode(imagem_base64)

        # 3. Gera um nome único para o arquivo para evitar duplicatas
        nome_arquivo = f"{uuid.uuid4().hex}.jpg"
        
        # 4. Define o caminho completo usando a config que criamos
        caminho_diretorio = current_app.config['UPLOAD_FOLDER_CAT']
        
        # Garante que a pasta exista fisicamente
        if not os.path.exists(caminho_diretorio):
            os.makedirs(caminho_diretorio)
            
        caminho_completo = os.path.join(caminho_diretorio, nome_arquivo)

        # 5. Salva o arquivo no disco
        with open(caminho_completo, "wb") as f:
            f.write(dados_imagem)

        # --- SALVANDO NO BANCO ---
        
        nova_categoria = Categoria(
            nome=nome,
            descricao=descricao,
            imagem=nome_arquivo # Guardamos apenas o nome do arquivo
        )

        db.session.add(nova_categoria)
        db.session.commit()

        return jsonify({"mensagem": "Categoria cadastrada com sucesso!", "imagem": nome_arquivo}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"erro": str(e)}), 500

# --- EDITAR (VIEW) ---
@categoria_bp.route('/edit/<int:id>')
def edit(id):
    if session.get('tipo_usuario') != 'admin':
        flash('Acesso restrito a administradores.', 'danger')
        return redirect(url_for('publico.index'))
    
    if request.method == 'GET':
        categoria = Categoria.query.get_or_404(id)
        return render_template('admin/editar_categoria.html', categoria=categoria)

@categoria_bp.route('/atualizar/<int:id>', methods=['POST'])
def atualizar(id):
    categoria = Categoria.query.get_or_404(id)
    data = request.get_json()
    
    try:
        categoria.nome = data.get('nome', categoria.nome)
        categoria.descricao = data.get('descricao', categoria.descricao)
        
        imagem_base64 = data.get('imagem') # String data:image... ou None
        
        if imagem_base64 and "base64," in imagem_base64:
            # 1. Deletar imagem antiga se ela existir
            if categoria.imagem:
                caminho_antigo = os.path.join(current_app.config['UPLOAD_FOLDER_CAT'], categoria.imagem)
                if os.path.exists(caminho_antigo):
                    os.remove(caminho_antigo)
            
            # 2. Processar nova imagem
            formato, imgstr = imagem_base64.split(';base64,') 
            dados_imagem = base64.b64decode(imgstr)
            
            novo_nome_arquivo = f"cat_{uuid.uuid4().hex[:10]}.jpg"
            caminho_novo = os.path.join(current_app.config['UPLOAD_FOLDER_CAT'], novo_nome_arquivo)
            
            with open(caminho_novo, "wb") as f:
                f.write(dados_imagem)
            
            # 3. Atualizar nome no banco
            categoria.imagem = novo_nome_arquivo
            
        db.session.commit()
        return jsonify({"mensagem": "Categoria atualizada!"}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"erro": str(e)}), 500

# --- DELETAR ---
@categoria_bp.route('/deletar/<int:id>', methods=['DELETE'])
def deletar(id):
    categoria = Categoria.query.get_or_404(id)
    
    # IMPORTANTE: Verificar se existem pratos vinculados
    if categoria.pratos:
        return jsonify({"erro": "Não é possível deletar uma categoria que possui pratos vinculados."}), 400

    try:
        if categoria.imagem:
            caminho = os.path.join(current_app.config['UPLOAD_FOLDER_CAT'], categoria.imagem)
            if os.path.exists(caminho): os.remove(caminho)
            
        db.session.delete(categoria)
        db.session.commit()
        return jsonify({"mensagem": "Categoria removida!"})
    except Exception as e:
        return jsonify({"erro": str(e)}), 500