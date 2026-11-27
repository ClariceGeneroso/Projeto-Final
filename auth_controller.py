from flask import Blueprint, render_template, request, redirect, url_for, session, flash, make_response, current_app
from werkzeug.security import check_password_hash
from app.models.user_model import UserModel
from app.utils.auth_middleware import login_required

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('user_id'):
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = UserModel.get_by_username(username)
        if user and check_password_hash(user.password, password):
            session.clear()
            session['user_id'] = user.id
            session['username'] = user.username
            current_app.logger.info('Login realizado: %s', user.username)
            response = make_response(redirect(url_for('main.dashboard')))
            response.set_cookie('ultimo_usuario', user.username, max_age=30*24*60*60, httponly=True, samesite='Lax')
            flash('Login realizado com sucesso!', 'success')
            return response
        current_app.logger.warning('Falha de autenticação para usuário: %s', username)
        flash('Usuário ou senha incorretos.', 'danger')
    ultimo_usuario = request.cookies.get('ultimo_usuario', '')
    return render_template('login.html', ultimo_usuario=ultimo_usuario)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if session.get('user_id'):
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        nome=request.form.get('nome','').strip(); email=request.form.get('email','').strip()
        username=request.form.get('username','').strip(); password=request.form.get('password','')
        if not all((nome,email,username,password)):
            flash('Preencha todos os campos.', 'warning')
        elif len(nome)>100 or len(username)>40 or len(email)>120 or len(password)<4:
            flash('Confira os campos. A senha deve ter pelo menos 4 caracteres.', 'warning')
        elif UserModel.get_by_username(username):
            flash('Esse usuário já existe. Escolha outro.', 'danger')
        else:
            UserModel(nome=nome,email=email,username=username,password=password).inserir()
            current_app.logger.info('Novo usuário cadastrado: %s', username)
            flash('Conta criada! Entre com seu usuário e senha.', 'success')
            return redirect(url_for('auth.login'))
    return render_template('register.html')

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    nome=session.get('username','usuário')
    session.clear()
    current_app.logger.info('Logout realizado: %s', nome)
    flash('Você saiu da conta.', 'info')
    return redirect(url_for('auth.login'))
