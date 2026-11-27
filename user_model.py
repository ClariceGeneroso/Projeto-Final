from werkzeug.security import generate_password_hash
from app.database import ConexaoDB


class UserModel:
    def __init__(self, id=None, nome='', username=None, password=None, email=''):
        self.id, self.nome, self.username = id, nome or '', username
        self.password, self.email = password, email or ''

    def inserir(self):
        if not self.username or not self.password:
            raise ValueError('Usuário e senha são obrigatórios.')
        senha_hash = generate_password_hash(self.password)
        with ConexaoDB() as db:
            cur = db.execute('INSERT INTO users (nome,email,username,password) VALUES (?,?,?,?)',
                             (self.nome, self.email, self.username, senha_hash))
            self.id = cur.lastrowid
        return self.id

    @classmethod
    def get_by_username(cls, username):
        with ConexaoDB() as db:
            row = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        return cls(id=row['id'], nome=row['nome'], email=row['email'], username=row['username'], password=row['password']) if row else None

    @classmethod
    def buscar_por_id(cls, user_id):
        with ConexaoDB() as db:
            row = db.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
        return cls(id=row['id'], nome=row['nome'], email=row['email'], username=row['username'], password=row['password']) if row else None
