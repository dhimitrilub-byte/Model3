from flask import render_template, url_for, flash, redirect, request, abort
from app import app, db, bcrypt
from forms import RegistrationForm, LoginForm, MaterialForm, AnnouncementForm
from models import User, Material, Announcement
from flask_login import login_user, current_user, logout_user, login_required
from functools import wraps

# Custom decorator for role-based access
def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role != role:
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route("/")
@app.route("/home")
@login_required
def home():
    if current_user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif current_user.role == 'pedagog':
        return redirect(url_for('pedagog_dashboard'))
    else:
        return redirect(url_for('student_dashboard'))

@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('home'))
        else:
            flash('Login i pasuksesshëm. Ju lutem kontrolloni email-in dhe fjalëkalimin.', 'danger')
    return render_template('login.html', title='Hyr', form=form)

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- ADMIN ROUTES ---
@app.route("/admin")
@login_required
@role_required('admin')
def admin_dashboard():
    users = User.query.all()
    return render_template('admin_dashboard.html', users=users)

@app.route("/admin/register", methods=['GET', 'POST'])
@login_required
@role_required('admin')
def register_user():
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(username=form.username.data, email=form.email.data, password=hashed_password, role=form.role.data)
        db.session.add(user)
        db.session.commit()
        flash(f'Llogaria u krijua për {form.username.data} me rolin {form.role.data}!', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('register.html', title='Regjistro Përdorues', form=form)

# --- PEDAGOG ROUTES ---
@app.route("/pedagog")
@login_required
@role_required('pedagog')
def pedagog_dashboard():
    materials = Material.query.filter_by(user_id=current_user.id).order_by(Material.date_posted.desc()).all()
    announcements = Announcement.query.filter_by(user_id=current_user.id).order_by(Announcement.date_posted.desc()).all()
    return render_template('pedagog_dashboard.html', materials=materials, announcements=announcements)

@app.route("/material/new", methods=['GET', 'POST'])
@login_required
@role_required('pedagog')
def new_material():
    form = MaterialForm()
    if form.validate_on_submit():
        material = Material(title=form.title.data, type=form.type.data, content=form.content.data, author=current_user)
        db.session.add(material)
        db.session.commit()
        flash('Materiali juaj u krijua!', 'success')
        return redirect(url_for('pedagog_dashboard'))
    return render_template('create_material.html', title='Krijo Material', form=form, legend='Krijo Material të Ri')

@app.route("/material/<int:material_id>/update", methods=['GET', 'POST'])
@login_required
@role_required('pedagog')
def update_material(material_id):
    material = Material.query.get_or_404(material_id)
    if material.author != current_user:
        abort(403)
    form = MaterialForm()
    if form.validate_on_submit():
        material.title = form.title.data
        material.type = form.type.data
        material.content = form.content.data
        db.session.commit()
        flash('Materiali u përditësua!', 'success')
        return redirect(url_for('pedagog_dashboard'))
    elif request.method == 'GET':
        form.title.data = material.title
        form.type.data = material.type
        form.content.data = material.content
    return render_template('create_material.html', title='Përditëso Material', form=form, legend='Përditëso Materialin')

@app.route("/material/<int:material_id>/delete", methods=['POST'])
@login_required
@role_required('pedagog')
def delete_material(material_id):
    material = Material.query.get_or_404(material_id)
    if material.author != current_user:
        abort(403)
    db.session.delete(material)
    db.session.commit()
    flash('Materiali u fshi!', 'success')
    return redirect(url_for('pedagog_dashboard'))

@app.route("/announcement/new", methods=['GET', 'POST'])
@login_required
@role_required('pedagog')
def new_announcement():
    form = AnnouncementForm()
    if form.validate_on_submit():
        announcement = Announcement(title=form.title.data, content=form.content.data, author=current_user)
        db.session.add(announcement)
        db.session.commit()
        flash('Njoftimi u krijua!', 'success')
        return redirect(url_for('pedagog_dashboard'))
    return render_template('create_announcement.html', title='Krijo Njoftim', form=form, legend='Krijo Njoftim')

# --- STUDENT ROUTES ---
@app.route("/student")
@login_required
@role_required('student')
def student_dashboard():
    materials = Material.query.order_by(Material.date_posted.desc()).all()
    announcements = Announcement.query.order_by(Announcement.date_posted.desc()).all()
    return render_template('student_dashboard.html', materials=materials, announcements=announcements)
