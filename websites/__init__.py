# This is my Initialization page, where we have to connect every thing ::

from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail


db = SQLAlchemy()
DB_NAME = 'database.sqlite3'
mail = Mail()

def create_database():
    db.create_all()


def create_app():
    app= Flask(__name__)
    app.config['SECRET_KEY']= '@SRahman '
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'


    db.init_app(app)
    mail.init_app(app)

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template('404.html')

    login_manager= LoginManager()
    login_manager.init_app(app)
    login_manager.login_view= 'auth.login'

    app.config['MAIL_SERVER']  = 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = 'admin@gmail.com'
    app.config['MAIL_PASSWORD'] = '123456'


    @login_manager.user_loader
    def load_user(id):
        return Customer.query.get(id)


    from .views import views 
    from .auth import auth
    from .admin import admin
    from .models import Customer, Cart, Product,Order

    app.register_blueprint(views, url_prefix='/') #localhost:5000/about-us 
    app.register_blueprint(auth,  url_prefix='/') #localhost:5000/auth/changed-password
    app.register_blueprint(admin, url_prefix='/')

    # with app.app_context():
    #     create_database()

    
    return app
