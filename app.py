from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sekreti_im_shume_i_sigurte_123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///edusistem.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'
login_manager.login_message = "Ju lutem identifikohuni për të aksesuar këtë faqe."

from routes import *

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Krijo admin nese nuk ekziston
        from models import User
        if not User.query.filter_by(username='admin').first():
            hashed_password = bcrypt.generate_password_hash('admin123').decode('utf-8')
            admin = User(username='admin', email='admin@univ.edu', password=hashed_password, role='admin')
            db.session.add(admin)
            db.session.commit()
            print("Administratori u krijua: email: admin@univ.edu | pass: admin123")
    app.run(debug=True, port=5000)
