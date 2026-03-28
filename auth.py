from flask import Blueprint, render_template, redirect, url_for, flash, request
from models import User
from extensions import db
from flask_login import login_user, logout_user, login_required
from sqlalchemy.exc import IntegrityError
import re

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        user = db.session.query(User).filter_by(username=username).first()
        if user and user.check_password(password):
            if user.role == role:
                login_user(user)
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard.index'))
            else:
                flash('Invalid role selected for this user.', 'danger')
        else:
            flash('Invalid username or password', 'danger')
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password')
        role = request.form.get('role')
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{3,19}', username):
            flash('Username must be 4-20 characters, start with a letter, and contain only letters, numbers, or underscore.', 'warning')
            return redirect(url_for('auth.register'))
        if db.session.query(User).filter_by(username=username).first():
            flash('Username already exists', 'warning')
            return redirect(url_for('auth.register'))
        if db.session.query(User).filter_by(email=email).first():
            flash('Email already registered', 'warning')
            return redirect(url_for('auth.register'))
        new_user = User(username=username, email=email, role=role)
        new_user.set_password(password)
        db.session.add(new_user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash('Username or email already exists', 'warning')
            return redirect(url_for('auth.register'))
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))
