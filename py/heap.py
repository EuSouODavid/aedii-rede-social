class MonteSocial:
    """[SOCIAL-26] Heap array-based (max-heap ou min-heap) para top-k."""

    def __init__(self, eh_max: bool = True):
        """[SOCIAL-26] Inicializa heap vazia; eh_max=True para max-heap, False para min-heap."""
        self._heap = []
        self._eh_max = eh_max

    def social_tamanho(self) -> int:
        """[SOCIAL-26] Retorna número de elementos na heap."""
        return len(self._heap)

    def social_eh_vazia(self) -> bool:
        """[SOCIAL-26] Verifica se heap está vazia."""
        return len(self._heap) == 0

    def social_topo(self) -> tuple | None:
        """[SOCIAL-26] Retorna (prioridade, item) do topo sem remover; None se vazia."""
        if not self._heap:
            return None
        return self._heap[0]

    def _comparar(self, a: float, b: float) -> bool:
        """[SOCAL-26] Compara prioridades segundo modo (max/min)."""
        return a > b if self._eh_max else a < b

    def _sobe(self, i: int) -> None:
        """[SOCIAL-26] Sobe elemento no índice i até restaurar propriedade da heap."""
        while i > 0:
            pai = (i - 1) // 2
            if self._comparar(self._heap[i][0], self._heap[pai][0]):
                self._heap[i], self._heap[pai] = self._heap[pai], self._heap[i]
                i = pai
            else:
                break

    def _desce(self, i: int) -> None:
        """[SOCIAL-26] Desce elemento no índice i até restaurar propriedade da heap."""
        n = len(self._heap)
        while True:
            maior = i
            esq = 2 * i + 1
            dir = 2 * i + 2
            if esq < n and self._comparar(self._heap[esq][0], self._heap[maior][0]):
                maior = esq
            if dir < n and self._comparar(self._heap[dir][0], self._heap[maior][0]):
                maior = dir
            if maior != i:
                self._heap[i], self._heap[maior] = self._heap[maior], self._heap[i]
                i = maior
            else:
                break

    def social_inserir(self, prioridade: float, item: object) -> None:
        """[SOCIAL-26] Insere (prioridade, item) na heap."""
        self._heap.append((prioridade, item))
        self._sobe(len(self._heap) - 1)

    def social_extrair_topo(self) -> tuple | None:
        """[SOCIAL-26] Remove e retorna (prioridade, item) do topo; None se vazia."""
        if not self._heap:
            return None
        topo = self._heap[0]
        fim = self._heap.pop()
        if self._heap:
            self._heap[0] = fim
            self._desce(0)
        return topo

    def social_obter_todos(self) -> list[tuple]:
        """[SOCIAL-26] Retorna todos os elementos (para debug/inspeção)."""
        return self._heap[:]