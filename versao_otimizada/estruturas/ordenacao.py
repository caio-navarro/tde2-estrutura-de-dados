# -*- coding: utf-8 -*-
"""
Merge Sort implementado manualmente (divisão e conquista).

A função recebe um critério `vem_antes(a, b)` que diz se a deve ficar antes
de b. Devolve uma lista nova, sem alterar a original, como fazia o
ordenar_por_insercao da Parte 1.
"""

def merge_sort(itens, vem_antes):
    v = list(itens)
    if len(v) < 2:
        return v
    aux = [None] * len(v)          # buffer unico, reaproveitado em todas as mesclagens
    _ordenar(v, aux, 0, len(v), vem_antes)
    return v


def _ordenar(v, aux, ini, fim, vem_antes):
    # caso base: 0 ou 1 elemento ja esta ordenado
    if fim - ini < 2:
        return
    meio = (ini + fim) // 2
    _ordenar(v, aux, ini, meio, vem_antes)
    _ordenar(v, aux, meio, fim, vem_antes)
    _mesclar(v, aux, ini, meio, fim, vem_antes)


def _mesclar(v, aux, ini, meio, fim, vem_antes):
    i = ini
    j = meio
    k = ini
    while i < meio and j < fim:
        if vem_antes(v[j], v[i]):
            aux[k] = v[j]
            j += 1
        else:
            aux[k] = v[i]
            i += 1
        k += 1
    while i < meio:
        aux[k] = v[i]
        i += 1
        k += 1
    while j < fim:
        aux[k] = v[j]
        j += 1
        k += 1
    for k in range(ini, fim):
        v[k] = aux[k]
