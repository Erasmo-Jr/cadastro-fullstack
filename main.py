from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

import crud

app = FastAPI(
    title="API de Cadastro",
    description="CRUD de pessoas (nome e altura) feito com FastAPI e PostgreSQL/SQLite.",
)

crud.criar_banco()  # garante que a tabela existe quando a API sobe


# ---------- Modelos ----------

class PessoaEntrada(BaseModel):
    """Dados que o cliente envia para cadastrar ou atualizar uma pessoa."""

    model_config = ConfigDict(str_strip_whitespace=True)  # tira espaços das pontas do texto

    nome: str = Field(min_length=1, examples=["Erasmo"])         # obrigatório, não pode ficar vazio
    altura: float = Field(gt=0.30, le=3.0, examples=[1.74])      # maior que 0,30 e até 3,0 m


class PessoaSaida(BaseModel):
    """Dados que a API devolve: os mesmos da entrada, mais o código gerado pelo banco."""

    cod: int
    nome: str
    altura: float


class Erro(BaseModel):
    """Formato das respostas de erro como o 404."""

    detail: str


# Documenta o 404 no Swagger (sem isso ele aparece como "Undocumented")
RESPOSTA_404 = {404: {"model": Erro, "description": "Pessoa não encontrada"}}


# ---------- Rotas ----------

@app.get("/", tags=["Status"], summary="Verificar se a API está no ar")
def raiz():
    return {"mensagem": "API de cadastro funcionando"}


@app.post(
    "/pessoas",
    status_code=201,
    response_model=PessoaSaida,
    tags=["Pessoas"],
    summary="Cadastrar uma pessoa",
)
def cadastrar(pessoa: PessoaEntrada):
    """Cria uma pessoa nova e devolve os dados com o código gerado."""
    return crud.cadastrar_pessoa(pessoa.nome, pessoa.altura)


@app.get(
    "/pessoas",
    response_model=list[PessoaSaida],
    tags=["Pessoas"],
    summary="Listar todas as pessoas",
)
def listar():
    """Devolve todas as pessoas cadastradas, em ordem alfabética."""
    return crud.listar_pessoas()


# Esta rota precisa vir ANTES de "/pessoas/{cod}", senão "busca" seria lido como um código
@app.get(
    "/pessoas/busca",
    response_model=list[PessoaSaida],
    tags=["Pessoas"],
    summary="Buscar pessoas pelo nome",
)
def buscar_por_nome(nome: str):
    """Devolve quem tem o texto informado em qualquer parte do nome."""
    return crud.buscar_por_nome(nome)


@app.get(
    "/pessoas/{cod}",
    response_model=PessoaSaida,
    responses=RESPOSTA_404,
    tags=["Pessoas"],
    summary="Obter uma pessoa pelo código",
)
def obter(cod: int):
    pessoa = crud.buscar_pessoa(cod)
    if pessoa is None:
        raise HTTPException(status_code=404, detail=f"Pessoa com código {cod} não encontrada")
    return pessoa


@app.put(
    "/pessoas/{cod}",
    response_model=PessoaSaida,
    responses=RESPOSTA_404,
    tags=["Pessoas"],
    summary="Atualizar uma pessoa",
)
def atualizar(cod: int, pessoa: PessoaEntrada):
    """Troca o nome e a altura da pessoa que tem o código informado."""
    if not crud.atualizar_pessoa(cod, pessoa.nome, pessoa.altura):
        raise HTTPException(status_code=404, detail=f"Pessoa com código {cod} não encontrada")
    return {"cod": cod, "nome": pessoa.nome, "altura": pessoa.altura}


@app.delete(
    "/pessoas/{cod}",
    status_code=204,
    responses=RESPOSTA_404,
    tags=["Pessoas"],
    summary="Excluir uma pessoa",
)
def excluir(cod: int):
    if not crud.excluir_pessoa(cod):
        raise HTTPException(status_code=404, detail=f"Pessoa com código {cod} não encontrada")


# ---------- Tela web ----------

# Serve a pasta "static" em /app. Como a tela e a API saem do mesmo servidor,
# o navegador não precisa de nenhuma configuração extra (CORS) para chamar a API.
# Fica no fim do arquivo para não competir com as rotas acima.
app.mount(
    "/app",
    StaticFiles(directory=Path(__file__).parent / "static", html=True),
    name="tela",
)


# ---------- Execução direta ----------

# Permite rodar este arquivo com o botão verde (Run) do PyCharm, sem digitar comando.
if __name__ == "__main__":
    import threading
    import webbrowser

    import uvicorn

    # Abre a tela no navegador 1,5 s depois, tempo da API terminar de subir
    threading.Timer(1.5, webbrowser.open, args=["http://127.0.0.1:8000/app/"]).start()
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)