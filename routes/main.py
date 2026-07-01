from flask import Blueprint, render_template, request
from models import Livro

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    query = request.args.get('q', '').strip()
    categoria = request.args.get('categoria', '').strip()
    livros_q = Livro.query
    if query:
        livros_q = livros_q.filter(Livro.titulo.ilike(f'%{query}%'))
    if categoria:
        livros_q = livros_q.filter(Livro.categoria.ilike(f'%{categoria}%'))
    livros = livros_q.order_by(Livro.titulo).all()
    categorias = db.session.query(Livro.categoria).distinct().order_by(Livro.categoria).all()
    categorias = [c[0] for c in categorias]
    return render_template('index.html', livros=livros, categorias=categorias, query=query, categoria_sel=categoria)

@main_bp.route('/livro/<int:id>')
def detalhe_livro(id):
    livro = Livro.query.get_or_404(id)
    return render_template('detalhe_livro.html', livro=livro)

from models import db
