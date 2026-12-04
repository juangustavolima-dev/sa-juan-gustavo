
from flask import Flask, redirect, render_template, request, session, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "sua_chave_secreta_aqui"

TAXA_ENTREGA = 5.00


# ---------- BANCO DE DADOS ----------

def conectar():
    conexao = sqlite3.connect("banco.db")
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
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
            total REAL NOT NULL,
            data_hora TEXT
        )
    """)

    # Atualiza bancos antigos que ainda não possuem data_hora
    colunas = [
        coluna["name"]
        for coluna in cursor.execute("PRAGMA table_info(pedidos)").fetchall()
    ]

    if "data_hora" not in colunas:
        cursor.execute("ALTER TABLE pedidos ADD COLUMN data_hora TEXT")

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

        cursor.executemany("""
            INSERT INTO produtos (nome, categoria, preco, descricao)
            VALUES (?, ?, ?, ?)
        """, produtos)

    conexao.commit()
    conexao.close()


criar_tabelas()


# ---------- PÁGINA INICIAL ----------

@app.route("/")
def inicio():
    if "carrinho" not in session:
        session["carrinho"] = {}

    conexao = conectar()

    produtos = conexao.execute(
        "SELECT * FROM produtos ORDER BY id"
    ).fetchall()

    categorias = {}

    for produto in produtos:
        categoria = produto["categoria"]

        if categoria not in categorias:
            categorias[categoria] = []

        categorias[categoria].append(dict(produto))

    carrinho_itens = []
    subtotal = 0

    for prod_id_str, qtd in session["carrinho"].items():
        produto = conexao.execute(
            "SELECT * FROM produtos WHERE id = ?",
            (int(prod_id_str),)
        ).fetchone()

        if produto and isinstance(qtd, int) and qtd > 0:
            total_item = produto["preco"] * qtd
            subtotal += total_item

            carrinho_itens.append({
                "id": produto["id"],
                "nome": produto["nome"],
                "preco": produto["preco"],
                "quantidade": qtd,
                "total_item": total_item
            })

    conexao.close()

    entrega = TAXA_ENTREGA if carrinho_itens else 0.0
    total = subtotal + entrega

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
        sucesso_pedido=sucesso_pedido
    )


# ---------- CARRINHO ----------

@app.route("/adicionar/<int:produto_id>", methods=["POST"])
def adicionar(produto_id):

    conexao = conectar()

    produto = conexao.execute(
        "SELECT id FROM produtos WHERE id = ?",
        (produto_id,)
    ).fetchone()

    conexao.close()

    # Verifica se o produto existe
    if not produto:
        session["erro"] = "Produto não encontrado."
        return redirect(url_for("inicio"))

    if "carrinho" not in session:
        session["carrinho"] = {}

    carrinho = session["carrinho"]
    prod_str = str(produto_id)

    carrinho[prod_str] = carrinho.get(prod_str, 0) + 1

    session.modified = True

    return redirect(url_for("inicio"))


@app.route("/alterar/<int:produto_id>/<acao>", methods=["POST"])
def alterar_quantidade(produto_id, acao):

    carrinho = session.get("carrinho", {})
    prod_str = str(produto_id)

    if prod_str in carrinho:

        if acao == "mais":
            carrinho[prod_str] += 1

        elif acao == "menos":
            carrinho[prod_str] -= 1

            if carrinho[prod_str] <= 0:
                del carrinho[prod_str]

        session["carrinho"] = carrinho
        session.modified = True

    return redirect(url_for("inicio"))


# ---------- FINALIZAR PEDIDO ----------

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
                "SELECT id, preco FROM produtos WHERE id = ?",
                (int(prod_id_str),)
            ).fetchone()

            if not produto or not isinstance(qtd, int) or qtd < 1:
                raise ValueError("Item inválido no carrinho.")

            preco = produto["preco"]
            subtotal += preco * qtd

            itens_validos.append((
                produto["id"],
                qtd,
                preco
            ))

        entrega = TAXA_ENTREGA
        total = subtotal + entrega

        # Data e hora atuais
        data_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        cursor.execute("""
            INSERT INTO pedidos
            (cliente, endereco, subtotal, entrega, total, data_hora)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            cliente,
            endereco,
            subtotal,
            entrega,
            total,
            data_hora
        ))

        pedido_id = cursor.lastrowid

        for prod_id, qtd, preco in itens_validos:
            cursor.execute("""
                INSERT INTO itens_pedido
                (pedido_id, produto_id, quantidade, preco)
                VALUES (?, ?, ?, ?)
            """, (
                pedido_id,
                prod_id,
                qtd,
                preco
            ))

        conexao.commit()

        session["carrinho"] = {}

        session["sucesso_pedido"] = {
            "id": pedido_id,
            "cliente": cliente,
            "total": total
        }

    except (ValueError, TypeError):
        conexao.rollback()
        session["erro"] = "Erro nos itens do carrinho."

    except sqlite3.Error:
        conexao.rollback()
        session["erro"] = "Erro ao salvar o pedido no banco de dados."

    finally:
        conexao.close()

    return redirect(url_for("inicio"))


# ---------- CRUD DE PRODUTOS ----------

# Listar produtos
@app.route("/produtos")
def listar_produtos():
    import crud

    produtos = crud.listar_produtos()

    return render_template(
        "produtos.html",
        produtos=produtos
    )


# Cadastrar produto
@app.route("/produtos/cadastrar", methods=["GET", "POST"])
def cadastrar_produto():

    if request.method == "POST":

        nome = request.form.get("nome", "").strip()
        categoria = request.form.get("categoria", "").strip()
        descricao = request.form.get("descricao", "").strip()

        try:
            preco = float(request.form.get("preco", "0").replace(",", "."))

            if not nome or not categoria or preco <= 0:
                raise ValueError

        except ValueError:
            return render_template(
                "cadastrar_produto.html",
                erro="Preencha os campos corretamente."
            )

        import crud

        crud.cadastrar_produto(
            nome,
            categoria,
            preco,
            descricao
        )

        return redirect(url_for("listar_produtos"))

    return render_template("cadastrar_produto.html")


# Editar produto
@app.route("/produtos/editar/<int:produto_id>", methods=["GET", "POST"])
def editar_produto(produto_id):

    import crud

    if request.method == "POST":

        nome = request.form.get("nome", "").strip()
        categoria = request.form.get("categoria", "").strip()
        descricao = request.form.get("descricao", "").strip()

        try:
            preco = float(request.form.get("preco", "0").replace(",", "."))

            if not nome or not categoria or preco <= 0:
                raise ValueError

        except ValueError:
            return redirect(url_for("editar_produto", produto_id=produto_id))

        crud.editar_produto(
            produto_id,
            nome,
            categoria,
            preco,
            descricao
        )

        return redirect(url_for("listar_produtos"))

    produto = crud.buscar_produto(produto_id)

    if not produto:
        return "Produto não encontrado.", 404

    return render_template(
        "editar_produto.html",
        produto=produto
    )


# Excluir produto
@app.route("/produtos/excluir/<int:produto_id>", methods=["POST"])
def excluir_produto(produto_id):

    import crud

    try:
        crud.excluir_produto(produto_id)
    except sqlite3.IntegrityError:
        session["erro"] = "Não é possível excluir um produto que já possui pedidos."

    return redirect(url_for("listar_produtos"))


# ---------- EXECUÇÃO ----------

if __name__ == "__main__":
    app.run(debug=False)
