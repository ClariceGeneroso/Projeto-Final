# Sistema de recomendações e avaliações de séries

Projeto Flask + SQLite em arquitetura MVC, com páginas HTML/Jinja2 na pasta `app/views`.

## Executar no Linux

Abra o terminal na pasta extraída `series-corrigido` (a mesma que contém `run.py`) e execute:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python init_db.py
python run.py
```

Acesse `http://127.0.0.1:5000/register` para criar uma conta.

O banco `meu_sistema.db` fica sempre na mesma pasta de `run.py`, mesmo se o terminal for aberto em outro diretório. O Flask também inicializa as tabelas automaticamente antes de atender às rotas, evitando `sqlite3.OperationalError: no such table: users` quando o banco ainda não existe.

## Conta inicial

- Usuário: `admin`
- Senha: `admin123`

A conta é criada somente se ainda não existir. Altere a senha após o primeiro acesso.

## Organização

- `app/database.py`: classe `ConexaoDB`, responsável pela conexão, `commit`, `rollback` e fechamento.
- `init_db.py`: único arquivo responsável pela criação/atualização das tabelas `users`, `series` e `avaliacoes`.
- `app/models/`: operações SQL e regras de acesso aos dados.
- `app/controllers/`: rotas de login, cadastro, séries e avaliações.
- `app/utils/`: autenticação e controle de sessão.
- `app/views/`: páginas HTML/Jinja2.

## Banco antigo

O inicializador tenta preservar usuários de versões anteriores que utilizavam `password_hash`. Faça uma cópia de segurança de `meu_sistema.db` antes de atualizar um banco que já contenha dados.

Projeto preparado para desenvolvimento local. Antes de publicar, configure uma `SECRET_KEY` própria e desative o modo debug.
