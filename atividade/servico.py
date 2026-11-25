from dao import ClienteDAO, CategoriaDAO, ProdutoDAO, VendaDAO, VendaItemDAO
from modelo import Cliente, Categoria, Produto


class Servico:
    def __init__(self):
        self.clientes = ClienteDAO()
        self.categorias = CategoriaDAO()
        self.produtos = ProdutoDAO()
        self.vendas = VendaDAO()
        self.itens_venda = VendaItemDAO()

    # Clientes
    def inserir_cliente(self, nome, email):
        return self.clientes.inserir_objeto(Cliente(0, nome, email))

    cadastrar_cliente = inserir_cliente

    def listar_clientes(self):
        return self.clientes.listar()

    def listar_id_cliente(self, id):
        return self.clientes.buscar(id)

    def atualizar_cliente(self, id, nome, email):
        return self.clientes.atualizar(id, nome, email)

    def excluir_cliente(self, id):
        return self.clientes.excluir(id)

    # Categorias
    def inserir_categoria(self, nome):
        return self.categorias.inserir_objeto(Categoria(0, nome))

    cadastrar_categoria = inserir_categoria

    def listar_categorias(self):
        return self.categorias.listar()

    def listar_id_categoria(self, id):
        return self.categorias.buscar(id)

    def atualizar_categoria(self, id, nome):
        return self.categorias.atualizar(id, nome)

    def excluir_categoria(self, id):
        if any(p.categoria_id == id for p in self.produtos.listar()):
            raise ValueError("A categoria possui produtos cadastrados.")
        return self.categorias.excluir(id)

    # Produtos
    def inserir_produto(self, nome, preco, estoque, categoria_id):
        self._validar_produto(preco, estoque, categoria_id)
        return self.produtos.inserir_objeto(
            Produto(0, nome, preco, estoque, categoria_id))

    cadastrar_produto = inserir_produto

    def listar_produtos(self):
        return self.produtos.listar()

    def listar_id_produto(self, id):
        return self.produtos.buscar(id)

    def atualizar_produto(self, id, nome, preco, estoque, categoria_id):
        self._validar_produto(preco, estoque, categoria_id)
        return self.produtos.atualizar(id, nome, preco, estoque, categoria_id)

    def excluir_produto(self, id):
        return self.produtos.excluir(id)

    def reajustar_produtos(self, percentual):
        """Aplica percentual positivo (reajuste) ou negativo (promoção)."""
        percentual = float(percentual)
        if percentual <= -100:
            raise ValueError("O percentual não pode reduzir o preço a zero ou menos.")
        fator = 1 + percentual / 100
        for produto in self.produtos.listar():
            self.produtos.atualizar(
                produto.id, produto.nome, round(produto.preco * fator, 2),
                produto.estoque, produto.categoria_id)
        return self.produtos.listar()

    # Compatibilidade com os nomes da versão anterior.
    def ajustar_estoque(self, produto_id, quantidade):
        produto = self.listar_id_produto(produto_id)
        if produto is None:
            raise ValueError("Produto não encontrado.")
        novo_estoque = produto.estoque + quantidade
        if novo_estoque < 0:
            raise ValueError("Estoque não pode ficar negativo.")
        return self.atualizar_produto(produto.id, produto.nome, produto.preco,
                                      novo_estoque, produto.categoria_id)

    def _validar_produto(self, preco, estoque, categoria_id):
        if self.listar_id_categoria(categoria_id) is None:
            raise ValueError("Categoria não encontrada.")
        if preco < 0 or estoque < 0:
            raise ValueError("Preço e estoque devem ser positivos.")
