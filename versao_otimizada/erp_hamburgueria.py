# -*- coding: utf-8 -*-

# VERSÃO OTIMIZADA (Parte 2)
# Autores: Arthur Ribeiro, Caio Navarro, Luiz Humberto
#
# Mudanças em relação à versão base:
#  - produtos e pedidos agora ficam em árvores AVL (estruturas/avl.py)
#  - listagens por travessia em ordem, pré-ordem e pós-ordem
#  - relatórios usam Merge Sort (estruturas/ordenacao.py), não mais inserção
#  - fila da cozinha é um heap binário (estruturas/heap.py)
# As funções públicas têm os mesmos nomes, parâmetros e resultados da base.

from estruturas.avl import ArvoreAVL
from estruturas.ordenacao import merge_sort
from estruturas.heap import FilaPrioridade

produtos = ArvoreAVL()          # chave: código do produto
pedidos = ArvoreAVL()           # chave: número do pedido
historico = []                  # pilha (topo = fim da lista)
fila_cozinha = FilaPrioridade() # heap binário

contador_pedidos = 0

PESO_PRIORIDADE = {
    "delivery": 1,
    "mesa": 2,
}

CATEGORIAS_VALIDAS = ["lanche", "bebida", "acompanhamento"]
STATUS_VALIDOS = ["aguardando", "em_preparo", "pronto", "entregue"]


class ErroValidacao(Exception):
    """Erro usado quando algum dado obrigatório está errado ou faltando."""
    pass


def resetar():
    """Esvazia o sistema (usado pelos testes e pelos experimentos)."""
    global produtos, pedidos, historico, fila_cozinha, contador_pedidos
    produtos = ArvoreAVL()
    pedidos = ArvoreAVL()
    historico = []
    fila_cozinha = FilaPrioridade()
    contador_pedidos = 0


def _para_float(valor, nome):
    try:
        return float(valor)
    except (TypeError, ValueError):
        raise ErroValidacao(f"{nome} deve ser um número.")


def _para_int(valor, nome):
    try:
        return int(valor)
    except (TypeError, ValueError):
        raise ErroValidacao(f"{nome} deve ser um número inteiro.")


# 4. PRODUTOS (CRUD) — entidade 1
def cadastrar_produto(codigo, nome, categoria, preco, estoque):
    if not codigo or not nome:
        raise ErroValidacao("Código e nome são obrigatórios.")
    if categoria not in CATEGORIAS_VALIDAS:
        raise ErroValidacao(f"Categoria deve ser uma de: {CATEGORIAS_VALIDAS}")
    if produtos.buscar(codigo) is not None:
        raise ErroValidacao(f"Já existe um produto com o código '{codigo}'.")

    preco = _para_float(preco, "Preço")
    estoque = _para_int(estoque, "Estoque")
    if preco <= 0:
        raise ErroValidacao("Preço deve ser maior que zero.")
    if estoque < 0:
        raise ErroValidacao("Estoque não pode ser negativo.")

    produto = {"codigo": codigo, "nome": nome, "categoria": categoria,
               "preco": preco, "estoque": estoque}
    produtos.inserir(codigo, produto)

    historico.append({"acao": "cadastrar_produto", "dado": produto})
    return produto


def editar_produto(codigo, nome=None, categoria=None, preco=None, estoque=None):
    produto = produtos.buscar(codigo)
    if produto is None:
        raise ErroValidacao(f"Produto '{codigo}' não encontrado.")

    # valida tudo antes de mexer no produto
    if categoria and categoria not in CATEGORIAS_VALIDAS:
        raise ErroValidacao(f"Categoria deve ser uma de: {CATEGORIAS_VALIDAS}")
    if preco not in (None, ""):
        preco = _para_float(preco, "Preço")
        if preco <= 0:
            raise ErroValidacao("Preço deve ser maior que zero.")
    if estoque not in (None, ""):
        estoque = _para_int(estoque, "Estoque")
        if estoque < 0:
            raise ErroValidacao("Estoque não pode ser negativo.")

    dados_antes = produto.copy()

    if nome:
        produto["nome"] = nome
    if categoria:
        produto["categoria"] = categoria
    if preco not in (None, ""):
        produto["preco"] = preco
    if estoque not in (None, ""):
        produto["estoque"] = estoque

    historico.append({"acao": "editar_produto", "antes": dados_antes})
    return produto


