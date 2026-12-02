from flask import Flask, redirect, render_template, request, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = (
    "sua_chave_secreta_aqui"  # Necessário para usar sessões no Flask
)

TAXA_ENTREGA = 5.00


# ---------- BANCO DE DADOS ----------
def conectar():
    conexao = sqlite3.connect("banco.db")
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_tabelas():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            categoria TEXT NOT NULL,
            preco REAL NOT NULL,
            descricao TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            endereco TEXT NOT NULL,
            subtotal REAL NOT NULL,
            entrega REAL NOT NULL,
            total REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS itens_pedido (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            produto_id INTEGER NOT NULL,
            quantidade INTEGER NOT NULL,
            preco REAL NOT NULL,
            FOREIGN KEY (pedido_id) REFERENCES pedidos(id),
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM produtos")

    if cursor.fetchone()[0] == 0:
        produtos = [
            ("X-Burger", "Hambúrgueres", 25.00, ""),
            ("X-Salada", "Hambúrgueres", 35.00, ""),
            ("X-Bacon", "Hambúrgueres", 25.00, ""),
            ("X-Tudo", "Hambúrgueres", 25.00, ""),
            ("Duplo Burger", "Hambúrgueres", 38.00, ""),
            ("Coca-Cola", "Bebidas", 12.00, ""),
            ("Guaraná", "Bebidas", 10.00, ""),
            ("Fanta", "Bebidas", 8.00, ""),
            ("Pudim", "Sobremesas", 7.00, ""),
            ("Sorvete", "Sobremesas", 4.00, ""),
        ]

        cursor.executemany(
            """
            INSERT INTO produtos (nome, categoria, preco, descricao)
            VALUES (?, ?, ?, ?)
        """,
            produtos,
        )

    conexao.commit()
    conexao.close()


criar_tabelas()


# ---------- ROTAS ----------
@app.route("/")
def inicio():
    # Inicializa o carrinho na sessão se não existir (chave: id_str, valor: qtd)
    if "carrinho" not in session:
        session["carrinho"] = {}

    conexao = conectar()
    produtos = conexao.execute("SELECT * FROM produtos ORDER BY id").fetchall()
    conexao.close()

    # Agrupar produtos por categoria para facilitar no template
    categorias = {}
    for p in produtos:
        cat = p["categoria"]
        if cat not in categorias:
            categorias[cat] = []
        categorias[cat].append(dict(p))

    # Calcular itens do carrinho para exibição
    carrinho_itens = []
    subtotal = 0

    conexao = conectar()
    for prod_id_str, qtd in session["carrinho"].items():
        prod_id = int(prod_id_str)
        produto = conexao.execute(
            "SELECT * FROM produtos WHERE id = ?", (prod_id,)
        ).fetchone()
        if produto:
            total_item = produto["preco"] * qtd
            subtotal += total_item
            carrinho_itens.append(
                {
                    "id": produto["id"],
                    "nome": produto["nome"],
                    "preco": produto["preco"],
                    "quantidade": qtd,
                    "total_item": total_item,
                }
            )
    conexao.close()

    entrega = TAXA_ENTREGA if carrinho_itens else 0.0
    total = subtotal + entrega

    # Recupera mensagem de erro ou sucesso se houver
    erro = session.pop("erro", None)
    sucesso_pedido = session.pop("sucesso_pedido", None)

    return render_template(
        "index.html",
        categorias=categorias,
        carrinho_itens=carrinho_itens,
        subtotal=subtotal,
        entrega=entrega,
        total=total,
        erro=erro,
        sucesso_pedido=sucesso_pedido,
    )


@app.route("/adicionar/<int:produto_id>", methods=["POST"])
def adicionar(produto_id):
    if "carrinho" not in session:
        session["carrinho"] = {}

    carrinho = session["carrinho"]
    prod_str = str(produto_id)

    if prod_str in carrinho:
        carrinho[prod_str] += 1
    else:
        carrinho[prod_str] = 1

    session.modified = True
    return redirect(url_for("inicio"))


@app.route("/alterar/<int:produto_id>/<acao>", methods=["POST"])
def alterar_quantidade(produto_id, acao):
    if "carrinho" in session:
        carrinho = session["carrinho"]
        prod_str = str(produto_id)

        if prod_str in carrinho:
            if acao == "mais":
                carrinho[prod_str] += 1
            elif acao == "menos":
                carrinho[prod_str] -= 1
                if carrinho[prod_str] <= 0:
                    del carrinho[prod_str]

            session.modified = True

    return redirect(url_for("inicio"))


@app.route("/finalizar", methods=["POST"])
def finalizar():
    cliente = request.form.get("cliente", "").strip()
    endereco = request.form.get("endereco", "").strip()

    if not cliente or not endereco:
        session["erro"] = "Preencha seu nome e endereço."
        return redirect(url_for("inicio"))

    carrinho = session.get("carrinho", {})
    if not carrinho:
        session["erro"] = "Adicione pelo menos um produto ao pedido."
        return redirect(url_for("inicio"))

    conexao = conectar()
    cursor = conexao.cursor()

    try:
        subtotal = 0
        itens_validos = []

        for prod_id_str, qtd in carrinho.items():
            produto = cursor.execute(
                "SELECT id, preco FROM produtos WHERE id = ?", (int(prod_id_str),)
            ).fetchone()
            if not produto or qtd < 1:
                conexao.close()
                session["erro"] = "Erro nos itens do carrinho."
                return redirect(url_for("inicio"))

            preco = produto["preco"]
            subtotal += preco * qtd
            itens_validos.append((produto["id"], qtd, preco))

        entrega = TAXA_ENTREGA
        total = subtotal + entrega

        cursor.execute(
            """
            INSERT INTO pedidos (cliente, endereco, subtotal, entrega, total)
            VALUES (?, ?, ?, ?, ?)
        """,
            (cliente, endereco, subtotal, entrega, total),
        )

        pedido_id = cursor.lastrowid

        for prod_id, qtd, preco in itens_validos:
            cursor.execute(
                """
                INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco)
                VALUES (?, ?, ?, ?)
            """,
                (pedido_id, prod_id, qtd, preco),
            )

        conexao.commit()

        # Limpa o carrinho e guarda dados do sucesso
        session["carrinho"] = {}
        session["sucesso_pedido"] = {
            "id": pedido_id,
            "cliente": cliente,
            "total": total,
        }

    except Exception:
        conexao.rollback()
        session["erro"] = "Erro ao salvar o pedido no banco de dados."
    finally:
        conexao.close()

    return redirect(url_for("inicio"))


if __name__ == "__main__":
    app.run(debug=True)