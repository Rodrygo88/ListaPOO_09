"""Telas Streamlit do sistema de comércio eletrônico (Lista POO 09)."""

import streamlit as st

from servico import Servico


class IndexUI:
    PAGINAS = {
        "Início": None,
        "Manter clientes": "clientes",
        "Manter categorias": "categorias",
        "Manter produtos": "produtos",
        "Reajustar produtos": "reajuste",
    }

    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def main(self):
        st.set_page_config(page_title="Comércio Eletrônico", page_icon="🛒", layout="wide")
        st.sidebar.title("Sistema de comércio")
        pagina = st.sidebar.radio("Menu", list(self.PAGINAS))
        destino = self.PAGINAS[pagina]

        if destino is None:
            st.title("Sistema de Comércio Eletrônico")
            st.write("Use o menu para administrar clientes, categorias e produtos.")
            c1, c2, c3 = st.columns(3)
            c1.metric("Clientes", len(self.servico.listar_clientes()))
            c2.metric("Categorias", len(self.servico.listar_categorias()))
            c3.metric("Produtos", len(self.servico.listar_produtos()))
        elif destino == "clientes":
            ManterClienteUI(self.servico).exibir()
        elif destino == "categorias":
            ManterCategoriaUI(self.servico).exibir()
        elif destino == "produtos":
            ManterProdutoUI(self.servico).exibir()
        else:
            ReajustarProdutoUI(self.servico).exibir()


class ManterClienteUI:
    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def exibir(self):
        st.title("Manter clientes")
        clientes = self.servico.listar_clientes()
        _mostrar_registros(clientes)

        with st.expander("Inserir cliente", expanded=not clientes):
            with st.form("inserir_cliente", clear_on_submit=True):
                nome = st.text_input("Nome")
                email = st.text_input("E-mail")
                enviado = st.form_submit_button("Cadastrar")
            if enviado:
                if not nome.strip() or not email.strip():
                    st.error("Preencha o nome e o e-mail.")
                else:
                    self.servico.inserir_cliente(nome.strip(), email.strip())
                    st.success("Cliente cadastrado.")
                    st.rerun()

        if clientes:
            ids = [c.id for c in clientes]
            por_id = {c.id: c for c in clientes}
            with st.expander("Atualizar cliente"):
                id_cliente = st.selectbox("Cliente", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="cliente_atualizar")
                cliente = por_id[id_cliente]
                with st.form("atualizar_cliente"):
                    nome = st.text_input("Nome", value=cliente.nome)
                    email = st.text_input("E-mail", value=cliente.email)
                    enviado = st.form_submit_button("Salvar alterações")
                if enviado:
                    if not nome.strip() or not email.strip():
                        st.error("Preencha o nome e o e-mail.")
                    elif self.servico.atualizar_cliente(id_cliente, nome.strip(), email.strip()):
                        st.success("Cliente atualizado.")
                        st.rerun()
                    else:
                        st.error("Cliente não encontrado.")

            with st.expander("Excluir cliente"):
                id_cliente = st.selectbox("Cliente para excluir", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="cliente_excluir")
                if st.button("Excluir cliente", type="secondary"):
                    if self.servico.excluir_cliente(id_cliente):
                        st.success("Cliente excluído.")
                        st.rerun()
                    else:
                        st.error("Cliente não encontrado.")


class ManterCategoriaUI:
    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def exibir(self):
        st.title("Manter categorias")
        categorias = self.servico.listar_categorias()
        _mostrar_registros(categorias)

        with st.expander("Inserir categoria", expanded=not categorias):
            with st.form("inserir_categoria", clear_on_submit=True):
                nome = st.text_input("Nome da categoria")
                enviado = st.form_submit_button("Cadastrar")
            if enviado:
                if not nome.strip():
                    st.error("Informe o nome da categoria.")
                else:
                    self.servico.inserir_categoria(nome.strip())
                    st.success("Categoria cadastrada.")
                    st.rerun()

        if categorias:
            ids = [c.id for c in categorias]
            por_id = {c.id: c for c in categorias}
            with st.expander("Atualizar categoria"):
                id_categoria = st.selectbox("Categoria", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="categoria_atualizar")
                with st.form("atualizar_categoria"):
                    nome = st.text_input("Nome", value=por_id[id_categoria].nome)
                    enviado = st.form_submit_button("Salvar alterações")
                if enviado:
                    if not nome.strip():
                        st.error("Informe o nome da categoria.")
                    elif self.servico.atualizar_categoria(id_categoria, nome.strip()):
                        st.success("Categoria atualizada.")
                        st.rerun()
                    else:
                        st.error("Categoria não encontrada.")

            with st.expander("Excluir categoria"):
                id_categoria = st.selectbox("Categoria para excluir", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="categoria_excluir")
                if st.button("Excluir categoria", type="secondary"):
                    try:
                        if self.servico.excluir_categoria(id_categoria):
                            st.success("Categoria excluída.")
                            st.rerun()
                        else:
                            st.error("Categoria não encontrada.")
                    except ValueError as erro:
                        st.error(str(erro))


