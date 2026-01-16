from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_migrate import Migrate
from models import db, User, Salary
from forms import LoginForm, RegisterForm, SalaryForm
from config import Config
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
migrate = Migrate(app, db)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()
    # Create default admin if not exists
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', role='admin')
        admin.set_password('adminpass')
        db.session.add(admin)
        db.session.commit()

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid username or password')
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already exists')
            return redirect(url_for('register'))
        user = User(username=form.username.data, role='user')
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        salaries = Salary.query.all()
        users = User.query.all()
        return render_template('dashboard.html', salaries=salaries, users=users, is_admin=True)
    else:
        salaries = Salary.query.filter_by(user_id=current_user.id).all()
        return render_template('dashboard.html', salaries=salaries, is_admin=False)

@app.route('/add_salary', methods=['GET', 'POST'])
@login_required
def add_salary():
    form = SalaryForm()
    if current_user.role == 'admin':
        form.user_id.choices = [(user.id, user.username) for user in User.query.all()]
    else:
        form.user_id.choices = [(current_user.id, current_user.username)]
        form.user_id.data = current_user.id  # Pre-select for users
    if form.validate_on_submit():
        total_salary = (form.rate.data * form.hours.data) + form.overtime_pay.data
        salary = Salary(
            user_id=form.user_id.data,
            name=form.name.data,
            rate=form.rate.data,
            hours=form.hours.data,
            overtime_pay=form.overtime_pay.data,
            date=form.date.data,
            total_salary=total_salary
        )
        db.session.add(salary)
        db.session.commit()
        flash('Salary entry added successfully!')
        return redirect(url_for('dashboard'))
    return render_template('add_salary.html', form=form, is_admin=(current_user.role == 'admin'))

@app.route('/edit_salary/<int:salary_id>', methods=['GET', 'POST'])
@login_required
def edit_salary(salary_id):
    salary = Salary.query.get_or_404(salary_id)
    if current_user.role != 'admin' and salary.user_id != current_user.id:
        flash('Access denied')
        return redirect(url_for('dashboard'))
    form = SalaryForm(obj=salary)
    if current_user.role == 'admin':
        form.user_id.choices = [(user.id, user.username) for user in User.query.all()]
    else:
        form.user_id.choices = [(current_user.id, current_user.username)]
        form.user_id.data = current_user.id  # Lock to current user for non-admins
    if form.validate_on_submit():
        salary.user_id = form.user_id.data
        salary.name = form.name.data
        salary.rate = form.rate.data
        salary.hours = form.hours.data
        salary.overtime_pay = form.overtime_pay.data
        salary.date = form.date.data
        salary.total_salary = (form.rate.data * form.hours.data) + form.overtime_pay.data
        db.session.commit()
        flash('Salary entry updated successfully!')
        return redirect(url_for('dashboard'))
    return render_template('edit_salary.html', form=form, salary=salary, is_admin=(current_user.role == 'admin'))

@app.route('/delete_salary/<int:salary_id>')
@login_required
def delete_salary(salary_id):
    salary = Salary.query.get_or_404(salary_id)
    if current_user.role != 'admin' and salary.user_id != current_user.id:
        flash('Access denied')
        return redirect(url_for('dashboard'))
    db.session.delete(salary)
    db.session.commit()
    flash('Salary entry deleted successfully!')
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)