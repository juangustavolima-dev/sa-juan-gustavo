# Devolutiva formativa — B4 da SA

**Estudante:** Juan Gustavo  
**Turma:** Rio Negrinho — Tarde  
**Unidade Curricular:** Programação de Aplicativos  
**Projeto:** Lanchonete / Delivery  
**Atividade:** Banco de dados e operações CRUD  
**Referência da revisão:** 02/12/2026  
**Arquivo analisado:** `codigo/app.py`

## O que você já conseguiu desenvolver

Juan, seu projeto apresentou evolução desde a recuperação da primeira atividade.

Inicialmente, o sistema concentrava suas funcionalidades na seleção de produtos, cálculo dos valores e finalização de pedidos.

Agora, o cardápio é recuperado do SQLite, o carrinho é organizado por sessão e a finalização registra o pedido e seus itens no banco.

Pontos positivos identificados:

- Criação das tabelas `produtos`, `pedidos` e `itens_pedido`.
- Recuperação do cardápio por consultas SQL.
- Organização dos produtos por categorias.
- Utilização de sessões para separar os carrinhos.
- Validação do nome, endereço e itens do pedido.
- Recálculo dos valores pelo servidor.
- Utilização de `lastrowid` para relacionar os itens ao pedido.
- Utilização de commit e rollback.

## Comparação com a devolutiva anterior

### 1. Persistência dos pedidos — ATENDIDO

O pedido não existe mais somente durante a execução da aplicação.

Os dados são gravados no SQLite.

### 2. Validação da finalização — EVOLUÇÃO IDENTIFICADA

O código verifica o preenchimento das informações e a existência dos produtos antes de registrar o pedido.

### 3. CRUD completo — PARCIALMENTE ATENDIDO

Existem operações INSERT e SELECT.

Entretanto, as alterações e remoções do carrinho modificam informações da sessão, e não registros persistidos no banco.

É importante compreender essa diferença.

## O que precisa ser corrigido

### 4. Implementar o gerenciamento do cardápio

Os produtos iniciais são inseridos automaticamente no banco.

Porém, não foram identificadas funcionalidades administrativas para editar preços ou excluir produtos.

**Como melhorar:** criar uma área de gerenciamento contendo:

- Cadastro de produtos.
- Consulta do cardápio.
- Alteração de preços.
- Exclusão ou inativação de produtos.

Dessa forma, será possível demonstrar as quatro operações CRUD em uma mesma entidade.

### 5. Preservar o valor dos pedidos anteriores

O banco armazena o preço do produto no momento da compra.

Essa é uma decisão adequada, pois o preço atual do cardápio pode mudar posteriormente.

Exemplo:

- Um hambúrguer foi vendido por R$ 25,00.
- Posteriormente, seu preço passou para R$ 30,00.

O pedido anterior deve continuar apresentando o valor de R$ 25,00.

### 6. Melhorar a segurança da sessão

A aplicação utiliza uma chave de sessão demonstrativa diretamente no código.

**Como melhorar:** utilizar uma variável de ambiente e evitar a publicação de chaves utilizadas em ambientes reais.

Também é necessário conferir a ativação das chaves estrangeiras nas conexões SQLite.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Adicionar dois X-Burger ao carrinho | Subtotal de R$ 50,00 |
| Finalizar o pedido com entrega | Total de R$ 55,00 |
| Abrir dois navegadores | Os carrinhos não se misturam |
| Alterar o preço após uma venda | O pedido antigo mantém o valor original |
| Excluir produto associado a um pedido | O histórico permanece protegido |
| Reiniciar o sistema | Os pedidos continuam armazenados |

## Prioridades para a próxima versão

- [ ] Completar o CRUD de produtos.
- [ ] Testar os relacionamentos do banco.
- [ ] Conferir a persistência dos pedidos.
- [ ] Proteger a configuração da sessão.
- [ ] Atualizar o README.

## Mensagem final

Juan, desde as primeiras entregas, você vem evoluindo a organização do sistema e corrigindo problemas relacionados à seleção e finalização dos pedidos.

Nesta etapa, conseguiu fazer com que o pedido deixasse de ser apenas uma simulação apresentada na tela.

Concentre-se agora no gerenciamento do cardápio e na compreensão das diferenças entre modificar uma variável, alterar uma sessão e atualizar um registro no banco de dados.
