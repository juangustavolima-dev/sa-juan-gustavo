# 🍔 Lanchonete Delivery — Sistema de Pedidos

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-servidor%20web-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-banco%20em%20arquivo-003B57?logo=sqlite&logoColor=white)
![Jinja2](https://img.shields.io/badge/Jinja2-templates-B41717)

> 🎓 Projeto de estudo: um site de **cardápio e pedidos de delivery** para uma lanchonete fictícia.
> ⚠️ **Use somente dados fictícios.** O sistema não tem login nem proteção para dados reais de clientes (veja a [seção 10](#10-limitações-conhecidas)).

---

## 📑 Sumário

1. [Descrição do projeto](#1-descrição-do-projeto)
2. [Dependências do projeto](#2-dependências-do-projeto)
3. [Criação do banco de dados](#3-procedimento-de-criação-do-banco-de-dados)
4. [Ordem de execução dos scripts SQL e do CRUD](#4-ordem-de-execução-dos-scripts-sql-e-do-crud)
5. [Configuração das variáveis de ambiente](#5-configuração-das-variáveis-de-ambiente)
6. [Inicialização do Flask](#6-comando-de-inicialização-do-flask)
7. [Guia do usuário](#7-guia-do-usuário-funcionalidades)
8. [Explicando o código](#8-explicando-o-código-arquivo-por-arquivo)
9. [Arquitetura e modelo de dados](#9-arquitetura-e-modelo-de-dados)
10. [Limitações conhecidas](#10-limitações-conhecidas)
11. [Testes e como validar](#11-testes-e-como-validar)

---

## 1. Descrição do projeto

É um site onde o cliente **escolhe lanches, bebidas e sobremesas**, monta o carrinho, informa **nome e endereço** e finaliza o pedido. Cada pedido fica salvo em um banco de dados, com os itens, os valores e a taxa de entrega.

A aplicação é feita em **Flask** (rotas e lógica) e usa **SQLite** como banco, acessado direto pelo módulo `sqlite3` do Python (sem ORM). **Não há nada para instalar no banco**: o arquivo `banco.db` é criado sozinho na primeira execução, já com 10 produtos de exemplo.

### Estrutura de diretórios

```text
projeto/
├── app.py                # ARQUIVO PRINCIPAL: banco, rotas e regras do pedido
├── crud.py               # Funções de cadastro/edição de produtos (uso separado)
├── banco.db              # Criado automaticamente na 1ª execução
├── README.md             # Este arquivo
├── templates/
│   └── index.html        # Página única (Jinja2)
└── static/
    ├── style.css         # Visual da página
    └── script.js         # Versão antiga em JavaScript (NÃO é carregada hoje)
```

| Arquivo / pasta | Descrição |
|---|---|
| `app.py` | Cria o banco e as tabelas, e define as 4 rotas: ver o cardápio, adicionar ao carrinho, alterar quantidade e finalizar. |
| `crud.py` | Funções para cadastrar, listar, atualizar e excluir produtos no banco. O nome do arquivo pode ser outro; usei `crud.py` como exemplo. |
| `templates/index.html` | A única página do site: cardápio, carrinho e tela de confirmação. |
| `static/style.css` | Cores, layout e responsividade. |
| `static/script.js` | Código de uma versão anterior (tudo no navegador). **Hoje não é usado.** |
| `banco.db` | Banco **realmente usado** pelo app. |

### Regras que o próprio sistema aplica

- **Entrega:** taxa fixa de **R$ 5,00**, cobrada só quando há itens no carrinho.
- **Preço sempre do banco:** ao finalizar, o sistema consulta o preço de cada produto de novo; o cliente não consegue alterar valores pelo navegador.
- **Pedido tudo ou nada:** o pedido e os itens são gravados numa transação; se algo falhar, nada fica salvo pela metade.
- **Histórico de preço:** o preço de cada item é guardado junto ao pedido, então mudar o preço do produto depois não altera pedidos antigos.
- **Campos obrigatórios:** nome e endereço, e pelo menos um item no carrinho.

---

## 2. Dependências do projeto

- **Python** 3.8 ou superior *(a versão mínima exata não foi verificada)*
- **SQLite**: já vem junto com o Python, nada para instalar
- **Navegador atual**: o site **não depende de internet** (não usa CDN; o CSS é local)
- **Porta 5000** livre no computador
- **Biblioteca Python:** apenas o **Flask**

O projeto não tem `requirements.txt`. Se quiser criar um, ele pode ter só uma linha:

```text
Flask
```

### Ambiente virtual e instalação

**Windows (PowerShell)**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install flask
```

**Windows (CMD)**

```bat
python -m venv venv
venv\Scripts\activate.bat
pip install flask
```

**Linux / macOS**

```bash
python3 -m venv venv
source venv/bin/activate
pip install flask
```

> 💡 Se o PowerShell reclamar de "execução de scripts desabilitada", use o CMD.
> ⚠️ Nunca copie a pasta do ambiente virtual de um computador para outro: cada pessoa deve criar o seu.

---

## 3. Procedimento de criação do banco de dados

### ✅ Não é preciso criar o banco manualmente

Ao iniciar o sistema pela primeira vez (`python app.py`), o código:

1. cria o arquivo **`banco.db`** na pasta de onde você rodou o comando;
2. cria as 3 tabelas: `produtos`, `pedidos` e `itens_pedido`;
3. insere **10 produtos de exemplo**, só se a tabela `produtos` estiver vazia.

| Categoria | Produto | Preço |
|---|---|---|
| Hambúrgueres | X-Burger | R$ 25,00 |
| Hambúrgueres | X-Salada | R$ 35,00 |
| Hambúrgueres | X-Bacon | R$ 25,00 |
| Hambúrgueres | X-Tudo | R$ 25,00 |
| Hambúrgueres | Duplo Burger | R$ 38,00 |
| Bebidas | Coca-Cola | R$ 12,00 |
| Bebidas | Guaraná | R$ 10,00 |
| Bebidas | Fanta | R$ 8,00 |
| Sobremesas | Pudim | R$ 7,00 |
| Sobremesas | Sorvete | R$ 4,00 |

### Como "zerar" os dados

Pare o servidor (`Ctrl + C`), apague o arquivo `banco.db` e inicie de novo. Ele será recriado com os 10 produtos e **sem pedidos**.

> ⚠️ O sistema não tem migrações. Se você mudar as tabelas no `app.py` (por exemplo, adicionar uma coluna), o banco já existente **não é atualizado**, porque o código usa `CREATE TABLE IF NOT EXISTS`. Apague o `banco.db` para recriá-lo (isso apaga os pedidos salvos).

> 📍 O caminho `banco.db` é relativo: o arquivo é criado na pasta **de onde você executa** o `python app.py`. Rode sempre a partir da raiz do projeto para não acabar com dois bancos diferentes.

---

## 4. Ordem de execução dos scripts SQL e do CRUD

### ✅ Para rodar o sistema, **não execute nenhum script SQL**

O projeto não tem arquivos `.sql`. As tabelas e os produtos iniciais são criados pela função `criar_tabelas()` do `app.py`.

### 📘 Gerenciar o cardápio com o `crud.py` (opcional)

O `crud.py` permite mexer nos produtos **por código**. Ordem recomendada:

1. Rode `python app.py` **uma vez** (cria o banco e as tabelas) e pare o servidor;
2. Use as funções do `crud.py` na **mesma pasta** do `banco.db`.

| Função | Operação | SQL usado |
|---|---|---|
| `cadastrar_produto(nome, categoria, preco, descricao)` | Create | `INSERT INTO produtos ...` |
| `listar_produtos()` | Read | `SELECT * FROM produtos` |
| `atualizar_produto(id, nome, categoria, preco, descricao)` | Update | `UPDATE produtos SET ... WHERE id = ?` |
| `excluir_produto(id)` | Delete | `DELETE FROM produtos WHERE id = ?` |

**Exemplo de uso**

```python
from crud import cadastrar_produto, listar_produtos, atualizar_produto, excluir_produto

cadastrar_produto("Pizza Calabresa", "Pizzas", 45.00, "Pizza média")

for p in listar_produtos():
    print(p)   # (id, nome, categoria, preco, descricao)

atualizar_produto(11, "Pizza Calabresa G", "Pizzas", 55.00, "Pizza grande")
excluir_produto(11)
```

Uma **categoria nova** (como "Pizzas") aparece sozinha na página, porque o site agrupa os produtos pela coluna `categoria`. Ela recebe o ícone 🍽️.

> ℹ️ O `app.py` **não importa** o `crud.py`. Os dois só se encontram no arquivo `banco.db`.

### Consultando os pedidos (SQL opcional)

Não existe tela para ver os pedidos; eles ficam no banco. Use o [DB Browser for SQLite](https://sqlitebrowser.org/) ou o terminal (`sqlite3 banco.db`):

```sql
-- Últimos pedidos
SELECT * FROM pedidos ORDER BY id DESC;

-- Itens de um pedido (ex.: pedido 1)
SELECT p.nome, i.quantidade, i.preco
FROM itens_pedido i
JOIN produtos p ON p.id = i.produto_id
WHERE i.pedido_id = 1;
```

---

## 5. Configuração das variáveis de ambiente

### ✅ Nenhuma variável de ambiente é necessária

O `app.py` **não lê** variáveis de ambiente. As configurações estão escritas no código:

| Configuração | Valor atual | Observação |
|---|---|---|
| `secret_key` | `sua_chave_secreta_aqui` | Assina o cookie de sessão, onde fica o carrinho. |
| `TAXA_ENTREGA` | `5.00` | Constante no topo do `app.py`. |
| Banco de dados | `banco.db` | Arquivo na pasta de execução. |
| Porta | `5000` (padrão do Flask) | O código não define outra. |
| Modo | `debug=True` | O servidor reinicia sozinho ao salvar arquivos. |

> 🔐 **Atenção:** a `secret_key` do código é só um exemplo. Em uso real, use uma chave longa e aleatória vinda de variável de ambiente e **nunca** a publique no repositório:
>
> ```python
> import os
> app.secret_key = os.environ["SECRET_KEY"]
> ```

---

## 6. Comando de inicialização do Flask

Com o ambiente virtual ativado, **a partir da raiz do projeto**:

```bash
python app.py
```

Como saber que deu certo: o terminal mostra uma linha como `Running on http://127.0.0.1:5000` e **fica ocupado** (não volta ao prompt).

Acesse no navegador: **<http://127.0.0.1:5000>**. Deve aparecer a página **"Nossa Lanchonete"**.

Para parar o servidor: volte ao terminal e pressione `Ctrl + C`.

> 💡 Se a porta 5000 estiver ocupada, feche o outro programa que a usa ou altere a última linha do `app.py` para `app.run(debug=True, port=5001)`.

---

## 7. Guia do usuário (funcionalidades)

Não existe login: qualquer pessoa que abrir o site é um cliente.

### O que aparece na tela

| Parte | Onde fica | Conteúdo |
|---|---|---|
| **Topo** | Faixa verde com borda laranja | "Nossa **Lanchonete**" e o texto "Monte seu pedido e receba em casa" |
| **Cardápio** | Lado esquerdo | Cartões de produtos separados por categoria. Cada categoria tem título verde com uma linha laranja. |
| **Seu pedido** | Lado direito (cartão com borda vermelha no topo) | Carrinho, subtotal, entrega, total, campos de nome e endereço e botão de finalizar. O painel acompanha a rolagem. |

Cada cartão de produto mostra o **ícone da categoria** (🍔 hambúrgueres, 🥤 bebidas, 🍰 sobremesas), o **nome**, o **preço em vermelho** e o botão laranja **Adicionar**.

**Cores:** verde (topo, títulos, total e botão de finalizar), laranja (botões e linhas) e vermelho (preços e título "Seu pedido").

### Passo a passo do pedido

1. **Veja o cardápio** e role a página para conhecer todas as categorias.
2. **Clique em Adicionar** no produto desejado. Clicar de novo no mesmo produto soma +1.
3. **Acompanhe o painel "Seu pedido".** Sem itens, ele mostra *"Seu carrinho está vazio."* Com itens, cada linha mostra nome, preço unitário, quantidade e valor do item.
4. **Ajuste as quantidades** com os botões **−** e **+** de cada linha. Em 0, o item sai do carrinho.
5. **Confira os valores:** Subtotal, Entrega (R$ 5,00, só quando há itens) e Total.
6. **Preencha** os campos **Seu nome** e **Seu endereço**.
7. **Clique em Finalizar pedido** (botão verde).
8. **Veja a confirmação:** o painel é trocado por **"Pedido Realizado!"**, com o nome do cliente, o número do pedido e o total. Clique em **Fazer novo pedido** para recomeçar.

### No celular

Em telas de até 760 px, o painel "Seu pedido" passa para baixo do cardápio e deixa de acompanhar a rolagem.

### 💬 Mensagens que podem aparecer

As mensagens de erro aparecem em vermelho, acima do botão "Finalizar pedido".

| Mensagem | O que significa |
|---|---|
| "Preencha seu nome e endereço." | Nome ou endereço vazios (essa checagem vem primeiro). |
| "Adicione pelo menos um produto ao pedido." | Carrinho vazio ao finalizar. |
| "Erro nos itens do carrinho." | Um produto do carrinho não existe mais no banco, ou a quantidade é inválida. |
| "Erro ao salvar o pedido no banco de dados." | Falha ao gravar no SQLite; nada foi salvo. |
| "Pedido Realizado!" | Deu tudo certo. |

---

## 8. Explicando o código arquivo por arquivo

Aqui está a explicação de como tudo funciona, do jeito que eu contaria para outra pessoa.

### 8.1 `app.py` — o cérebro do site

**Quando o programa liga**, três coisas acontecem em ordem: o Flask é criado, as tabelas do banco são criadas (`criar_tabelas()`), e o servidor começa a escutar na porta 5000.

**Quando alguém abre a página**, a rota `/` (função `inicio`) faz o trabalho de montar a tela:

1. confere se existe um carrinho na sessão do visitante (se não, cria um vazio);
2. busca todos os produtos no banco e **agrupa por categoria**;
3. para cada item do carrinho, busca o produto no banco para saber nome e preço e calcula o total daquele item;
4. soma o subtotal, coloca a entrega (R$ 5,00 só se o carrinho tiver itens) e calcula o total;
5. pega a mensagem de erro ou de sucesso guardada na sessão (e apaga, para ela aparecer uma vez só);
6. entrega tudo para o `index.html` desenhar a página.

**O carrinho** é um dicionário guardado na **sessão** (um cookie assinado no navegador): `{"1": 2, "6": 1}` significa "2 unidades do produto 1 e 1 unidade do produto 6". Cada visitante tem o seu.

**Quando alguém clica em um botão**, o navegador envia um formulário `POST` e o Flask muda o carrinho e **redireciona de volta para `/`**. Esse redirecionamento evita que o pedido seja reenviado se a pessoa apertar F5.

**Ao finalizar**, a rota `/finalizar` não confia em nada que veio do navegador além do nome e do endereço: refaz as contas com os preços do banco, grava o pedido e os itens e só então esvazia o carrinho.

| Função / item | O que faz | O que foi usado |
|---|---|---|
| `app = Flask(__name__)` | Cria a aplicação | Flask |
| `secret_key` | Chave que assina o cookie de sessão | Sessões do Flask |
| `TAXA_ENTREGA` | Valor fixo da entrega | Constante global |
| `conectar()` | Abre a conexão com o `banco.db` | `sqlite3.connect`; `row_factory = sqlite3.Row` para acessar colunas pelo nome (`produto["preco"]`) |
| `criar_tabelas()` | Cria as 3 tabelas e insere os 10 produtos se a tabela estiver vazia | `CREATE TABLE IF NOT EXISTS`; `SELECT COUNT(*)`; `executemany`; `commit` e `close` |
| `inicio()` — `/` | Monta a página inteira | `session`; `fetchall()`; `dict(p)`; laços de agrupamento; `SELECT ... WHERE id = ?`; `session.pop`; `render_template` |
| `adicionar(produto_id)` — `/adicionar/<id>` | Soma 1 unidade no carrinho | `@app.route` com `<int:produto_id>` e `methods=["POST"]`; dicionário na sessão; `session.modified = True`; `redirect` + `url_for` |
| `alterar_quantidade(produto_id, acao)` — `/alterar/<id>/<acao>` | `mais` soma 1; `menos` tira 1 e remove o item se chegar a 0 | `if/elif` sobre `acao`; `del` no dicionário; `session.modified`; `redirect` |
| `finalizar()` — `/finalizar` | Valida, recalcula, grava pedido e itens e limpa o carrinho | `request.form.get(...).strip()`; mensagens de erro na sessão; `INSERT` parametrizado (`?`); `cursor.lastrowid`; `commit`/`rollback`; `try / except / finally` |

### 8.2 `templates/index.html` — a tela

É uma página só, escrita em HTML com **Jinja2**, a linguagem de template do Flask. **Não usa JavaScript**: todo botão é um formulário que envia `POST` para o servidor.

| Bloco | O que faz | O que foi usado |
|---|---|---|
| `<head>` | Idioma, codificação, título e CSS | `lang="pt-BR"`, `meta viewport`, `url_for('static', filename='style.css')` |
| Topo | Faixa de título | `<header class="topo">` |
| Cardápio | Desenha todas as categorias e produtos | Laço duplo `{% for nome_categoria, lista_produtos in categorias.items() %}` e `{% for produto in lista_produtos %}` |
| Ícone | Escolhe o emoji pela categoria | `{% if %} / {% elif %} / {% else %}` |
| Preço | Formato brasileiro (`R$ 25,00`) | Filtros: `"%.2f"\|format(preco)\|replace('.', ',')` |
| Botão **Adicionar** | Envia o produto ao carrinho | `<form method="POST" action="{{ url_for('adicionar', produto_id=produto.id) }}">` |
| Painel do pedido | Alterna entre carrinho e confirmação | `{% if sucesso_pedido %} ... {% else %} ... {% endif %}` |
| Lista do carrinho | Itens ou "Seu carrinho está vazio." | `{% if not carrinho_itens %}` e `{% for item in carrinho_itens %}` |
| Botões − e + | Alteram a quantidade | Dois formulários `POST` para `alterar_quantidade` (`acao='menos'` e `acao='mais'`) |
| Formulário final | Nome, endereço e botão de finalizar | `<label for>` + `<input name="cliente">` e `name="endereco"`; `autocomplete`; `url_for('finalizar')` |
| Mensagem de erro | Mostra o erro vindo do servidor | `<p class="erro">{{ erro if erro else '' }}</p>` |

### 8.3 `static/style.css` — o visual

| Parte | O que faz | O que foi usado |
|---|---|---|
| `:root` | Paleta de cores | **Variáveis CSS** (`--verde`, `--laranja`...) com `var(...)` |
| Gerais | Padroniza espaços, fonte e foco do teclado | `box-sizing`, fonte *Segoe UI*, `:focus-visible` |
| `.conteudo` | Cardápio de um lado, pedido do outro | **CSS Grid**: `grid-template-columns: 1fr 340px` |
| `.categoria h2::after` | Linha laranja ao lado do título | Pseudo-elemento `::after` com `flex: 1` |
| `.produtos` | Cartões que se ajustam à largura | `repeat(auto-fill, minmax(170px, 1fr))` |
| `.produto` | Cartão com efeito ao passar o mouse | `border-top`, `transition`, `:hover` com `transform` e `box-shadow` |
| `.pedido` | Painel que acompanha a rolagem | `position: sticky; top: 16px` |
| `.linha` e `.qtd` | Linha do item e botões − / + redondos | Grid de 3 colunas, `border-radius: 50%` |
| `.totais` | Subtotal, entrega e total | `display: flex; justify-content: space-between` |
| `.erro` | Mensagem vermelha | `min-height`, para o layout não "pular" |
| `@media (max-width: 760px)` | Versão para celular | Media query: uma coluna e painel sem `sticky` |

### 8.4 `static/script.js` — versão antiga (não utilizada)

Este arquivo faz o mesmo sistema de outra forma: o navegador busca os produtos em `/api/produtos` (`fetch`, `async/await`), guarda o carrinho em um objeto JavaScript e envia o pedido para `/api/pedido` em JSON.

> ⚠️ **Hoje ele não faz nada**: o `index.html` não tem a tag `<script src=...>` que o carrega, e o `app.py` não tem as rotas `/api/...` que ele chama. Alguns `id` do HTML (como `listaPedido` e `formPedido`) são sobras dessa versão. Pode ser mantido como estudo ou removido sem afetar o sistema.

### 8.5 `crud.py` — cadastro de produtos

Quatro funções simples que seguem o mesmo roteiro: **abrir conexão → executar o SQL → `commit` (se alterou algo) → fechar**. Todas usam parâmetros `?` (protege contra SQL Injection). A tabela e o exemplo de uso estão na [seção 4](#4-ordem-de-execução-dos-scripts-sql-e-do-crud).

---

## 9. Arquitetura e modelo de dados

```mermaid
flowchart LR
    A[Navegador] -->|"HTTP (GET / POST)"| B[Rotas Flask]
    B -->|"sessão (cookie)"| C[Carrinho]
    B -->|sqlite3| D[(SQLite<br/>banco.db)]
    B -->|Jinja2| E[index.html<br/>+ style.css]
    F[crud.py] -.->|sqlite3| D
```

```mermaid
erDiagram
    PRODUTOS ||--o{ ITENS_PEDIDO : "é vendido em"
    PEDIDOS ||--o{ ITENS_PEDIDO : "contém"
    PRODUTOS {
        int id PK
        string nome
        string categoria
        float preco
        string descricao
    }
    PEDIDOS {
        int id PK
        string cliente
        string endereco
        float subtotal
        float entrega
        float total
    }
    ITENS_PEDIDO {
        int id PK
        int pedido_id FK
        int produto_id FK
        int quantidade
        float preco
    }
```

| Tabela | Guarda |
|---|---|
| `produtos` | Nome, categoria, preço e descrição (hoje vazia) de cada produto. |
| `pedidos` | Cliente, endereço, subtotal, entrega e total de cada pedido. |
| `itens_pedido` | Cada linha do pedido: qual produto, quantidade e o **preço na hora da compra**. |

### Rotas

Todas as rotas devolvem páginas HTML ou redirecionamentos (não há API JSON) e são públicas.

| Método | Rota | Função | O que faz |
|---|---|---|---|
| GET | `/` | `inicio` | Mostra cardápio, carrinho, totais e mensagens |
| POST | `/adicionar/<produto_id>` | `adicionar` | Adiciona 1 unidade ao carrinho |
| POST | `/alterar/<produto_id>/<acao>` | `alterar_quantidade` | `acao` = `mais` ou `menos` |
| POST | `/finalizar` | `finalizar` | Valida e grava o pedido |

### Variáveis enviadas ao template

| Variável | Conteúdo |
|---|---|
| `categorias` | Dicionário `{categoria: [produtos]}` |
| `carrinho_itens` | Lista com `id`, `nome`, `preco`, `quantidade`, `total_item` |
| `subtotal`, `entrega`, `total` | Valores calculados |
| `erro` | Mensagem de erro (ou `None`) |
| `sucesso_pedido` | Dicionário com `id`, `cliente`, `total` (ou `None`) |

---

## 10. Limitações conhecidas

Itens confirmados pela leitura do código.

**🔐 Segurança**
- **Não há login nem painel administrativo:** qualquer pessoa usa o site, e os pedidos só são vistos direto no banco.
- `secret_key` escrita no código e `debug=True` ligado.
- Os formulários não têm proteção CSRF.
- O `banco.db` guarda **nomes e endereços de clientes**: não o envie para repositórios públicos (adicione-o ao `.gitignore`).

**📋 Regras de negócio**
- Nome e endereço só são checados para "não vazio" (sem tamanho mínimo ou formato).
- A quantidade de cada item não tem limite máximo.
- A taxa de entrega é fixa, independente do endereço.
- Valores em dinheiro usam `REAL` (ponto flutuante), que pode gerar pequenas imprecisões; guardar em **centavos** (`INTEGER`) é mais seguro.
- Não há status do pedido, telefone, observações nem forma de pagamento.

**🗄 Banco e produtos**
- `excluir_produto` pode deixar `itens_pedido` apontando para um produto que não existe mais. O SQLite **não aplica chaves estrangeiras por padrão**, então nada impede isso.
- Se um produto for excluído enquanto está no carrinho de alguém, ele some da tela, mas ao finalizar aparece "Erro nos itens do carrinho.".
- Não há migrações de banco (veja a [seção 3](#3-procedimento-de-criação-do-banco-de-dados)).

**🎨 Interface e código**
- Quando ocorre um erro, a página recarrega e os campos **nome** e **endereço** voltam vazios.
- O carrinho fica no cookie de sessão; normalmente ele se perde ao fechar o navegador.
- `static/script.js` não é usado, e o `crud.py` não está ligado à interface.

---

## 11. Testes e como validar

O projeto **não tem testes automatizados**. Para conferir se está tudo certo, siga este roteiro manual (com o banco recém-criado):

| # | O que fazer | Resultado esperado |
|---|---|---|
| 1 | Abrir `http://127.0.0.1:5000` | 10 produtos em 3 categorias; "Seu carrinho está vazio."; Entrega e Total em R$ 0,00 |
| 2 | Adicionar **X-Burger** | Subtotal R$ 25,00; Entrega R$ 5,00; Total R$ 30,00 |
| 3 | Adicionar **X-Burger** de novo | Quantidade 2; Subtotal R$ 50,00; Total R$ 55,00 |
| 4 | Clicar em **−** duas vezes | Carrinho vazio; Entrega volta a R$ 0,00 |
| 5 | Clicar em **Finalizar pedido** sem preencher nada | "Preencha seu nome e endereço." |
| 6 | Preencher nome e endereço, com o carrinho vazio | "Adicione pelo menos um produto ao pedido." |
| 7 | Adicionar um item, preencher os dados e finalizar | Tela "Pedido Realizado!" com o número 1 e o total correto |
| 8 | Clicar em **Fazer novo pedido** | Carrinho vazio |
| 9 | Rodar `SELECT * FROM pedidos;` no `banco.db` | Uma linha com o cliente, o endereço e os valores do pedido |

Uma boa evolução seria automatizar isso com o `pytest` e o cliente de testes do Flask (`app.test_client()`).

---

## 🧩 Resumo rápido

```bash
# 1. Ambiente
python -m venv venv
source venv/bin/activate            # Windows: .\venv\Scripts\Activate.ps1
pip install flask

# 2. Banco
# Nada a fazer: o banco.db é criado sozinho na primeira execução.

# 3. Configuração
# Nenhuma obrigatória (troque a secret_key antes de publicar).

# 4. Execução
python app.py                       # http://127.0.0.1:5000
```