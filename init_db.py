import os
import sys

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)
os.chdir(PROJECT_DIR)

from app.database import ConexaoDB
from app.models.user_model import UserModel


def inicializar_banco():
    """Cria as tabelas e adapta estruturas antigas sem apagar usuários."""
    with ConexaoDB() as db:
        tabela_users = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
        ).fetchone()

        if tabela_users:
            colunas = {linha['name'] for linha in db.execute('PRAGMA table_info(users)').fetchall()}
            # Migra password_hash para password, preservando os hashes existentes.
            if 'password_hash' in colunas and 'password' not in colunas:
                db.execute('ALTER TABLE users RENAME TO users_legacy')
                db.execute("""CREATE TABLE users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL DEFAULT '',
                    email TEXT NOT NULL DEFAULT '',
                    username TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL
                )""")
                db.execute("""INSERT INTO users (id, nome, email, username, password)
                    SELECT id, '', '', username, password_hash FROM users_legacy""")
                db.execute('DROP TABLE users_legacy')
            else:
                if 'nome' not in colunas:
                    db.execute("ALTER TABLE users ADD COLUMN nome TEXT NOT NULL DEFAULT ''")
                if 'email' not in colunas:
                    db.execute("ALTER TABLE users ADD COLUMN email TEXT NOT NULL DEFAULT ''")
                if 'password' not in colunas and 'password_hash' in colunas:
                    db.execute("ALTER TABLE users ADD COLUMN password TEXT NOT NULL DEFAULT ''")
                    db.execute("UPDATE users SET password = password_hash WHERE password = ''")
                elif 'password' not in colunas:
                    raise RuntimeError('A tabela users não possui password nem password_hash.')
        else:
            db.execute("""CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )""")

        # A tabela series é criada aqui e somente aqui.
        db.execute("""CREATE TABLE IF NOT EXISTS series (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            titulo TEXT NOT NULL,
            genero TEXT NOT NULL,
            temporadas INTEGER NOT NULL CHECK (temporadas >= 1),
            FOREIGN KEY (usuario_id) REFERENCES users(id) ON DELETE CASCADE
        )""")
        colunas_series = {linha['name'] for linha in db.execute('PRAGMA table_info(series)').fetchall()}
        if 'usuario_id' not in colunas_series:
            db.execute('ALTER TABLE series ADD COLUMN usuario_id INTEGER REFERENCES users(id) ON DELETE CASCADE')

        db.execute("""CREATE TABLE IF NOT EXISTS avaliacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            serie_id INTEGER NOT NULL,
            nota REAL NOT NULL CHECK (nota >= 0 AND nota <= 10),
            comentario TEXT NOT NULL,
            FOREIGN KEY (usuario_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (serie_id) REFERENCES series(id) ON DELETE CASCADE
        )""")

    # Conta inicial de acesso; só é criada se ainda não existir.
    admin = UserModel.get_by_username('admin')
    if admin is None:
        UserModel(
            nome='Administrador', email='admin@localhost',
            username='admin', password='admin123'
        ).inserir()
        admin = UserModel.get_by_username('admin')

    # Séries antigas sem proprietário passam para a conta inicial.
    with ConexaoDB() as db:
        db.execute('UPDATE series SET usuario_id = ? WHERE usuario_id IS NULL', (admin.id,))

    print('Banco de dados inicializado com sucesso!')


if __name__ == '__main__':
    inicializar_banco()
