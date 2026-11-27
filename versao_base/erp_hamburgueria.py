# -*- coding: utf-8 -*-

# Declaração de autoria
# Autores: [Arthur Ribeiro, Caio Navarro, Luiz Humberto]
# Declaro que este código foi desenvolvido por mim, com base no meu próprio
# entendimento e esforço. Não houve plágio ou cópia integral de terceiros.
# Ferramentas de IA, quando utilizadas, foram apenas como apoio ao aprendizado
# e não para a geração integral deste código.

produtos = [] 
pedidos = []      
historico = []      
fila_cozinha = []   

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

# 2. ALGORITMO DE BUSCA
def busca_sequencial(lista, campo, valor):
    for item in lista:
        if item[campo] == valor:
            return item
    return None


# 3. ALGORITMO DE ORDENAÇÃO 
def ordenar_por_insercao(lista, campo, decrescente=False):
    nova_lista = lista.copy()

    for i in range(1, len(nova_lista)):
        atual = nova_lista[i]
        j = i - 1

        if decrescente:
            while j >= 0 and nova_lista[j][campo] < atual[campo]:
                nova_lista[j + 1] = nova_lista[j]
                j -= 1
        else:
            while j >= 0 and nova_lista[j][campo] > atual[campo]:
                nova_lista[j + 1] = nova_lista[j]
                j -= 1

        nova_lista[j + 1] = atual

    return nova_lista


# 4. PRODUTOS (CRUD) — entidade 1
def cadastrar_produto(codigo, nome, categoria, preco, estoque):
    if not codigo or not nome:
        raise ErroValidacao("Código e nome são obrigatórios.")
    if categoria not in CATEGORIAS_VALIDAS:
        raise ErroValidacao(f"Categoria deve ser uma de: {CATEGORIAS_VALIDAS}")
    if busca_sequencial(produtos, "codigo", codigo) is not None:
        raise ErroValidacao(f"Já existe um produto com o código '{codigo}'.")

    preco = float(preco)
    estoque = int(estoque)
    if preco <= 0:
        raise ErroValidacao("Preço deve ser maior que zero.")
    if estoque < 0:
        raise ErroValidacao("Estoque não pode ser negativo.")

    produto = {"codigo": codigo, "nome": nome, "categoria": categoria,
               "preco": preco, "estoque": estoque}

    produtos.append(produto)
    historico.append({"acao": "cadastrar_produto", "dado": produto})
    return produto


def editar_produto(codigo, nome=None, categoria=None, preco=None, estoque=None):
    produto = busca_sequencial(produtos, "codigo", codigo)
    if produto is None:
        raise ErroValidacao(f"Produto '{codigo}' não encontrado.")

    dados_antes = produto.copy()

    if nome:
        produto["nome"] = nome

    if categoria:
        if categoria not in CATEGORIAS_VALIDAS:
            raise ErroValidacao(f"Categoria deve ser uma de: {CATEGORIAS_VALIDAS}")
        produto["categoria"] = categoria

    if preco not in (None, ""):
        preco = float(preco)
        if preco <= 0:
            raise ErroValidacao("Preço deve ser maior que zero.")
        produto["preco"] = preco

    if estoque not in (None, ""):
        estoque = int(estoque)
        if estoque < 0:
            raise ErroValidacao("Estoque não pode ser negativo.")
        produto["estoque"] = estoque

    historico.append({"acao": "editar_produto", "antes": dados_antes})
    return produto


def remover_produto(codigo):
    produto = busca_sequencial(produtos, "codigo", codigo)
    if produto is None:
        raise ErroValidacao(f"Produto '{codigo}' não encontrado.")

    produtos.remove(produto)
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
        quantidade = int(quantidade)
        if quantidade <= 0:
            raise ErroValidacao("A quantidade de cada item deve ser maior que zero.")

        produto = busca_sequencial(produtos, "codigo", codigo)
        if produto is None:
            raise ErroValidacao(f"Produto '{codigo}' não existe no cardápio.")

        total_pedido_do_produto = quantidade_pedida_por_codigo.get(codigo, 0) + quantidade
        if produto["estoque"] < total_pedido_do_produto:
            raise ErroValidacao(f"Estoque insuficiente de '{produto['nome']}'.")
        quantidade_pedida_por_codigo[codigo] = total_pedido_do_produto

        itens.append({"codigo": codigo, "nome": produto["nome"],
                       "qtd": quantidade, "preco": produto["preco"]})

    for codigo, quantidade_total in quantidade_pedida_por_codigo.items():
        produto = busca_sequencial(produtos, "codigo", codigo)
        produto["estoque"] -= quantidade_total

    contador_pedidos += 1
    total = sum(item["qtd"] * item["preco"] for item in itens)

    pedido = {"numero": contador_pedidos, "cliente": cliente, "tipo": tipo,
              "itens": itens, "status": "aguardando", "total": total,
              "chegada": contador_pedidos}

    pedidos.append(pedido)      
    fila_cozinha.append(pedido)  

    historico.append({"acao": "cadastrar_pedido", "dado": pedido})
    return pedido


