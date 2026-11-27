# Teste diferencial: mesma sequência aleatória de operações nas duas versões.
import importlib.util, os, random, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
def carregar(nome, pasta):
    sys.path.insert(0, os.path.join(RAIZ, pasta))
    spec = importlib.util.spec_from_file_location(nome, os.path.join(RAIZ, pasta, "erp_hamburgueria.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    sys.path.pop(0); return m

def estado(m, otim):
    if otim:
        prods = [n.valor for n in sorted(m.produtos.nos_em_ordem(), key=lambda n: n.seq)]
        peds = [n.valor for n in sorted(m.pedidos.nos_em_ordem(), key=lambda n: n.seq)]
        m.produtos.verificar(); m.pedidos.verificar()
    else:
        prods, peds = m.produtos, m.pedidos
    return (prods, peds, m.historico, m.fila_fila() if False else m.fila_cozinha_em_ordem(),
            m.relatorio_produtos_por_preco(), m.relatorio_produtos_por_preco(True),
            m.relatorio_pedidos_por_valor(), m.relatorio_pedidos_por_valor(False))

def chamar(m, op, args):
    try: return ("ok", getattr(m, op)(*args))
    except m.ErroValidacao as e: return ("erro", str(e))

def rodar(seed, passos):
    b = carregar("base", "versao_base"); o = carregar("otim", "versao_otimizada")
    b.resetar(); o.resetar(); rnd = random.Random(seed)
    for passo in range(passos):
        r = rnd.random(); cod = str(rnd.randint(1, 30))
        if r < .25: op, a = "cadastrar_produto", (cod, "P"+cod, rnd.choice(b.CATEGORIAS_VALIDAS+["x"]), rnd.choice([5, 7.5, 10, 10, -1, "abc"]), rnd.choice([0, 5, 50, "z"]))
        elif r < .32: op, a = "editar_produto", (cod, rnd.choice([None, "N"]), rnd.choice([None, "lanche", "ruim"]), rnd.choice([None, "", 3, 10, "q"]), rnd.choice([None, 4, -2]))
        elif r < .38: op, a = "remover_produto", (cod,)
        elif r < .60: op, a = "cadastrar_pedido", ("c", rnd.choice(["mesa", "delivery"]), [(str(rnd.randint(1, 30)), rnd.randint(0, 3)) for _ in range(rnd.randint(0, 3))])
        elif r < .66: op, a = "editar_status_pedido", (rnd.randint(1, 20), rnd.choice(b.STATUS_VALIDOS))
        elif r < .72: op, a = "remover_pedido", (rnd.randint(1, 20),)
        elif r < .82: op, a = "atender_proximo_pedido", ()
        else: op, a = "desfazer_ultima_acao", ()
        rb, ro = chamar(b, op, a), chamar(o, op, a)
        assert rb == ro, (seed, passo, op, a, rb, ro)
        assert estado(b, False) == estado(o, True), (seed, passo, op)
    return True

if __name__ == "__main__":
    for seed in range(40): rodar(seed, 400)
    print("OK: 40 sequências x 400 operações idênticas nas duas versões (estado, relatórios, fila e desfazer).")
    # AVL e ordenação contra referência
    sys.path.insert(0, os.path.join(RAIZ, "versao_otimizada"))
    from estruturas.avl import ArvoreAVL; from estruturas.ordenacao import merge_sort
    rnd = random.Random(1); t = ArvoreAVL(); ref = {}
    for i in range(20000):
        k = rnd.randint(0, 2000)
        if rnd.random() < .55: assert t.inserir(k, k) == (k not in ref); ref.setdefault(k, k)
        else: assert t.remover(k) == ref.pop(k, None)
        if i % 500 == 0: t.verificar()
    t.verificar(); assert t.em_ordem() == sorted(ref)
    for n in (0, 1, 2, 17, 500):
        v = [rnd.randint(0, 20) for _ in range(n)]
        assert merge_sort(v, lambda a, b: a < b) == sorted(v)
    print("OK: AVL (inserção/remoção/invariantes) e Merge Sort conferidos contra referência.")
