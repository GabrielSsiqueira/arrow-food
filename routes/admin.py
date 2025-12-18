from flask import Blueprint, render_template, session, redirect, url_for, flash
from models.modelo import Prato, Categoria, Usuario

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
def dashboard():
    # Verificação básica de segurança
    if session.get('tipo_usuario') != 'admin':
        flash('Acesso negado!', 'danger')
        return redirect(url_for('auth.login'))
    
    # Dados para o resumo do painel
    total_pratos = Prato.query.count()
    total_categorias = Categoria.query.count()
    # Conta apenas usuários que NÃO são administradores
    total_usuarios = Usuario.query.filter(Usuario.tipo_usuario != 'admin').count()
    
    return render_template('admin/dashboard.html', 
                           pratos=total_pratos, 
                           categorias=total_categorias, 
                           usuarios=total_usuarios)