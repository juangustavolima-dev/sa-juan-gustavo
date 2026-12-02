
// ---------- DADOS ----------
var TAXA_ENTREGA = 5;
var CARDAPIO = [];
var pedido = {};

var ICONES = {
    "Hambúrgueres": "🍔",
    "Bebidas": "🥤",
    "Sobremesas": "🍨"
};

function formatar(valor) {
    return "R$ " + Number(valor).toFixed(2).replace(".", ",");
}


// ---------- CARREGAR CARDÁPIO DO BANCO ----------
async function mostrarCardapio() {
    var area = document.getElementById("cardapio");
    area.innerHTML = "";

    try {
        var resposta = await fetch("/api/produtos");

        if (!resposta.ok) {
            throw new Error("Erro ao buscar produtos");
        }

        CARDAPIO = await resposta.json();

        var categorias = {};

        CARDAPIO.forEach(function(item) {
            if (!categorias[item.categoria]) {
                categorias[item.categoria] = [];
            }

            categorias[item.categoria].push(item);
        });

        Object.keys(categorias).forEach(function(titulo) {
            var secao = document.createElement("section");
            secao.className = "categoria";
            secao.innerHTML = "<h2>" + titulo + "</h2>";

            var grade = document.createElement("div");
            grade.className = "produtos";

            categorias[titulo].forEach(function(item) {
                var cartao = document.createElement("div");
                cartao.className = "produto";

                cartao.innerHTML =
                    '<div class="icone">' +
                    (ICONES[titulo] || "🍽️") +
                    '</div>' +
                    '<div class="nome">' + item.nome + '</div>' +
                    '<div class="preco">' +
                    formatar(item.preco) +
                    '</div>';

                var botao = document.createElement("button");
                botao.className = "btn-adicionar";
                botao.textContent = "Adicionar";

                botao.onclick = function() {
                    adicionar(item.id, item.nome, item.preco);
                };

                cartao.appendChild(botao);
                grade.appendChild(cartao);
            });

            secao.appendChild(grade);
            area.appendChild(secao);
        });

    } catch (erro) {
        area.innerHTML = "<p>Erro ao carregar o cardápio.</p>";
        console.error(erro);
    }
}


// ---------- ADICIONAR PRODUTO ----------
function adicionar(id, nome, preco) {
    if (!pedido[nome]) {
        pedido[nome] = {
            id: id,
            preco: preco,
            qtd: 0
        };
    }

    pedido[nome].qtd++;

    atualizarPedido();
}


// ---------- REMOVER PRODUTO ----------
function remover(nome) {
    if (!pedido[nome]) return;

    pedido[nome].qtd--;

    if (pedido[nome].qtd <= 0) {
        delete pedido[nome];
    }

    atualizarPedido();
}


// ---------- ATUALIZAR PEDIDO ----------
function atualizarPedido() {
    var lista = document.getElementById("listaPedido");
    var nomes = Object.keys(pedido);
    var subtotal = 0;

    lista.innerHTML = "";

    if (nomes.length === 0) {
        lista.innerHTML =
            '<p class="vazio">Nenhum item adicionado ainda.</p>';
    }

    nomes.forEach(function(nome) {
        var item = pedido[nome];

        subtotal += item.preco * item.qtd;

        var linha = document.createElement("div");
        linha.className = "linha";

        linha.innerHTML =
            "<span>" + nome + "</span>" +
            '<span class="qtd">' +
            '<button type="button">−</button>' +
            "<span>" + item.qtd + "</span>" +
            '<button type="button">+</button>' +
            "</span>" +
            '<span class="valor">' +
            formatar(item.preco * item.qtd) +
            "</span>";

        var botoes = linha.querySelectorAll("button");

        botoes[0].onclick = function() {
            remover(nome);
        };

        botoes[1].onclick = function() {
            adicionar(item.id, nome, item.preco);
        };

        lista.appendChild(linha);
    });

    var entrega = nomes.length > 0 ? TAXA_ENTREGA : 0;

    document.getElementById("subtotal").textContent =
        formatar(subtotal);

    document.getElementById("entrega").textContent =
        formatar(entrega);

    document.getElementById("total").textContent =
        formatar(subtotal + entrega);
}


// ---------- FINALIZAR PEDIDO ----------
document.getElementById("formPedido").onsubmit = async function(evento) {
    evento.preventDefault();

    var cliente = document.getElementById("cliente").value.trim();
    var endereco = document.getElementById("endereco").value.trim();
    var erro = document.getElementById("erro");

    var nomes = Object.keys(pedido);

    if (nomes.length === 0) {
        erro.textContent = "Adicione pelo menos um item ao pedido.";
        return;
    }

    if (cliente === "" || endereco === "") {
        erro.textContent = "Preencha seu nome e seu endereço.";
        return;
    }

    erro.textContent = "";

    var itens = nomes.map(function(nome) {
        return {
            id: pedido[nome].id,
            qtd: pedido[nome].qtd
        };
    });

    try {
        var resposta = await fetch("/api/pedido", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                cliente: cliente,
                endereco: endereco,
                itens: itens
            })
        });

        var resultado = await resposta.json();

        if (!resposta.ok) {
            erro.textContent = resultado.erro;
            return;
        }

        var itensHtml = "";

        nomes.forEach(function(nome) {
            var item = pedido[nome];

            itensHtml +=
                "<li>" + item.qtd + "x " + nome +
                " - " + formatar(item.preco * item.qtd) +
                "</li>";
        });

        document.getElementById("areaPedido").innerHTML =
            '<div class="confirmacao">' +
            '<div class="check">✅</div>' +
            '<h2>Pedido recebido, obrigado!</h2>' +
            '<p><strong>' + cliente + '</strong><br>' +
            endereco + '</p>' +
            '<p>Pedido número: ' + resultado.pedido_id + '</p>' +
            '<ul>' + itensHtml + '</ul>' +
            '<p>Subtotal: ' + formatar(resultado.subtotal) +
            '<br>Entrega: ' + formatar(resultado.entrega) +
            '</p>' +
            '<p class="total-final">Total: ' +
            formatar(resultado.total) + '</p>' +
            '<button class="btn-novo" onclick="location.reload()">' +
            'Fazer novo pedido</button>' +
            '</div>';

    } catch (erroEnvio) {
        erro.textContent =
            "Erro ao enviar o pedido. Tente novamente.";

        console.error(erroEnvio);
    }
};


// ---------- INICIAR ----------
mostrarCardapio();
atualizarPedido();
