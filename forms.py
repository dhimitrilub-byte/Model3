from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from models import User

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Fjalëkalimi', validators=[DataRequired()])
    remember = BooleanField('Më mbaj mend')
    submit = SubmitField('Hyr')

class RegistrationForm(FlaskForm):
    username = StringField('Përdoruesi', validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Fjalëkalimi', validators=[DataRequired(), Length(min=6)])
    role = SelectField('Roli', choices=[('student', 'Student'), ('pedagog', 'Pedagog')], validators=[DataRequired()])
    submit = SubmitField('Regjistro Përdoruesin')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Ky përdorues ekziston. Zgjidhni një tjetër.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Ky email ekziston. Zgjidhni një tjetër.')

class MaterialForm(FlaskForm):
    title = StringField('Titulli', validators=[DataRequired()])
    type = SelectField('Lloji', choices=[('leksion', 'Leksion'), ('seminar', 'Seminar'), ('detyre', 'Detyrë')], validators=[DataRequired()])
    content = TextAreaField('Përmbajtja', validators=[DataRequired()])
    submit = SubmitField('Ruaj Materialin')

class AnnouncementForm(FlaskForm):
    title = StringField('Titulli', validators=[DataRequired()])
    content = TextAreaField('Përmbajtja', validators=[DataRequired()])
    submit = SubmitField('Ruaj Njoftimin')