class ManterProdutoUI:
    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def exibir(self):
        st.title("Manter produtos")
        produtos = self.servico.listar_produtos()
        categorias = self.servico.listar_categorias()
        nomes_categoria = {c.id: c.nome for c in categorias}
        _mostrar_registros(produtos, lambda p: {
            "ID": p.id,
            "Nome": p.nome,
            "Preço (R$)": f"{p.preco:.2f}",
            "Estoque": p.estoque,
            "Categoria": nomes_categoria.get(p.categoria_id, f"ID {p.categoria_id}"),
        })

        if not categorias:
            st.info("Cadastre uma categoria antes de inserir produtos.")
            return

        categoria_ids = [c.id for c in categorias]
        categoria_label = lambda i: nomes_categoria[i]
        with st.expander("Inserir produto", expanded=not produtos):
            with st.form("inserir_produto", clear_on_submit=True):
                nome = st.text_input("Nome do produto")
                preco = st.number_input("Preço (R$)", min_value=0.0, step=0.5, format="%.2f")
                estoque = st.number_input("Estoque inicial", min_value=0, step=1)
                categoria_id = st.selectbox("Categoria", categoria_ids, format_func=categoria_label)
                enviado = st.form_submit_button("Cadastrar")
            if enviado:
                if not nome.strip():
                    st.error("Informe o nome do produto.")
                else:
                    self.servico.inserir_produto(nome.strip(), preco, int(estoque), categoria_id)
                    st.success("Produto cadastrado.")
                    st.rerun()

        if produtos:
            ids = [p.id for p in produtos]
            por_id = {p.id: p for p in produtos}
            with st.expander("Atualizar produto"):
                id_produto = st.selectbox("Produto", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="produto_atualizar")
                produto = por_id[id_produto]
                with st.form("atualizar_produto"):
                    nome = st.text_input("Nome", value=produto.nome)
                    preco = st.number_input("Preço (R$)", min_value=0.0, value=float(produto.preco), step=0.5, format="%.2f")
                    estoque = st.number_input("Estoque", min_value=0, value=int(produto.estoque), step=1)
                    indice = categoria_ids.index(produto.categoria_id) if produto.categoria_id in categoria_ids else 0
                    categoria_id = st.selectbox("Categoria", categoria_ids, index=indice,
                                                format_func=categoria_label, key="produto_categoria_editar")
                    enviado = st.form_submit_button("Salvar alterações")
                if enviado:
                    if not nome.strip():
                        st.error("Informe o nome do produto.")
                    elif self.servico.atualizar_produto(id_produto, nome.strip(), preco, int(estoque), categoria_id):
                        st.success("Produto atualizado.")
                        st.rerun()
                    else:
                        st.error("Produto não encontrado.")

            with st.expander("Excluir produto"):
                id_produto = st.selectbox("Produto para excluir", ids, format_func=lambda i: f"{i} - {por_id[i].nome}", key="produto_excluir")
                if st.button("Excluir produto", type="secondary"):
                    if self.servico.excluir_produto(id_produto):
                        st.success("Produto excluído.")
                        st.rerun()
                    else:
                        st.error("Produto não encontrado.")


class ReajustarProdutoUI:
    def __init__(self, servico=None):
        self.servico = servico or Servico()

    def exibir(self):
        st.title("Reajustar preços dos produtos")
        produtos = self.servico.listar_produtos()
        if not produtos:
            st.info("Não há produtos cadastrados para reajustar.")
            return

        percentual = st.number_input(
            "Percentual (negativo para promoção)", value=0.0, step=1.0,
            help="Por exemplo, 10 aumenta os preços em 10%; -5 reduz em 5%.")
        st.caption(f"Prévia: os preços serão multiplicados por {1 + percentual / 100:.4f}.")
        if st.button("Aplicar reajuste", type="primary"):
            try:
                atualizados = self.servico.reajustar_produtos(percentual)
                st.success(f"Reajuste aplicado a {len(atualizados)} produto(s).")
                st.rerun()
            except ValueError as erro:
                st.error(str(erro))

        st.subheader("Preços atuais")
        _mostrar_registros(produtos, lambda p: {
            "ID": p.id, "Produto": p.nome, "Preço (R$)": f"{p.preco:.2f}"
        })


def _mostrar_registros(registros, converter=None):
    if not registros:
        st.info("Nenhum registro cadastrado.")
        return
    linhas = [converter(item) if converter else item.to_dict() for item in registros]
    st.dataframe(linhas, use_container_width=True, hide_index=True)
