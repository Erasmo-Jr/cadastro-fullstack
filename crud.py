import sqlite3
from contextlib import contextmanager
from pathlib import Path

# O banco fica sempre na mesma pasta deste arquivo, não importa de onde o servidor seja iniciado
NOME_BANCO = Path(__file__).parent / "cadastro.db"


@contextmanager
def conexao():
    """Abre o banco, confirma as alterações (commit) se tudo der certo, desfaz (rollback)
    se acontecer um erro e SEMPRE fecha a conexão no final."""
    db = sqlite3.connect(NOME_BANCO)
    db.row_factory = sqlite3.Row  # permite acessar as colunas pelo nome (linha["nome"])
    try:
        with db:  # este "with" cuida do commit/rollback
            yield db
    finally:
        db.close()  # o "with" de cima não fecha a conexão, por isso fechamos aqui


def criar_banco() -> None:
    with conexao() as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS pessoas ("
            "cod INTEGER PRIMARY KEY AUTOINCREMENT, "
            "nome TEXT NOT NULL, "
            "altura REAL NOT NULL);"
        )


def cadastrar_pessoa(nome: str, altura: float) -> dict:
    with conexao() as db:
        cur = db.execute(
            "INSERT INTO pessoas (nome, altura) VALUES (?, ?)", (nome, altura)
        )
        return {"cod": cur.lastrowid, "nome": nome, "altura": altura}


def listar_pessoas() -> list[dict]:
    with conexao() as db:
        cur = db.execute("SELECT cod, nome, altura FROM pessoas ORDER BY nome")
        return [dict(linha) for linha in cur.fetchall()]


def buscar_pessoa(cod: int) -> dict | None:
    with conexao() as db:
        cur = db.execute("SELECT cod, nome, altura FROM pessoas WHERE cod = ?", (cod,))
        linha = cur.fetchone()
        return dict(linha) if linha else None


def buscar_por_nome(termo: str) -> list[dict]:
    with conexao() as db:
        cur = db.execute(
            "SELECT cod, nome, altura FROM pessoas WHERE nome LIKE ? ORDER BY nome",
            (f"%{termo}%",),
        )
        return [dict(linha) for linha in cur.fetchall()]


def atualizar_pessoa(cod: int, nome: str, altura: float) -> bool:
    with conexao() as db:
        cur = db.execute(
            "UPDATE pessoas SET nome = ?, altura = ? WHERE cod = ?",
            (nome, altura, cod),
        )
        return cur.rowcount > 0  # True se alguma linha foi alterada


def excluir_pessoa(cod: int) -> bool:
    with conexao() as db:
        cur = db.execute("DELETE FROM pessoas WHERE cod = ?", (cod,))
        return cur.rowcount > 0  # True se alguma linha foi apagada