def remover_produto(codigo):
    produto = produtos.remover(codigo)
    if produto is None:
        raise ErroValidacao(f"Produto '{codigo}' não encontrado.")

    historico.append({"acao": "remover_produto", "dado": produto})
    return produto


# 5. PEDIDOS (CRUD) — entidade 2  +  FILA DE PRIORIDADE DA COZINHA
def cadastrar_pedido(cliente, tipo, itens_pedidos):
    global contador_pedidos

    if not cliente:
        raise ErroValidacao("Nome do cliente é obrigatório.")
    if tipo not in PESO_PRIORIDADE:
        raise ErroValidacao(f"Tipo deve ser um de: {list(PESO_PRIORIDADE)}")
    if not itens_pedidos:
        raise ErroValidacao("O pedido precisa ter pelo menos um item.")

    itens = []
    quantidade_pedida_por_codigo = {}

    for codigo, quantidade in itens_pedidos:
        quantidade = _para_int(quantidade, "Quantidade")
        if quantidade <= 0:
            raise ErroValidacao("A quantidade de cada item deve ser maior que zero.")

        produto = produtos.buscar(codigo)
        if produto is None:
            raise ErroValidacao(f"Produto '{codigo}' não existe no cardápio.")

        total_pedido_do_produto = quantidade_pedida_por_codigo.get(codigo, 0) + quantidade
        if produto["estoque"] < total_pedido_do_produto:
            raise ErroValidacao(f"Estoque insuficiente de '{produto['nome']}'.")
        quantidade_pedida_por_codigo[codigo] = total_pedido_do_produto

        itens.append({"codigo": codigo, "nome": produto["nome"],
                       "qtd": quantidade, "preco": produto["preco"]})

    for codigo, quantidade_total in quantidade_pedida_por_codigo.items():
        produto = produtos.buscar(codigo)
        produto["estoque"] -= quantidade_total

    contador_pedidos += 1
    total = sum(item["qtd"] * item["preco"] for item in itens)

    pedido = {"numero": contador_pedidos, "cliente": cliente, "tipo": tipo,
              "itens": itens, "status": "aguardando", "total": total,
              "chegada": contador_pedidos}

    pedidos.inserir(pedido["numero"], pedido)
    fila_cozinha.entrar(pedido, PESO_PRIORIDADE[tipo])

    historico.append({"acao": "cadastrar_pedido", "dado": pedido})
    return pedido


def editar_status_pedido(numero, novo_status):
    if novo_status not in STATUS_VALIDOS:
        raise ErroValidacao(f"Status deve ser um de: {STATUS_VALIDOS}")

    pedido = pedidos.buscar(numero)
    if pedido is None:
        raise ErroValidacao(f"Pedido #{numero} não encontrado.")

    status_antes = pedido["status"]
    pedido["status"] = novo_status
    historico.append({"acao": "editar_status_pedido", "numero": numero,
                       "status_antes": status_antes})
    return pedido


def remover_pedido(numero):
    pedido = pedidos.remover(numero)
    if pedido is None:
        raise ErroValidacao(f"Pedido #{numero} não encontrado.")

    estava_na_fila = fila_cozinha.remover(numero)
    historico.append({"acao": "remover_pedido", "dado": pedido,
                       "estava_na_fila": estava_na_fila})
    return pedido


def atender_proximo_pedido():
    pedido = fila_cozinha.atender()
    if pedido is None:
        return None

    status_antes = pedido["status"]
    pedido["status"] = "em_preparo"
    historico.append({"acao": "atender_pedido", "numero": pedido["numero"],
                       "status_antes": status_antes})
    return pedido


# 6. PILHA — HISTÓRICO DE AÇÕES E "DESFAZER"
def desfazer_ultima_acao():
    """
    PILHA: retira (pop) a última ação registrada e desfaz o efeito dela.
    Como é uma pilha, sempre desfazemos a ação mais recente primeiro (LIFO).
    """
    if not historico:
        return None

    acao = historico.pop()
    tipo = acao["acao"]

    if tipo == "cadastrar_produto":
        produtos.remover(acao["dado"]["codigo"])

    elif tipo == "remover_produto":
        produto = acao["dado"]
        produtos.inserir(produto["codigo"], produto)

    elif tipo == "editar_produto":
        antes = acao["antes"]
        produto = produtos.buscar(antes["codigo"])
        if produto is not None:
            produto.update(antes)

    elif tipo == "cadastrar_pedido":
        pedido = acao["dado"]
        for item in pedido["itens"]:
            produto = produtos.buscar(item["codigo"])
            if produto is not None:
                produto["estoque"] += item["qtd"]
        pedidos.remover(pedido["numero"])
        fila_cozinha.remover(pedido["numero"])

    elif tipo == "remover_pedido":
        pedido = acao["dado"]
        pedidos.inserir(pedido["numero"], pedido)
        if acao["estava_na_fila"]:
            fila_cozinha.entrar(pedido, PESO_PRIORIDADE[pedido["tipo"]])

    elif tipo == "atender_pedido":
        pedido = pedidos.buscar(acao["numero"])
        if pedido is not None:
            pedido["status"] = acao["status_antes"]
            fila_cozinha.entrar(pedido, PESO_PRIORIDADE[pedido["tipo"]])

    elif tipo == "editar_status_pedido":
        pedido = pedidos.buscar(acao["numero"])
        if pedido is not None:
            pedido["status"] = acao["status_antes"]

    return tipo


