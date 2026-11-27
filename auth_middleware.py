from functools import wraps
from flask import session, redirect, url_for, flash, g, request
from app.models.user_model import UserModel


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if getattr(g, 'usuario', None) is None:
            flash('Faça login para continuar.', 'warning')
            return redirect(url_for('auth.login'))
        return view(*args, **kwargs)
    return wrapped


def init_auth_middleware(app):
    @app.before_request
    def carregar_usuario():
        g.usuario = None
        user_id = session.get('user_id')
        if user_id:
            g.usuario = UserModel.buscar_por_id(user_id)
            if g.usuario is None:
                session.clear()
                flash('Sua sessão expirou. Entre novamente.', 'warning')
                if request.endpoint not in ('auth.login', 'auth.register', 'static'):
                    return redirect(url_for('auth.login'))
