# -*- coding: utf-8 -*-

"""Arvore AVL implementada manualmente (Parte 2).
cada nó guarda uma chave, o registro, a altura da subarvore e um
numero de sequencia. o seq registra a ordem em que o registro entrou na
arvore e serve so para desempatar relatorios."""

class No:
    def __init__(self, chave, valor, seq):
        self.chave = chave
        self.valor = valor
        self.seq = seq
        self.altura = 1
        self.esq = None
        self.dir = None


def _altura(no):
    return no.altura if no is not None else 0


def _fator_balanceamento(no):
    return _altura(no.esq) - _altura(no.dir)


def _atualizar_altura(no):
    ae = _altura(no.esq)
    ad = _altura(no.dir)
    no.altura = 1 + (ae if ae > ad else ad)


def _rotacao_direita(y):
    """
          y                x
         / \\              / \\
        x   C    ->      A   y
       / \\                  / \\
      A   B                B   C
    """
    x = y.esq
    y.esq = x.dir
    x.dir = y
    _atualizar_altura(y)
    _atualizar_altura(x)
    return x


def _rotacao_esquerda(x):
    y = x.dir
    x.dir = y.esq
    y.esq = x
    _atualizar_altura(x)
    _atualizar_altura(y)
    return y


def _balancear(no):
    _atualizar_altura(no)
    fb = _fator_balanceamento(no)

    if fb > 1:                                   # pesada à esquerda
        if _fator_balanceamento(no.esq) < 0:     # caso esquerda-direita
            no.esq = _rotacao_esquerda(no.esq)
        return _rotacao_direita(no)

    if fb < -1:                                  # pesada à direita
        if _fator_balanceamento(no.dir) > 0:     # caso direita-esquerda
            no.dir = _rotacao_direita(no.dir)
        return _rotacao_esquerda(no)

    return no


class ArvoreAVL:
    def __init__(self):
        self.raiz = None
        self.tamanho = 0
        self._proximo_seq = 0
        self._achou = False
        self._removido = None

    def __len__(self):
        return self.tamanho

    # ---------- busca ----------
    def buscar(self, chave):

        no = self.raiz
        while no is not None:
            if chave < no.chave:
                no = no.esq
            elif chave > no.chave:
                no = no.dir
            else:
                return no.valor
        return None

    def buscar_com_caminho(self, chave):
        caminho = []
        no = self.raiz
        while no is not None:
            caminho.append(no.chave)
            if chave < no.chave:
                no = no.esq
            elif chave > no.chave:
                no = no.dir
            else:
                return no.valor, caminho
        return None, caminho

    # ---------- inserção ----------
    def inserir(self, chave, valor):
        self._achou = False
        self.raiz = self._inserir(self.raiz, chave, valor, self._proximo_seq + 1)
        if self._achou:
            return False
        self._proximo_seq += 1
        self.tamanho += 1
        return True

    def _inserir(self, no, chave, valor, seq):
        if no is None:
            return No(chave, valor, seq)
        if chave < no.chave:
            no.esq = self._inserir(no.esq, chave, valor, seq)
        elif chave > no.chave:
            no.dir = self._inserir(no.dir, chave, valor, seq)
        else:
            self._achou = True          
            return no
        return _balancear(no)

    # ---------- remoção ----------
    def remover(self, chave):
        self._removido = None
        self.raiz = self._remover(self.raiz, chave)
        if self._removido is None:
            return None
        self.tamanho -= 1
        return self._removido

    def _remover(self, no, chave):
        if no is None:
            return None
        if chave < no.chave:
            no.esq = self._remover(no.esq, chave)
        elif chave > no.chave:
            no.dir = self._remover(no.dir, chave)
        else:
            self._removido = no.valor
            if no.esq is None:
                return no.dir
            if no.dir is None:
                return no.esq
            sucessor = no.dir
            while sucessor.esq is not None:
                sucessor = sucessor.esq
            guardado = self._removido
            no.chave = sucessor.chave
            no.valor = sucessor.valor
            no.seq = sucessor.seq
            no.dir = self._remover(no.dir, sucessor.chave)
            self._removido = guardado
        return _balancear(no)

    def nos_em_ordem(self):
        saida = []
        self._em_ordem(self.raiz, saida)
        return saida

    def _em_ordem(self, no, saida):
        if no is not None:
            self._em_ordem(no.esq, saida)
            saida.append(no)
            self._em_ordem(no.dir, saida)

    def em_ordem(self):
        return [no.valor for no in self.nos_em_ordem()]

    def pre_ordem(self):
        saida = []
        self._pre_ordem(self.raiz, 0, saida)
        return saida

    def _pre_ordem(self, no, nivel, saida):
        if no is not None:
            saida.append((nivel, no.valor))
            self._pre_ordem(no.esq, nivel + 1, saida)
            self._pre_ordem(no.dir, nivel + 1, saida)

    def pos_ordem(self):
        saida = []
        self._pos_ordem(self.raiz, 0, saida)
        return saida

    def _pos_ordem(self, no, nivel, saida):
        if no is not None:
            self._pos_ordem(no.esq, nivel + 1, saida)
            self._pos_ordem(no.dir, nivel + 1, saida)
            saida.append((nivel, no.valor))
    def altura(self):
        return _altura(self.raiz)

    def verificar(self):
        def conferir(no, minimo, maximo):
            if no is None:
                return 0
            if minimo is not None and not no.chave > minimo:
                raise AssertionError("violou a ordem da BST")
            if maximo is not None and not no.chave <= maximo:
                raise AssertionError("violou a ordem da BST")
            he = conferir(no.esq, minimo, no.chave)
            hd = conferir(no.dir, no.chave, maximo)
            if no.altura != 1 + max(he, hd):
                raise AssertionError("altura armazenada incorreta")
            if abs(he - hd) > 1:
                raise AssertionError("nó desbalanceado")
            return no.altura
        conferir(self.raiz, None, None)
