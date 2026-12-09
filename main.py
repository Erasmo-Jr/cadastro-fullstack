from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

import crud

app = FastAPI(title="API de Cadastro")

crud.criar_banco()  # garante que a tabela existe quando a API sobe


class PessoaEntrada(BaseModel):
    """Dados que o cliente precisa enviar para cadastrar ou atualizar uma pessoa."""

    model_config = ConfigDict(str_strip_whitespace=True)  # tira espaços das pontas do texto

    nome: str = Field(min_length=1)       # nome obrigatório, não pode ficar vazio
    altura: float = Field(gt=0.30, le=3.0)  # mesma regra do ex019: maior que 0,30 e até 3,0 m


@app.get("/")
def raiz():
    return {"mensagem": "API de cadastro funcionando"}


@app.post("/pessoas", status_code=201)
def cadastrar(pessoa: PessoaEntrada):
    return crud.cadastrar_pessoa(pessoa.nome, pessoa.altura)


@app.get("/pessoas")
def listar():
    return crud.listar_pessoas()


# Esta rota precisa vir ANTES de "/pessoas/{cod}", senão "busca" seria lido como um código
@app.get("/pessoas/busca")
def buscar_por_nome(nome: str):
    return crud.buscar_por_nome(nome)


@app.get("/pessoas/{cod}")
def obter(cod: int):
    pessoa = crud.buscar_pessoa(cod)
    if pessoa is None:
        raise HTTPException(status_code=404, detail=f"Pessoa com código {cod} não encontrada")
    return pessoa


@app.put("/pessoas/{cod}")
def atualizar(cod: int, pessoa: PessoaEntrada):
    if not crud.atualizar_pessoa(cod, pessoa.nome, pessoa.altura):
        raise HTTPException(status_code=404, detail=f"Pessoa com código {cod} não encontrada")
    return {"cod": cod, "nome": pessoa.nome, "altura": pessoa.altura}


@app.delete("/pessoas/{cod}", status_code=204)
def excluir(cod: int):
    if not crud.excluir_pessoa(cod):
        raise HTTPException(status_code=404, detail=f"Pessoa com código {cod} não encontrada")
