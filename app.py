import os
from flask import Flask
from flask_login import LoginManager
from models import db, Usuario
from routes.auth import auth_bp
from routes.main import main_bp
from routes.admin import admin_bp
from routes.user import user_bp

# Dados de conexão com o MariaDB/MySQL (ajuste conforme sua instalação)
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_PORT = os.environ.get('DB_PORT', '3306')
DB_NAME = os.environ.get('DB_NAME', 'bibliotech')

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'bibliotech-secret-2024'
    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Faça login para acessar esta página.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(user_bp)

    with app.app_context():
        db.create_all()
        seed_admin()

    return app

def seed_admin():
    if not Usuario.query.filter_by(perfil='admin').first():
        admin = Usuario(nome='Bibliotecário', email='admin@biblioteca.com', perfil='admin')
        admin.set_senha('admin123')
        db.session.add(admin)
        db.session.commit()
        print('Admin criado: admin@biblioteca.com / admin123')

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
