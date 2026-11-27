from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort, current_app
from app.models.serie_model import SerieModel
from app.models.avaliacao_model import AvaliacaoModel
from app.utils.auth_middleware import login_required

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
@main_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', series=SerieModel.listar_por_usuario(g_usuario_id()),
                           avaliacoes=AvaliacaoModel.listar_por_usuario(g_usuario_id()))

def g_usuario_id():
    from flask import g
    return g.usuario.id

@main_bp.route('/series/nova', methods=['GET','POST'])
@login_required
def cadastrar_serie():
    if request.method=='POST':
        titulo=request.form.get('titulo','').strip(); genero=request.form.get('genero','').strip()
        try: temporadas=int(request.form.get('temporadas',''))
        except ValueError: temporadas=0
        if not titulo or not genero or len(titulo)>120 or len(genero)>60 or temporadas<1 or temporadas>100:
            flash('Informe título, gênero e temporadas válidos.', 'warning')
        else:
            from flask import g
            SerieModel(usuario_id=g.usuario.id,titulo=titulo,genero=genero,temporadas=temporadas).inserir()
            current_app.logger.info('Série cadastrada pelo usuário %s', g.usuario.username)
            flash('Série cadastrada com sucesso!', 'success')
            return redirect(url_for('main.dashboard'))
    return render_template('register_serie.html')

@main_bp.route('/series/editar/<int:id>', methods=['GET','POST'])
@login_required
def editar_serie(id):
    from flask import g
    serie=SerieModel.buscar_por_id(id,g.usuario.id)
    if not serie: abort(404)
    if request.method=='POST':
        titulo=request.form.get('titulo','').strip(); genero=request.form.get('genero','').strip()
        try: temporadas=int(request.form.get('temporadas',''))
        except ValueError: temporadas=0
        if not titulo or not genero or len(titulo)>120 or len(genero)>60 or temporadas<1 or temporadas>100:
            flash('Confira os dados da série.', 'warning')
        else:
            serie.titulo=titulo; serie.genero=genero; serie.temporadas=temporadas; serie.atualizar()
            current_app.logger.info('Série %s atualizada pelo usuário %s', id, g.usuario.username)
            flash('Série atualizada com sucesso!', 'success')
            return redirect(url_for('main.dashboard'))
    return render_template('edit_serie.html',serie=serie)

@main_bp.route('/series/remover/<int:id>',methods=['POST'])
@login_required
def remover_serie(id):
    from flask import g
    if SerieModel.excluir(id,g.usuario.id):
        current_app.logger.info('Série %s removida pelo usuário %s',id,g.usuario.username)
        flash('Série removida com sucesso.','success')
    else: flash('Série não encontrada.','warning')
    return redirect(url_for('main.dashboard'))

@main_bp.route('/avaliacoes/nova',methods=['GET','POST'])
@login_required
def cadastrar_avaliacao():
    from flask import g
    series=SerieModel.listar_por_usuario(g.usuario.id)
    if not series:
        flash('Cadastre uma série antes de avaliá-la.','warning')
        return redirect(url_for('main.cadastrar_serie'))
    if request.method=='POST':
        try: serie_id=int(request.form.get('serie_id','')); nota=float(request.form.get('nota',''))
        except ValueError: serie_id=0; nota=-1
        comentario=request.form.get('comentario','').strip()
        if not any(s.id==serie_id for s in series) or not 0<=nota<=10 or not comentario or len(comentario)>1000:
            flash('Informe uma série, nota entre 0 e 10 e comentário válido.','warning')
        else:
            AvaliacaoModel(usuario_id=g.usuario.id,serie_id=serie_id,nota=nota,comentario=comentario).inserir()
            current_app.logger.info('Avaliação cadastrada pelo usuário %s',g.usuario.username)
            flash('Avaliação cadastrada com sucesso!','success')
            return redirect(url_for('main.dashboard'))
    return render_template('avaliacao_form.html',series=series,avaliacao=None)

@main_bp.route('/avaliacoes/editar/<int:id>',methods=['GET','POST'])
@login_required
def editar_avaliacao(id):
    from flask import g
    avaliacao=AvaliacaoModel.buscar_por_id(id,g.usuario.id)
    if not avaliacao: abort(404)
    series=SerieModel.listar_por_usuario(g.usuario.id)
    if request.method=='POST':
        try: serie_id=int(request.form.get('serie_id','')); nota=float(request.form.get('nota',''))
        except ValueError: serie_id=0; nota=-1
        comentario=request.form.get('comentario','').strip()
        if not any(s.id==serie_id for s in series) or not 0<=nota<=10 or not comentario or len(comentario)>1000:
            flash('Confira os dados da avaliação.','warning')
        else:
            obj=AvaliacaoModel(id=id,usuario_id=g.usuario.id,serie_id=serie_id,nota=nota,comentario=comentario)
            obj.atualizar(); current_app.logger.info('Avaliação %s atualizada',id)
            flash('Avaliação atualizada com sucesso!','success')
            return redirect(url_for('main.dashboard'))
    return render_template('avaliacao_form.html',series=series,avaliacao=avaliacao)

@main_bp.route('/avaliacoes/remover/<int:id>',methods=['POST'])
@login_required
def remover_avaliacao(id):
    from flask import g
    if AvaliacaoModel.excluir(id,g.usuario.id):
        current_app.logger.info('Avaliação %s removida pelo usuário %s',id,g.usuario.username)
        flash('Avaliação removida com sucesso.','success')
    else: flash('Avaliação não encontrada.','warning')
    return redirect(url_for('main.dashboard'))
