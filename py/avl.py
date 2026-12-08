class NoArvoreSocial:
    """[SOCIAL-26] Nó da árvore AVL para indexar posts por data."""

    def __init__(self, chave: str, valor: object):
        """[SOCIAL-26] Inicializa nó com chave (data), valor (post), filhos e altura."""
        self.chave = chave
        self.valor = valor
        self.esq = None
        self.dir = None
        self.altura = 1


class ArvoreAVLSocial:
    """[SOCIAL-26] Árvore AVL auto-balanceada para posts com consulta por intervalo."""

    def __init__(self):
        """[SOCIAL-26] Inicializa árvore vazia."""
        self._raiz = None

    def _altura(self, no: NoArvoreSocial | None) -> int:
        """[SOCIAL-26] Retorna altura do nó (0 se None)."""
        return no.altura if no else 0

    def _fator_balanceamento(self, no: NoArvoreSocial | None) -> int:
        """[SOCIAL-26] Calcula fator de balanceamento (alt_esq - alt_dir)."""
        if not no:
            return 0
        return self._altura(no.esq) - self._altura(no.dir)

    def _atualiza_altura(self, no: NoArvoreSocial) -> None:
        """[SOCIAL-26] Atualiza altura do nó baseada nos filhos."""
        no.altura = 1 + max(self._altura(no.esq), self._altura(no.dir))

    def _rotacao_direita(self, y: NoArvoreSocial) -> NoArvoreSocial:
        """[SOCIAL-26] Rotação simples à direita (caso LL)."""
        x = y.esq
        t2 = x.dir
        x.dir = y
        y.esq = t2
        self._atualiza_altura(y)
        self._atualiza_altura(x)
        return x

    def _rotacao_esquerda(self, x: NoArvoreSocial) -> NoArvoreSocial:
        """[SOCIAL-26] Rotação simples à esquerda (caso RR)."""
        y = x.dir
        t2 = y.esq
        y.esq = x
        x.dir = t2
        self._atualiza_altura(x)
        self._atualiza_altura(y)
        return y

    def _balancear(self, no: NoArvoreSocial) -> NoArvoreSocial:
        """[SOCIAL-26] Balanceia nó aplicando rotações necessárias."""
        self._atualiza_altura(no)
        fb = self._fator_balanceamento(no)

        # Caso LL
        if fb > 1 and self._fator_balanceamento(no.esq) >= 0:
            return self._rotacao_direita(no)
        # Caso LR
        if fb > 1 and self._fator_balanceamento(no.esq) < 0:
            no.esq = self._rotacao_esquerda(no.esq)
            return self._rotacao_direita(no)
        # Caso RR
        if fb < -1 and self._fator_balanceamento(no.dir) <= 0:
            return self._rotacao_esquerda(no)
        # Caso RL
        if fb < -1 and self._fator_balanceamento(no.dir) > 0:
            no.dir = self._rotacao_direita(no.dir)
            return self._rotacao_esquerda(no)
        return no

    def social_inserir(self, chave: str, valor: object) -> None:
        """[SOCIAL-26] Insere (chave, valor) na AVL; chaves iguais vão para a direita."""
        self._raiz = self._inserir_rec(self._raiz, chave, valor)

    def _inserir_rec(self, no: NoArvoreSocial | None, chave: str, valor: object) -> NoArvoreSocial:
        if not no:
            return NoArvoreSocial(chave, valor)
        if chave < no.chave:
            no.esq = self._inserir_rec(no.esq, chave, valor)
        else:
            no.dir = self._inserir_rec(no.dir, chave, valor)
        return self._balancear(no)

    def social_buscar_intervalo(self, inicio: str, fim: str) -> list[object]:
        """[SOCIAL-26] Retorna valores com chaves em [inicio, fim] em ordem crescente (in-order podado)."""
        if inicio > fim:
            inicio, fim = fim, inicio
        resultado = []
        self._buscar_intervalo_rec(self._raiz, inicio, fim, resultado)
        return resultado

    def _buscar_intervalo_rec(self, no: NoArvoreSocial | None, inicio: str, fim: str, resultado: list) -> None:
        if not no:
            return
        if no.chave < inicio:
            # Chave menor que intervalo: só direita pode ter valores no range
            self._buscar_intervalo_rec(no.dir, inicio, fim, resultado)
        elif no.chave > fim:
            # Chave maior que intervalo: só esquerda pode ter valores no range
            self._buscar_intervalo_rec(no.esq, inicio, fim, resultado)
        else:
            # Chave dentro do intervalo: esquerda, atual, direita (in-order)
            self._buscar_intervalo_rec(no.esq, inicio, fim, resultado)
            resultado.append(no.valor)
            self._buscar_intervalo_rec(no.dir, inicio, fim, resultado)