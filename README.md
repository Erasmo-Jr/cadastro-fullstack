# Cadastro Fullstack

API REST de cadastro de pessoas (nome e altura) feita com **FastAPI**, com **PostgreSQL** (via `DATABASE_URL`) ou **SQLite** local, com uma tela web em HTML, CSS e JavaScript que consome a própria API.

O projeto nasceu de um exercício de CRUD feito no terminal com `sqlite3` e foi evoluindo para uma aplicação full stack: o banco de dados e as regras ficaram na API, e o menu de terminal virou uma página no navegador.

## Prints

![Tela de cadastro de pessoas](docs/tela.png)

![Documentação interativa da API (Swagger)](docs/swagger.png)

## Funcionalidades

- Cadastrar, listar, buscar por nome, atualizar e excluir pessoas (CRUD completo).
- Validação dos dados na API: o nome é obrigatório e a altura precisa ser maior que 0,30 m e no máximo 3,0 m.
- Mensagens de erro em português na tela.
- A altura pode ser digitada com vírgula ou ponto (`1,74` ou `1.74`).
- Documentação da API gerada automaticamente em `/docs`.

## Tecnologias

- **Python** e **FastAPI** (API e validação com Pydantic)
- **PostgreSQL** com `psycopg` quando `DATABASE_URL` está definida; **SQLite** local como modo simples sem configuração
- **HTML, CSS e JavaScript** puro, sem frameworks, usando `fetch` para falar com a API
- **Uvicorn** como servidor

## Como funciona

O código é dividido em camadas, cada uma com uma responsabilidade:

| Arquivo | O que faz |
|---|---|
| `crud.py` | Acesso ao banco de dados: funções que recebem dados e devolvem resultados, sem `input()` nem `print()` |
| `main.py` | Rotas da API, validação dos dados (Pydantic) e respostas de erro |
| `static/` | Tela web: `index.html` (estrutura), `style.css` (aparência) e `app.js` (comunicação com a API) |

A tela é servida pelo próprio FastAPI em `/app/`, então não precisa de configuração extra para o navegador chamar a API.

## Endpoints

| Método | Rota | Descrição | Respostas |
|---|---|---|---|
| `GET` | `/` | Verifica se a API está no ar | 200 |
| `GET` | `/pessoas` | Lista todas as pessoas, em ordem alfabética | 200 |
| `GET` | `/pessoas/busca?nome=...` | Busca pessoas pelo nome (parte do nome) | 200 |
| `GET` | `/pessoas/{cod}` | Obtém uma pessoa pelo código | 200, 404 |
| `POST` | `/pessoas` | Cadastra uma pessoa | 201, 422 |
| `PUT` | `/pessoas/{cod}` | Atualiza nome e altura | 200, 404, 422 |
| `DELETE` | `/pessoas/{cod}` | Exclui uma pessoa | 204, 404 |

Exemplo de corpo para `POST` e `PUT`:

```json
{
  "nome": "Erasmo",
  "altura": 1.74
}
```

## Como executar

Você precisa do **Python 3.12 ou mais novo**.

```bash
# 1. Clonar o repositório
git clone https://github.com/Erasmo-Jr/cadastro-fullstack.git
cd cadastro-fullstack

# 2. Criar e ativar o ambiente virtual (Windows, PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# No Linux ou macOS, o comando de ativar é:
# source .venv/bin/activate

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Iniciar a API
python main.py
```

O `python main.py` liga o servidor e abre a tela no navegador. Se preferir abrir só o servidor, use `fastapi dev main.py` e acesse:

- Tela web: <http://127.0.0.1:8000/app/>
- Documentação da API: <http://127.0.0.1:8000/docs>

No Windows, também dá para dar um clique duplo no `iniciar.bat`, que ativa o ambiente, liga a API e abre a tela.

Sem nenhuma configuração, o arquivo `cadastro.db` (SQLite) é criado automaticamente na primeira execução e não vai para o repositório.

Para usar **PostgreSQL**, crie um banco chamado `cadastro`, instale as dependências e defina a variável `DATABASE_URL` antes de iniciar (veja `.env.example`):

```powershell
$env:DATABASE_URL = "postgresql://usuario:senha@localhost:5432/cadastro"
python main.py
```

A senha fica só na sua máquina, nunca no repositório. A tabela `pessoas` é criada automaticamente na primeira execução nos dois bancos.

## Estrutura do projeto

```
cadastro-fullstack/
├── main.py            # rotas e validação (FastAPI)
├── crud.py            # acesso ao banco (PostgreSQL ou SQLite)
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── docs/              # prints usados neste README
├── requirements.txt
├── iniciar.bat        # atalho para iniciar no Windows
└── README.md
```

## O que pratiquei neste projeto

- Construção de uma API REST com os métodos HTTP e códigos de status corretos (201, 204, 404, 422).
- Validação de dados na entrada com modelos Pydantic, e modelos separados para entrada e saída.
- Separação entre a camada de dados e a camada de API.
- Consultas SQL parametrizadas, que evitam injeção de SQL.
- Mesmo código de acesso rodando em SQLite e PostgreSQL, trocando só pela variável `DATABASE_URL`.
- Consumo de API com `fetch` e `async/await`, tratamento de erros e atualização da tela sem recarregar a página.
- Renderização segura no navegador (`textContent` em vez de `innerHTML`), evitando XSS.
- Versionamento com Git e GitHub e recriação do ambiente em outra máquina com `requirements.txt`.

## Próximos passos

- Publicar com PostgreSQL gerenciado e variáveis de ambiente.
- Adicionar testes automatizados.
- Publicar a aplicação online.

## Autor

**Erasmo Junior**

- GitHub: [Erasmo-Jr](https://github.com/Erasmo-Jr)
- LinkedIn: [erasmo-junior](https://www.linkedin.com/in/erasmo-junior-b1936a264/)