from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from functools import wraps
from models import db, Usuario, Livro, Emprestimo, Sugestao
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.perfil != 'admin':
            flash('Acesso restrito ao Bibliotecário.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated

# ── Usuários ──────────────────────────────────────────────
@admin_bp.route('/usuarios')
@login_required
@admin_required
def usuarios():
    lista = Usuario.query.order_by(Usuario.nome).all()
    return render_template('admin/usuarios.html', usuarios=lista)

@admin_bp.route('/usuarios/novo', methods=['GET', 'POST'])
@login_required
@admin_required
def novo_usuario():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip()
        senha = request.form.get('senha', '')
        perfil = request.form.get('perfil', '')
        if not all([nome, email, senha, perfil]):
            flash('Preencha todos os campos.', 'warning')
        elif perfil not in ('admin', 'professor', 'aluno'):
            flash('Perfil inválido.', 'danger')
        elif Usuario.query.filter_by(email=email).first():
            flash('E-mail já cadastrado.', 'danger')
        else:
            u = Usuario(nome=nome, email=email, perfil=perfil)
            u.set_senha(senha)
            db.session.add(u)
            db.session.commit()
            flash(f'Usuário {nome} cadastrado com sucesso!', 'success')
            return redirect(url_for('admin.usuarios'))
    return render_template('admin/form_usuario.html', usuario=None)

@admin_bp.route('/usuarios/<int:id>/editar', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_usuario(id):
    u = Usuario.query.get_or_404(id)
    if request.method == 'POST':
        u.nome = request.form.get('nome', '').strip()
        u.perfil = request.form.get('perfil', '')
        u.ativo = 'ativo' in request.form
        nova_senha = request.form.get('senha', '')
        if nova_senha:
            u.set_senha(nova_senha)
        db.session.commit()
        flash('Usuário atualizado.', 'success')
        return redirect(url_for('admin.usuarios'))
    return render_template('admin/form_usuario.html', usuario=u)

# ── Livros ────────────────────────────────────────────────
@admin_bp.route('/livros')
@login_required
@admin_required
def livros():
    lista = Livro.query.order_by(Livro.titulo).all()
    return render_template('admin/livros.html', livros=lista)

@admin_bp.route('/livros/novo', methods=['GET', 'POST'])
@login_required
@admin_required
def novo_livro():
    if request.method == 'POST':
        isbn = request.form.get('isbn', '').strip()
        qtd = int(request.form.get('qtd_total', 0))
        ano = int(request.form.get('ano', 0))
        if Livro.query.filter_by(isbn=isbn).first():
            flash('ISBN já cadastrado.', 'danger')
        elif qtd < 0:
            flash('Quantidade não pode ser negativa.', 'danger')
        else:
            l = Livro(
                titulo=request.form.get('titulo','').strip(),
                autores=request.form.get('autores','').strip(),
                isbn=isbn,
                categoria=request.form.get('categoria','').strip(),
                editora=request.form.get('editora','').strip(),
                ano=ano,
                qtd_total=qtd,
                qtd_disponivel=qtd,
            )
            db.session.add(l)
            db.session.commit()
            flash('Livro cadastrado!', 'success')
            return redirect(url_for('admin.livros'))
    return render_template('admin/form_livro.html', livro=None)

@admin_bp.route('/livros/<int:id>/editar', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_livro(id):
    l = Livro.query.get_or_404(id)
    if request.method == 'POST':
        isbn = request.form.get('isbn', '').strip()
        qtd = int(request.form.get('qtd_total', 0))
        existe = Livro.query.filter(Livro.isbn == isbn, Livro.id != id).first()
        if existe:
            flash('ISBN já usado por outro livro.', 'danger')
        elif qtd < 0:
            flash('Quantidade não pode ser negativa.', 'danger')
        else:
            diff = qtd - l.qtd_total
            l.titulo = request.form.get('titulo','').strip()
            l.autores = request.form.get('autores','').strip()
            l.isbn = isbn
            l.categoria = request.form.get('categoria','').strip()
            l.editora = request.form.get('editora','').strip()
            l.ano = int(request.form.get('ano', l.ano))
            l.qtd_total = qtd
            l.qtd_disponivel = max(0, l.qtd_disponivel + diff)
            db.session.commit()
            flash('Livro atualizado!', 'success')
            return redirect(url_for('admin.livros'))
    return render_template('admin/form_livro.html', livro=l)

@admin_bp.route('/livros/<int:id>/excluir', methods=['POST'])
@login_required
@admin_required
def excluir_livro(id):
    l = Livro.query.get_or_404(id)
    ativos = [e for e in l.emprestimos if e.ativo]
    if ativos:
        flash('Não é possível excluir: há empréstimos ativos para este livro.', 'danger')
    else:
        db.session.delete(l)
        db.session.commit()
        flash('Livro excluído.', 'success')
    return redirect(url_for('admin.livros'))

# ── Empréstimos ───────────────────────────────────────────
@admin_bp.route('/emprestimos')
@login_required
@admin_required
def emprestimos():
    lista = Emprestimo.query.order_by(Emprestimo.data_emprestimo.desc()).all()
    usuarios = Usuario.query.filter(Usuario.perfil != 'admin', Usuario.ativo == True).order_by(Usuario.nome).all()
    livros = Livro.query.filter(Livro.qtd_disponivel > 0).order_by(Livro.titulo).all()
    return render_template('admin/emprestimos.html', emprestimos=lista, usuarios=usuarios, livros=livros)

@admin_bp.route('/emprestimos/novo', methods=['POST'])
@login_required
@admin_required
def novo_emprestimo():
    usuario_id = int(request.form.get('usuario_id', 0))
    livro_id = int(request.form.get('livro_id', 0))
    usuario = Usuario.query.get(usuario_id)
    livro = Livro.query.get(livro_id)
    if not usuario or not livro:
        flash('Usuário ou livro inválido.', 'danger')
    elif not usuario.pode_emprestar:
        flash(f'{usuario.nome} já atingiu o limite de {usuario.limite_emprestimos} empréstimos simultâneos.', 'danger')
    elif not livro.disponivel:
        flash('Sem exemplares disponíveis deste livro.', 'danger')
    else:
        prazo = datetime.utcnow() + timedelta(days=usuario.prazo_devolucao)
        emp = Emprestimo(usuario_id=usuario_id, livro_id=livro_id, data_prevista=prazo)
        livro.qtd_disponivel -= 1
        db.session.add(emp)
        db.session.commit()
        flash(f'Empréstimo registrado! Devolução prevista: {prazo.strftime("%d/%m/%Y")}.', 'success')
    return redirect(url_for('admin.emprestimos'))

@admin_bp.route('/emprestimos/<int:id>/devolver', methods=['POST'])
@login_required
@admin_required
def devolver(id):
    emp = Emprestimo.query.get_or_404(id)
    if emp.data_devolucao:
        flash('Este livro já foi devolvido.', 'warning')
    else:
        emp.data_devolucao = datetime.utcnow()
        emp.livro.qtd_disponivel += 1
        db.session.commit()
        flash('Devolução registrada com sucesso!', 'success')
    return redirect(url_for('admin.emprestimos'))

# ── Relatório ─────────────────────────────────────────────
@admin_bp.route('/relatorio')
@login_required
@admin_required
def relatorio():
    from sqlalchemy import func
    por_categoria = db.session.query(
        Livro.categoria, func.count(Livro.id).label('total')
    ).group_by(Livro.categoria).order_by(Livro.categoria).all()

    ativos = Emprestimo.query.filter(Emprestimo.data_devolucao == None).count()

    agora = datetime.utcnow()
    atrasados = Emprestimo.query.filter(
        Emprestimo.data_devolucao == None,
        Emprestimo.data_prevista < agora
    ).all()

    return render_template('admin/relatorio.html',
        por_categoria=por_categoria,
        ativos=ativos,
        atrasados=atrasados
    )

# ── Sugestões ─────────────────────────────────────────────
@admin_bp.route('/sugestoes')
@login_required
@admin_required
def sugestoes():
    lista = Sugestao.query.order_by(Sugestao.criado_em.desc()).all()
    return render_template('admin/sugestoes.html', sugestoes=lista)

@admin_bp.route('/sugestoes/<int:id>/avaliar', methods=['POST'])
@login_required
@admin_required
def avaliar_sugestao(id):
    s = Sugestao.query.get_or_404(id)
    s.avaliado = True
    db.session.commit()
    flash('Sugestão marcada como avaliada.', 'success')
    return redirect(url_for('admin.sugestoes'))
