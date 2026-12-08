class TabelaDispersaSocial:
    """[SOCIAL-26] Tabela hash com encadeamento externo para usuários."""

    def __init__(self, tamanho: int = 4001):
        """[SOCIAL-26] Inicializa tabela com tamanho primo (default 4001)."""
        self._tamanho = tamanho
        self._tabela = [[] for _ in range(tamanho)]

    def _social_hash(self, chave: str) -> int:
        """[SOCIAL-26] Função hash polinomial rolling base 31 módulo tamanho."""
        h = 0
        for c in chave:
            h = (h * 31 + ord(c)) % self._tamanho
        return h

    def social_inserir(self, chave: str, valor: object) -> None:
        """[SOCIAL-26] Insere ou atualiza par chave-valor na tabela."""
        idx = self._social_hash(chave)
        bucket = self._tabela[idx]
        for par in bucket:
            if par[0] == chave:
                par[1] = valor
                return
        bucket.append([chave, valor])

    def social_buscar(self, chave: str) -> object | None:
        """[SOCIAL-26] Busca valor por chave; retorna None se não existir."""
        idx = self._social_hash(chave)
        bucket = self._tabela[idx]
        for par in bucket:
            if par[0] == chave:
                return par[1]
        return None

    def social_remover(self, chave: str) -> bool:
        """[SOCIAL-26] Remove chave se existir; retorna True se removeu."""
        idx = self._social_hash(chave)
        bucket = self._tabela[idx]
        for i, par in enumerate(bucket):
            if par[0] == chave:
                bucket.pop(i)
                return True
        return False