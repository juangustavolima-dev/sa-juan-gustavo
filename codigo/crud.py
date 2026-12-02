import sqlite3

def conectar():
    return sqlite3.connect("banco.db")

def cadastrar_produto(nome, categoria, preco, descricao):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
       INSERT INTO produtos (nome, categoria, preco, descricao)
       VALUES (?, ?, ?, ?)
    """, (nome, categoria, preco, descricao))

    conexao.commit()
    conexao.close()


def listar_produtos():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT * FROM produtos")
    produtos = cursor.fetchall()

    conexao.close()
    return produtos


def atualizar_produto(id, nome, categoria, preco, descricao):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE produtos
        SET nome = ?, categoria = ?, preco = ?, descricao = ?
        WHERE id = ?
    """, (nome, categoria, preco, descricao, id))

    conexao.commit()
    conexao.close()


def excluir_produto(id):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("DELETE FROM produtos WHERE id = ?", (id,))

    conexao.commit()
    conexao.close()