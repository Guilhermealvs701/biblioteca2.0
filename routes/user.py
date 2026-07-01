from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db, Sugestao

user_bp = Blueprint('user', __name__, url_prefix='/painel')

@user_bp.route('/')
@login_required
def painel():
    if current_user.perfil == 'admin':
        return redirect(url_for('admin.emprestimos'))
    return render_template('user/painel.html')

@user_bp.route('/sugestao', methods=['POST'])
@login_required
def enviar_sugestao():
    if current_user.perfil != 'professor':
        flash('Apenas professores podem sugerir aquisições.', 'danger')
        return redirect(url_for('user.painel'))
    titulo = request.form.get('titulo', '').strip()
    autores = request.form.get('autores', '').strip()
    obs = request.form.get('observacao', '').strip()
    if not titulo:
        flash('Informe o título do livro.', 'warning')
    else:
        s = Sugestao(professor_id=current_user.id, titulo=titulo, autores=autores, observacao=obs)
        db.session.add(s)
        db.session.commit()
        flash('Sugestão enviada ao bibliotecário!', 'success')
    return redirect(url_for('user.painel'))
