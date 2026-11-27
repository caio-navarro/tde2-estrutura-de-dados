import json, os, random, statistics as st, sys, time
from teste_equivalencia import carregar
B = carregar("base", "versao_base"); O = carregar("otim", "versao_otimizada")
TAM = [100, 1000, 10000]; CEN = ["aleatorio", "ordenado", "inverso"]; REPS = 5; M = 100

def dados(n, cen):
    r = random.Random(42)
    precos = [round(r.uniform(1, 100), 2) for _ in range(n)]
    if cen == "ordenado": precos = sorted(precos)
    if cen == "inverso": precos = sorted(precos, reverse=True)
    cods = [f"{i:06d}" for i in range(n)]
    if cen == "aleatorio": r.shuffle(cods)
    if cen == "inverso": cods = cods[::-1]
    tipos = [r.choice(["mesa", "delivery"]) for _ in range(n)]
    if cen == "ordenado": tipos = sorted(tipos)            # delivery primeiro
    if cen == "inverso": tipos = sorted(tipos, reverse=True)
    amostra = r.sample(cods, M if n >= M else n)
    return cods, precos, tipos, amostra

def t(f):
    a = time.perf_counter(); f(); return (time.perf_counter() - a) * 1000

def medir(m, n, cen):
    cods, precos, tipos, amostra = dados(n, cen)
    res = {}; m.resetar()
    def ins():
        for c, p in zip(cods, precos): m.cadastrar_produto(c, "P"+c, "lanche", p, 10**9)
    res["insercao"] = t(ins)
    res["busca_existente"] = t(lambda: [m.produtos_busca(c) for c in amostra])
    res["busca_inexistente"] = t(lambda: [m.produtos_busca("X"+c) for c in amostra])
    res["listagem_ordenada"] = t(lambda: m.relatorio_produtos_por_preco())
    def rem():
        for c in amostra: m.remover_produto(c)
    res["remocao"] = t(rem)
    m.resetar()
    for c in cods[:5]: m.cadastrar_produto(c, "P"+c, "lanche", 5, 10**9)
    def ped():
        for tp in tipos: m.cadastrar_pedido("c", tp, [(cods[0], 1)])
    res["cadastro_pedidos"] = t(ped)
    res["fila_em_ordem"] = t(lambda: m.fila_cozinha_em_ordem())
    res["atender_x100"] = t(lambda: [m.atender_proximo_pedido() for _ in range(M)])
    return res

B.produtos_busca = lambda c: next((p for p in B.produtos if p["codigo"] == c), None) if False else B.busca_sequencial(B.produtos, "codigo", c)
O.produtos_busca = lambda c: O.produtos.buscar(c)
out = {}
for n in TAM:
    for cen in CEN:
        for nome, m in (("base", B), ("otim", O)):
            rs = [medir(m, n, cen) for _ in range(REPS)]
            out[f"{nome}|{n}|{cen}"] = {k: [r[k] for r in rs] for k in rs[0]}
        print(n, cen, flush=True)
        json.dump(out, open("resultados.json", "w"))
