from app.database import ConexaoDB


class SerieModel:
    def __init__(self, id=None, usuario_id=None, titulo='', genero='', temporadas=1):
        self.id, self.usuario_id = id, usuario_id
        self.titulo, self.genero, self.temporadas = titulo, genero, temporadas

    def inserir(self):
        with ConexaoDB() as db:
            cur = db.execute('INSERT INTO series (usuario_id,titulo,genero,temporadas) VALUES (?,?,?,?)',
                             (self.usuario_id, self.titulo, self.genero, int(self.temporadas)))
            self.id = cur.lastrowid
        return self.id

    @staticmethod
    def listar_por_usuario(usuario_id):
        with ConexaoDB() as db:
            rows = db.execute('SELECT * FROM series WHERE usuario_id = ? ORDER BY titulo COLLATE NOCASE', (usuario_id,)).fetchall()
        return [SerieModel(**dict(row)) for row in rows]

    @staticmethod
    def buscar_por_id(id, usuario_id):
        with ConexaoDB() as db:
            row = db.execute('SELECT * FROM series WHERE id = ? AND usuario_id = ?', (id, usuario_id)).fetchone()
        return SerieModel(**dict(row)) if row else None

    def atualizar(self):
        with ConexaoDB() as db:
            cur = db.execute('UPDATE series SET titulo=?, genero=?, temporadas=? WHERE id=? AND usuario_id=?',
                             (self.titulo, self.genero, int(self.temporadas), self.id, self.usuario_id))
        return cur.rowcount > 0

    @staticmethod
    def excluir(id, usuario_id):
        with ConexaoDB() as db:
            cur = db.execute('DELETE FROM series WHERE id=? AND usuario_id=?', (id, usuario_id))
        return cur.rowcount > 0
