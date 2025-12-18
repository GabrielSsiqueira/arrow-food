from flask import Blueprint, render_template, jsonify, session, request
from models.modelo import Categoria, Prato, Carrinho
from extensions.database import db
from sqlalchemy import func

publico_bp = Blueprint('publico', __name__)

@publico_bp.route('/')
def index():
    # Carregamos tudo para a primeira renderização
    categorias = Categoria.query.all()
    pratos = Prato.query.all() 
    return render_template('index.html', categorias=categorias, pratos=pratos)

@publico_bp.route('/filtrar/<int:categoria_id>')
def filtrar_por_categoria(categoria_id):
    # Se categoria_id for 0, podemos retornar todos (opcional)
    if categoria_id == 0:
        pratos = Prato.query.all()
    else:
        pratos = Prato.query.filter_by(categoria_id=categoria_id).all()
    
    # Vamos retornar JSON para o JavaScript processar na página
    lista_pratos = []
    for p in pratos:
        lista_pratos.append({
            "id": p.id,
            "nome": p.nome,
            "descricao": p.descricao,
            "preco": p.preco,
            "imagem": p.imagem
        })
    return jsonify(lista_pratos)
# --- 1. ADICIONAR OU INCREMENTAR ---
@publico_bp.route('/carrinho/adicionar', methods=['POST'])
def adicionar_ao_carrinho():
    user_id = session.get('id') # Verifique se na sua sessão é 'id' ou 'user_id'
    if not user_id:
        return jsonify({"erro": "Faça login primeiro"}), 401

    data = request.get_json()
    prato_id = data.get('id')

    item = Carrinho.query.filter_by(id_usuario=user_id, id_prato=prato_id, status='pendente').first()

    if item:
        item.quantidade += 1
    else:
        item = Carrinho(id_usuario=user_id, id_prato=prato_id, quantidade=1, status='pendente')
        db.session.add(item)

    db.session.commit()

    # BUSCA O TOTAL DE ITENS (Soma das quantidades)
    # Se você preferir contar apenas "tipos" de pratos, use Carrinho.query...count()
    total_itens = db.session.query(func.sum(Carrinho.quantidade)).filter_by(
        id_usuario=user_id, 
        status='pendente'
    ).scalar() or 0

    return jsonify({
        "mensagem": "Adicionado!", 
        "total_itens": total_itens
    }), 200

@publico_bp.route('/carrinho')
def view_carrinho():
    user_id = session.get('id')
    if not user_id:
        return redirect(url_for('auth.login'))

    # Busca itens do banco com status pendente
    itens_db = Carrinho.query.filter_by(id_usuario=user_id, status='pendente').all()
    
    # Calculamos o total para passar ao template
    total_geral = sum(item.prato.preco * item.quantidade for item in itens_db)

    return render_template('carrinho.html', itens=itens_db, total=total_geral)


# --- 2. ALTERAR QTD OU EXCLUIR (LIXEIRA) ---
@publico_bp.route('/carrinho/alterar-qtd', methods=['POST'])
def alterar_qtd():
    data = request.get_json()
    item_id = data.get('id')
    delta = data.get('delta')
    
    item = Carrinho.query.get(item_id)
    if not item:
        return jsonify({"erro": "Item não encontrado"}), 404

    # Se for remoção total (lixeira) ou quantidade chegar a zero
    if delta == -999 or (item.quantidade + delta) <= 0:
        db.session.delete(item)
        nova_qtd = 0
    else:
        item.quantidade += delta
        nova_qtd = item.quantidade

    db.session.commit()

    # Recalcula o total geral do banco para o usuário
    todos_itens = Carrinho.query.filter_by(id_usuario=item.id_usuario, status='pendente').all()
    total_geral = sum(i.prato.preco * i.quantidade for i in todos_itens)

    return jsonify({
        "nova_qtd": nova_qtd,
        "novo_subtotal": (item.prato.preco * nova_qtd) if nova_qtd > 0 else 0,
        "total_geral": total_geral
    })


# --- 3. FINALIZAR (MUDAR STATUS) ---
@publico_bp.route('/carrinho/finalizar', methods=['POST'])
def finalizar_pedido():
    user_id = session.get('id')
    itens = Carrinho.query.filter_by(id_usuario=user_id, status='pendente').all()
    
    if not itens:
        return jsonify({"erro": "Carrinho vazio"}), 400

    for item in itens:
        item.status = 'finalizado'
    
    db.session.commit()
    return jsonify({"mensagem": "Pedido finalizado!"})