def editar_status_pedido(numero, novo_status):
    if novo_status not in STATUS_VALIDOS:
        raise ErroValidacao(f"Status deve ser um de: {STATUS_VALIDOS}")

    pedido = busca_sequencial(pedidos, "numero", numero)
    if pedido is None:
        raise ErroValidacao(f"Pedido #{numero} não encontrado.")

    status_antes = pedido["status"]
    pedido["status"] = novo_status
    historico.append({"acao": "editar_status_pedido", "numero": numero,
                       "status_antes": status_antes})
    return pedido


def remover_pedido(numero):
    pedido = busca_sequencial(pedidos, "numero", numero)
    if pedido is None:
        raise ErroValidacao(f"Pedido #{numero} não encontrado.")

    pedidos.remove(pedido)
    _remover_da_fila(numero)
    historico.append({"acao": "remover_pedido", "dado": pedido})
    return pedido


def _remover_da_fila(numero):
    """Procura e remove um pedido da fila da cozinha pelo número."""
    for item in fila_cozinha:
        if item["numero"] == numero:
            fila_cozinha.remove(item)
            return


def atender_proximo_pedido():
    if not fila_cozinha:
        return None

    indice_escolhido = 0
    for i in range(1, len(fila_cozinha)):
        candidato = fila_cozinha[i]
        melhor = fila_cozinha[indice_escolhido]

        prioridade_candidato = (PESO_PRIORIDADE[candidato["tipo"]], candidato["chegada"])
        prioridade_melhor = (PESO_PRIORIDADE[melhor["tipo"]], melhor["chegada"])

        if prioridade_candidato < prioridade_melhor:
            indice_escolhido = i

    pedido = fila_cozinha.pop(indice_escolhido)
    pedido["status"] = "em_preparo"
    historico.append({"acao": "editar_status_pedido", "numero": pedido["numero"],
                       "status_antes": "aguardando"})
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
        produtos.remove(acao["dado"])

    elif tipo == "remover_produto":
        produtos.append(acao["dado"])

    elif tipo == "editar_produto":
        antes = acao["antes"]
        produto = busca_sequencial(produtos, "codigo", antes["codigo"])
        if produto is not None:
            produto.update(antes)

    elif tipo == "cadastrar_pedido":
        pedido = acao["dado"]
        for item in pedido["itens"]:
            produto = busca_sequencial(produtos, "codigo", item["codigo"])
            if produto is not None:
                produto["estoque"] += item["qtd"]
        if pedido in pedidos:
            pedidos.remove(pedido)
        _remover_da_fila(pedido["numero"])

    elif tipo == "remover_pedido":
        pedidos.append(acao["dado"])

    elif tipo == "editar_status_pedido":
        pedido = busca_sequencial(pedidos, "numero", acao["numero"])
        if pedido is not None:
            pedido["status"] = acao["status_antes"]

    return tipo


# 7. RELATÓRIOS
def relatorio_produtos_por_preco(decrescente=False):
    return ordenar_por_insercao(produtos, "preco", decrescente)


def relatorio_pedidos_por_valor(decrescente=True):
    return ordenar_por_insercao(pedidos, "total", decrescente)


def fila_cozinha_em_ordem():
    """
    Mostra a fila da cozinha em ordem de prioridade, sem alterá-la.
    Ordena primeiro por chegada e depois por peso de prioridade; como o
    insertion sort é estável, o resultado final é equivalente a ordenar
    diretamente pela dupla (peso, chegada).
    """
    copia = []
    for pedido in fila_cozinha:
        copia.append({**pedido, "_peso": PESO_PRIORIDADE[pedido["tipo"]]})

    copia_ordenada = ordenar_por_insercao(copia, "chegada", decrescente=False)
    copia_ordenada = ordenar_por_insercao(copia_ordenada, "_peso", decrescente=False)
    return copia_ordenada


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
        print("5-Relatório por preço  0-Voltar")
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
                if not produtos:
                    print("Nenhum produto cadastrado.")
                for produto in produtos:
                    print(texto_produto(produto))

            elif opcao == "5":
                for produto in relatorio_produtos_por_preco():
                    print(texto_produto(produto))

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
                numero = int(input("Número do pedido: "))
                status = input(f"Novo status {STATUS_VALIDOS}: ")
                pedido = editar_status_pedido(numero, status)
                print("Atualizado:", texto_pedido(pedido))

            elif opcao == "3":
                numero = int(input("Número do pedido: "))
                pedido = remover_pedido(numero)
                print("Removido:", texto_pedido(pedido))

            elif opcao == "4":
                if not pedidos:
                    print("Nenhum pedido cadastrado.")
                for pedido in pedidos:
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