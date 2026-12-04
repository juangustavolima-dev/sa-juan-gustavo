# Ajustes do projeto — Lanchonete Delivery

## Erros para resolver

1. **Arquivos vazios**: preencher `estrutura.sql` e `crud.sql` (ou apagar a pasta `banco_de_dados`).
2. **`script.js` não é usado**: ele chama rotas que não existem. Apagar o arquivo ou avisar no README.
3. **Carrinho**: em `/adicionar`, conferir se o produto existe antes de colocar no carrinho.
4. **`debug=True`**: tirar antes de entregar/publicar.

## Melhorias básicas

- Fazer o CRUD completo dos produtos (cadastrar, listar, editar, excluir) usando o `crud.py`.
- Colocar `required` nos campos de nome e endereço.
- Guardar a data e hora do pedido.