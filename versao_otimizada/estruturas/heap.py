# -*- coding: utf-8 -*-
"""
Heap binário de mínimo e a fila de prioridade da cozinha (Parte 2).

O heap é guardado em uma lista usada como vetor: o filho esquerdo do índice i
fica em 2i+1, o direito em 2i+2 e o pai em (i-1)//2.

A fila da cozinha precisa também remover um pedido qualquer (cancelamento).
Em vez de procurar o pedido dentro do heap, marcamos a entrada como inativa
(remoção preguiçosa) e ela é descartada quando chega ao topo. Para achar a
entrada de um número de pedido em O(log n) usamos uma AVL de índice.
"""

from estruturas.avl import ArvoreAVL


class Entrada:
    def __init__(self, peso, chegada, pedido):
        self.peso = peso
        self.chegada = chegada
        self.pedido = pedido
        self.ativa = True


def _antes(a, b):
    if a.peso != b.peso:
        return a.peso < b.peso
    return a.chegada < b.chegada


def _subir(v, i):
    while i > 0:
        pai = (i - 1) // 2
        if _antes(v[i], v[pai]):
            v[i], v[pai] = v[pai], v[i]
            i = pai
        else:
            break


def _descer(v, i, n):
    while True:
        esq = 2 * i + 1
        dir = esq + 1
        menor = i
        if esq < n and _antes(v[esq], v[menor]):
            menor = esq
        if dir < n and _antes(v[dir], v[menor]):
            menor = dir
        if menor == i:
            break
        v[i], v[menor] = v[menor], v[i]
        i = menor


def _extrair_minimo(v):
    topo = v[0]
    ultimo = v.pop()
    if v:
        v[0] = ultimo
        _descer(v, 0, len(v))
    return topo


class FilaPrioridade:
    def __init__(self):
        self._heap = []
        self._indice = ArvoreAVL()   
        self._ativos = 0

    def __len__(self):
        return self._ativos

    def entrar(self, pedido, peso):
        entrada = Entrada(peso, pedido["chegada"], pedido)
        self._heap.append(entrada)
        _subir(self._heap, len(self._heap) - 1)
        self._indice.inserir(pedido["numero"], entrada)
        self._ativos += 1

    def remover(self, numero):
        entrada = self._indice.remover(numero)
        if entrada is None:
            return False
        entrada.ativa = False
        self._ativos -= 1
        if len(self._heap) > 32 and self._ativos * 2 < len(self._heap):
            self._compactar()
        return True

    def atender(self):
        while self._heap:
            entrada = _extrair_minimo(self._heap)
            if entrada.ativa:
                self._indice.remover(entrada.pedido["numero"])
                self._ativos -= 1
                return entrada.pedido
        return None

    def em_ordem(self):
        copia = list(self._heap)
        saida = []
        while copia:
            entrada = _extrair_minimo(copia)
            if entrada.ativa:
                saida.append((entrada.peso, entrada.pedido))
        return saida

    def _compactar(self):
        self._heap = [e for e in self._heap if e.ativa]
        n = len(self._heap)
        for i in range(n // 2 - 1, -1, -1):
            _descer(self._heap, i, n)