# 7. RELATÓRIOS
def _ordenar_nos(nos, campo, decrescente):
    """Merge Sort sobre os nós da árvore. Se dois registros têm o mesmo valor
    no campo, vale a ordem de cadastro (seq): é o mesmo resultado do
    insertion sort estável da versão base."""
    def vem_antes(a, b):
        va = a.valor[campo]
        vb = b.valor[campo]
        if va < vb:
            return not decrescente
        if va > vb:
            return decrescente
        return a.seq < b.seq

    return [no.valor for no in merge_sort(nos, vem_antes)]


def relatorio_produtos_por_preco(decrescente=False):
    return _ordenar_nos(produtos.nos_em_ordem(), "preco", decrescente)


def relatorio_pedidos_por_valor(decrescente=True):
    return _ordenar_nos(pedidos.nos_em_ordem(), "total", decrescente)


def fila_cozinha_em_ordem():
    """Mostra a fila da cozinha em ordem de prioridade, sem alterá-la.
    O heap já guarda a prioridade (peso, chegada), então não é preciso
    ordenar duas vezes como na versão base."""
    return [{**pedido, "_peso": peso} for peso, pedido in fila_cozinha.em_ordem()]


# 8. TEXTOS DE APOIO PARA MOSTRAR NA TELA
def texto_produto(produto):
    return (f"[{produto['codigo']}] {produto['nome']} | {produto['categoria']} | "
            f"R$ {produto['preco']:.2f} | estoque: {produto['estoque']}")


def texto_pedido(pedido):
    itens = ", ".join(f"{item['qtd']}x {item['nome']}" for item in pedido["itens"])
    return (f"Pedido #{pedido['numero']} | {pedido['cliente']} | {pedido['tipo']} | "
            f"{pedido['status']} | R$ {pedido['total']:.2f} | Itens: {itens}")


def cadastrar_produtos_iniciais():
    cadastrar_produto("1", "Smash Burguer", "lanche", 15.00, 100)
    cadastrar_produto("2", "Cheese Burguer", "lanche", 12.00, 80)
    cadastrar_produto("3", "Bacon Burguer", "lanche", 17.00, 120)
    cadastrar_produto("4", "Batata frita", "acompanhamento", 9.90, 50)
    cadastrar_produto("5", "Refrigerante lata", "bebida", 6.00, 60)
    historico.clear() 


# 9. MENU (interação pelo terminal)
def menu_produtos():
    while True:
        print("\n--- PRODUTOS ---")
        print("1-Cadastrar 2-Editar 3-Remover 4-Listar todos")
        print("5-Relatório por preço  6-Pré-ordem  7-Pós-ordem  8-Buscar")
        print("0-Voltar")
        opcao = input("Opção: ").strip()
        try:
            if opcao == "1":
                codigo = input("Código: ")
                nome = input("Nome: ")
                categoria = input(f"Categoria {CATEGORIAS_VALIDAS}: ")
                preco = input("Preço: ")
                estoque = input("Estoque: ")
                produto = cadastrar_produto(codigo, nome, categoria, preco, estoque)
                print("Cadastrado:", texto_produto(produto))

            elif opcao == "2":
                codigo = input("Código do produto a editar: ")
                print("(deixe em branco pra não alterar)")
                nome = input("Novo nome: ") or None
                categoria = input("Nova categoria: ") or None
                preco = input("Novo preço: ") or None
                estoque = input("Novo estoque: ") or None
                produto = editar_produto(codigo, nome, categoria, preco, estoque)
                print("Atualizado:", texto_produto(produto))

            elif opcao == "3":
                codigo = input("Código do produto a remover: ")
                produto = remover_produto(codigo)
                print("Removido:", texto_produto(produto))

            elif opcao == "4":
                if not len(produtos):
                    print("Nenhum produto cadastrado.")
                for produto in produtos.em_ordem():
                    print(texto_produto(produto))

            elif opcao == "5":
                for produto in relatorio_produtos_por_preco():
                    print(texto_produto(produto))

            elif opcao == "6":
                for nivel, produto in produtos.pre_ordem():
                    print("  " * nivel + texto_produto(produto))

            elif opcao == "7":
                for nivel, produto in produtos.pos_ordem():
                    print("  " * nivel + texto_produto(produto))

            elif opcao == "8":
                codigo = input("Código: ")
                produto, caminho = produtos.buscar_com_caminho(codigo)
                print("Caminho na árvore:", " -> ".join(caminho))
                print(texto_produto(produto) if produto else "Não encontrado.")

            elif opcao == "0":
                break
            else:
                print("Opção inválida.")
        except ErroValidacao as erro:
            print("Erro:", erro)


