from flask import current_app, Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from extensions.database import db
import base64 
import os
import uuid
from models.modelo import Usuario, Categoria, Prato, Carrinho

prato_bp = Blueprint('prato', __name__, url_prefix='/prato')

@prato_bp.route('/list', methods=['GET', 'POST'])
def listar():
    if session.get('tipo_usuario') != 'admin':
        flash('Acesso restrito a administradores.', 'danger')
        return redirect(url_for('publico.index'))

    pratos = Prato.query.all()

    return render_template('admin/listar_pratos.html', pratos=pratos)

@prato_bp.route('/create')
def create_prato():
    if session.get('tipo_usuario') != 'admin':
        flash('Acesso restrito a administradores.', 'danger')
        return redirect(url_for('publico.index'))

    if request.method == 'GET':
        categorias = Categoria.query.all()
        return render_template('admin/cadastrar_prato.html', categorias=categorias)


@prato_bp.route('/cadastrar', methods=['POST'])
def cadastrar():
    data = request.get_json()
    
    try:
        # Recupera os dados do JSON
        nome = data.get('nome')
        descricao = data.get('descricao')
        preco = data.get('preco')
        categoria_id = data.get('categoria_id')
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
        caminho_diretorio = current_app.config['UPLOAD_FOLDER']
        
        # Garante que a pasta exista fisicamente
        if not os.path.exists(caminho_diretorio):
            os.makedirs(caminho_diretorio)
            
        caminho_completo = os.path.join(caminho_diretorio, nome_arquivo)

        # 5. Salva o arquivo no disco
        with open(caminho_completo, "wb") as f:
            f.write(dados_imagem)

        # --- SALVANDO NO BANCO ---
        
        novo_prato = Prato(
            nome=nome,
            descricao=descricao,
            preco=float(preco),
            categoria_id=categoria_id,
            imagem=nome_arquivo # Guardamos apenas o nome do arquivo
        )

        db.session.add(novo_prato)
        db.session.commit()

        return jsonify({"mensagem": "Prato cadastrado com sucesso!", "imagem": nome_arquivo}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"erro": str(e)}), 500

@prato_bp.route('/edit/<int:id>')
def edit(id):
    if session.get('tipo_usuario') != 'admin':
        flash('Acesso restrito a administradores.', 'danger')
        return redirect(url_for('publico.index'))

    if request.method == 'GET':
        # Busca o prato específico
        prato = Prato.query.get_or_404(id)
        
        # Busca todas as categorias para preencher o <select> no formulário
        categorias = Categoria.query.all()
        
        return render_template('admin/editar_prato.html', prato=prato, categorias=categorias)


@prato_bp.route('/atualizar/<int:id>', methods=['PUT', 'POST']) # Aceita POST para compatibilidade com alguns forms
def atualizar(id):
    prato = Prato.query.get_or_404(id)
    data = request.get_json()

    try:
        # Atualização de campos básicos
        prato.nome = data.get('nome', prato.nome)
        prato.descricao = data.get('descricao', prato.descricao)
        prato.preco = float(data.get('preco', prato.preco))
        prato.categoria_id = data.get('categoria_id', prato.categoria_id)

        # Verificação de nova imagem em Base64
        imagem_base64 = data.get('imagem')
        
        if imagem_base64:
            # 1. Preparar novos caminhos
            if "," in imagem_base64:
                imagem_base64 = imagem_base64.split(",")[1]
            
            dados_imagem = base64.b64decode(imagem_base64)
            nome_arquivo = f"{uuid.uuid4().hex}.jpg"
            caminho_diretorio = current_app.config['UPLOAD_FOLDER']
            caminho_novo = os.path.join(caminho_diretorio, nome_arquivo)

            # 2. Deletar a imagem antiga se ela existir fisicamente
            if prato.imagem:
                caminho_antigo = os.path.join(caminho_diretorio, prato.imagem)
                if os.path.exists(caminho_antigo):
                    os.remove(caminho_antigo)

            # 3. Salvar a nova imagem no disco
            with open(caminho_novo, "wb") as f:
                f.write(dados_imagem)

            # 4. Atualizar o nome da imagem no objeto do prato
            prato.imagem = nome_arquivo

        db.session.commit()
        return jsonify({"mensagem": "Prato atualizado com sucesso!", "id": prato.id}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"erro": str(e)}), 500


@prato_bp.route('/deletar/<int:id>', methods=['DELETE', 'POST'])
def deletar(id):
    # 1. Busca o prato ou retorna 404 se não existir
    prato = Prato.query.get_or_404(id)
    
    try:
        # 2. Caminho da imagem no servidor
        if prato.imagem:
            caminho_imagem = os.path.join(
                current_app.config['UPLOAD_FOLDER'], 
                prato.imagem
            )
            
            # 3. Verifica se o arquivo existe fisicamente e o remove
            if os.path.exists(caminho_imagem):
                os.remove(caminho_imagem)
        
        # 4. Remove o registro do banco de dados
        db.session.delete(prato)
        db.session.commit()
        
        return jsonify({"mensagem": f"Prato '{prato.nome}' e sua imagem foram removidos com sucesso!"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"erro": f"Erro ao excluir: {str(e)}"}), 500



