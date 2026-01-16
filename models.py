from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(50), default='user')  # 'admin' or 'user'
    salaries = db.relationship('Salary', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Salary(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(150), nullable=False)  # Employee name
    rate = db.Column(db.Float, nullable=False)  # Hourly rate
    hours = db.Column(db.Float, nullable=False)  # Hours worked
    overtime_pay = db.Column(db.Float, nullable=False)  # Overtime pay amount
    date = db.Column(db.Date, nullable=False)  # Date of salary entry
    total_salary = db.Column(db.Float, nullable=False)  # Calculated: (rate * hours) + overtime_pay
    created_at = db.Column(db.DateTime, default=datetime.utcnow)