// Endereço base da API. Como a página é servida pelo próprio FastAPI, basta o caminho.
const API = "/pessoas";

// ---------- Elementos da página ----------
const formPessoa = document.getElementById("form-pessoa");
const campoNome = document.getElementById("nome");
const campoAltura = document.getElementById("altura");
const tituloForm = document.getElementById("titulo-form");
const botaoSalvar = document.getElementById("btn-salvar");
const botaoCancelar = document.getElementById("btn-cancelar");
const mensagem = document.getElementById("mensagem");

const formBusca = document.getElementById("form-busca");
const campoBusca = document.getElementById("busca");
const botaoLimpar = document.getElementById("btn-limpar");
const tabela = document.getElementById("tabela");
const aviso = document.getElementById("vazio");

// Guarda o código da pessoa que está sendo editada (null = cadastrando uma nova)
let codEmEdicao = null;

// ---------- Comunicação com a API ----------

// Mensagens em português para os erros de validação que a API devolve (status 422)
const MENSAGENS_422 = {
    string_too_short: "O nome é obrigatório.",
    greater_than: "A altura precisa ser maior que 0,30 m.",
    less_than_equal: "A altura precisa ser de no máximo 3,0 m.",
    float_parsing: "A altura precisa ser um número.",
    float_type: "A altura precisa ser um número.",
    missing: "Preencha todos os campos.",
};

async function lerErro(resposta) {
    try {
        const corpo = await resposta.json();
        if (typeof corpo.detail === "string") {
            return corpo.detail; // erros como o 404 vêm como texto
        }
        if (Array.isArray(corpo.detail)) {
            // erros de validação vêm como lista, um item para cada campo com problema
            return corpo.detail
                .map((erro) => MENSAGENS_422[erro.type] || erro.msg)
                .join(" ");
        }
    } catch {
        // a resposta não era JSON, cai na mensagem genérica abaixo
    }
    return `Erro ${resposta.status} ao falar com a API.`;
}

async function chamarApi(url, opcoes) {
    let resposta;
    try {
        resposta = await fetch(url, opcoes);
    } catch {
        throw new Error("Não consegui falar com a API. Ela está ligada?");
    }
    if (!resposta.ok) {
        throw new Error(await lerErro(resposta));
    }
    if (resposta.status === 204) {
        return null; // 204 = sucesso sem conteúdo (é o caso do DELETE)
    }
    return resposta.json();
}

// ---------- Mensagens e formatação ----------

function mostrarMensagem(texto, tipo) {
    mensagem.textContent = texto;
    mensagem.className = tipo || "";
}

function formatarAltura(altura) {
    return altura.toFixed(2).replace(".", ",") + " m";
}

// ---------- Listagem ----------

async function carregarPessoas() {
    const termo = campoBusca.value.trim();
    const url = termo ? `${API}/busca?nome=${encodeURIComponent(termo)}` : API;
    try {
        const pessoas = await chamarApi(url);
        desenharTabela(pessoas);
    } catch (erro) {
        mostrarMensagem(erro.message, "erro");
    }
}

function criarBotao(texto, classe, aoClicar) {
    const botao = document.createElement("button");
    botao.type = "button";
    botao.textContent = texto;
    botao.className = `pequeno ${classe}`;
    botao.addEventListener("click", aoClicar);
    return botao;
}

function desenharTabela(pessoas) {
    tabela.replaceChildren(); // esvazia a tabela antes de desenhar de novo
    aviso.hidden = pessoas.length > 0;

    for (const pessoa of pessoas) {
        const linha = document.createElement("tr");

        // textContent coloca o texto como texto puro, sem interpretar HTML.
        // Assim, um nome como "<script>" aparece escrito na tela e não executa nada.
        for (const valor of [pessoa.cod, pessoa.nome, formatarAltura(pessoa.altura)]) {
            const celula = document.createElement("td");
            celula.textContent = valor;
            linha.appendChild(celula);
        }

        const celulaAcoes = document.createElement("td");
        const grupo = document.createElement("div");
        grupo.className = "acoes";
        grupo.appendChild(criarBotao("Editar", "secundario", () => iniciarEdicao(pessoa)));
        grupo.appendChild(criarBotao("Excluir", "perigo", () => excluirPessoa(pessoa)));
        celulaAcoes.appendChild(grupo);
        linha.appendChild(celulaAcoes);

        tabela.appendChild(linha);
    }
}

// ---------- Cadastro e edição ----------

function limparFormulario() {
    codEmEdicao = null;
    formPessoa.reset();
    tituloForm.textContent = "Nova pessoa";
    botaoSalvar.textContent = "Cadastrar";
    botaoCancelar.hidden = true;
}

function iniciarEdicao(pessoa) {
    codEmEdicao = pessoa.cod;
    campoNome.value = pessoa.nome;
    campoAltura.value = String(pessoa.altura).replace(".", ",");
    tituloForm.textContent = `Editando o código ${pessoa.cod}`;
    botaoSalvar.textContent = "Salvar alterações";
    botaoCancelar.hidden = false;
    mostrarMensagem("");
    campoNome.focus();
}

async function salvarPessoa(evento) {
    evento.preventDefault(); // impede o navegador de recarregar a página ao enviar o formulário

    // Aceita vírgula ou ponto, como no ex019
    const altura = Number(campoAltura.value.trim().replace(",", "."));
    const dados = { nome: campoNome.value, altura: altura };

    const editando = codEmEdicao !== null;
    const url = editando ? `${API}/${codEmEdicao}` : API;
    const metodo = editando ? "PUT" : "POST";

    try {
        const pessoa = await chamarApi(url, {
            method: metodo,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(dados),
        });
        mostrarMensagem(
            editando ? `${pessoa.nome} atualizado(a) com sucesso!` : `${pessoa.nome} cadastrado(a) com sucesso!`,
            "sucesso"
        );
        limparFormulario();
        await carregarPessoas();
    } catch (erro) {
        mostrarMensagem(erro.message, "erro");
    }
}

// ---------- Exclusão ----------

async function excluirPessoa(pessoa) {
    // O "tem certeza?" que no ex019 era o input("[S/N]") agora é a janela de confirmação
    if (!window.confirm(`Tem certeza que deseja excluir ${pessoa.nome}?`)) {
        return;
    }
    try {
        await chamarApi(`${API}/${pessoa.cod}`, { method: "DELETE" });
        mostrarMensagem(`${pessoa.nome} excluído(a).`, "sucesso");
        if (codEmEdicao === pessoa.cod) {
            limparFormulario();
        }
        await carregarPessoas();
    } catch (erro) {
        mostrarMensagem(erro.message, "erro");
    }
}

// ---------- Ligando tudo ----------

formPessoa.addEventListener("submit", salvarPessoa);
botaoCancelar.addEventListener("click", () => {
    limparFormulario();
    mostrarMensagem("");
});

formBusca.addEventListener("submit", (evento) => {
    evento.preventDefault();
    carregarPessoas();
});
botaoLimpar.addEventListener("click", () => {
    campoBusca.value = "";
    carregarPessoas();
});

carregarPessoas(); // ao abrir a página, já mostra a lista
