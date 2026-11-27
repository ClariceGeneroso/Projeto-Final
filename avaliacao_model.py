from app.database import ConexaoDB


class AvaliacaoModel:
    def __init__(self, id=None, usuario_id=None, serie_id=None, nota=0, comentario=''):
        self.id, self.usuario_id, self.serie_id = id, usuario_id, serie_id
        self.nota, self.comentario = nota, comentario

    def inserir(self):
        with ConexaoDB() as db:
            cur = db.execute('INSERT INTO avaliacoes (usuario_id,serie_id,nota,comentario) VALUES (?,?,?,?)',
                             (self.usuario_id, self.serie_id, float(self.nota), self.comentario))
            self.id = cur.lastrowid
        return self.id

    @staticmethod
    def listar_por_usuario(usuario_id):
        with ConexaoDB() as db:
            rows = db.execute("""SELECT a.*, s.titulo AS serie_titulo FROM avaliacoes a
                JOIN series s ON s.id=a.serie_id
                WHERE a.usuario_id=? ORDER BY a.id DESC""", (usuario_id,)).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def buscar_por_id(id, usuario_id):
        with ConexaoDB() as db:
            row = db.execute("""SELECT a.*, s.titulo AS serie_titulo FROM avaliacoes a
                JOIN series s ON s.id=a.serie_id WHERE a.id=? AND a.usuario_id=?""", (id, usuario_id)).fetchone()
        return dict(row) if row else None

    def atualizar(self):
        with ConexaoDB() as db:
            cur = db.execute('UPDATE avaliacoes SET serie_id=?, nota=?, comentario=? WHERE id=? AND usuario_id=?',
                             (self.serie_id, float(self.nota), self.comentario, self.id, self.usuario_id))
        return cur.rowcount > 0

    @staticmethod
    def excluir(id, usuario_id):
        with ConexaoDB() as db:
            cur = db.execute('DELETE FROM avaliacoes WHERE id=? AND usuario_id=?', (id, usuario_id))
        return cur.rowcount > 0