def menu_pedidos():
    while True:
        print("\n--- PEDIDOS ---")
        print("1-Cadastrar  2-Mudar status  3-Remover/cancelar  4-Listar todos")
        print("5-Relatório por valor  6-Atender próximo (fila)  7-Ver fila")
        print("0-Voltar")
        opcao = input("Opção: ").strip()
        try:
            if opcao == "1":
                cliente = input("Cliente: ")
                tipo = input(f"Tipo {list(PESO_PRIORIDADE)}: ")
                itens = []
                print("Informe os itens (código em branco para terminar)")
                while True:
                    codigo = input("  Código do produto: ")
                    if not codigo:
                        break
                    qtd = input("  Quantidade: ")
                    itens.append((codigo, qtd))
                pedido = cadastrar_pedido(cliente, tipo, itens)
                print("Cadastrado:", texto_pedido(pedido))

            elif opcao == "2":
                numero = _para_int(input("Número do pedido: "), "Número do pedido")
                status = input(f"Novo status {STATUS_VALIDOS}: ")
                pedido = editar_status_pedido(numero, status)
                print("Atualizado:", texto_pedido(pedido))

            elif opcao == "3":
                numero = _para_int(input("Número do pedido: "), "Número do pedido")
                pedido = remover_pedido(numero)
                print("Removido:", texto_pedido(pedido))

            elif opcao == "4":
                if not len(pedidos):
                    print("Nenhum pedido cadastrado.")
                for pedido in pedidos.em_ordem():
                    print(texto_pedido(pedido))

            elif opcao == "5":
                for pedido in relatorio_pedidos_por_valor():
                    print(texto_pedido(pedido))

            elif opcao == "6":
                pedido = atender_proximo_pedido()
                print("Nenhum pedido na fila." if pedido is None else f"Foi para o preparo: {texto_pedido(pedido)}")

            elif opcao == "7":
                fila = fila_cozinha_em_ordem()
                if not fila:
                    print("Fila vazia.")
                for posicao, pedido in enumerate(fila, start=1):
                    print(f"{posicao}º - {texto_pedido(pedido)}")

            elif opcao == "0":
                break
            else:
                print("Opção inválida.")
        except ErroValidacao as erro:
            print("Erro:", erro)


def menu_historico():
    while True:
        print("\n--- HISTÓRICO (PILHA) ---")
        print("1-Ver histórico  2-Desfazer última ação  0-Voltar")
        opcao = input("Opção: ").strip()
        if opcao == "1":
            if not historico:
                print("Nenhuma ação registrada.")
            for i, acao in enumerate(reversed(historico), start=1):
                print(f"{i}. {acao['acao']}")
        elif opcao == "2":
            tipo = desfazer_ultima_acao()
            print("Nada para desfazer." if tipo is None else f"Desfeito: {tipo}")
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")


def main():
    cadastrar_produtos_iniciais()
    print("========= ERP - HAMBURGUERIA =========")
    while True:
        print("\n1-Produtos  2-Pedidos  3-Histórico  0-Sair")
        opcao = input("Opção: ").strip()
        if opcao == "1":
            menu_produtos()
        elif opcao == "2":
            menu_pedidos()
        elif opcao == "3":
            menu_historico()
        elif opcao == "0":
            print("Até mais!")
            break
        else:
            print("Opção inválida.")

if __name__ == "__main__":
    main()