class GrafoSocial:
    """[SOCIAL-26] Grafo com lista de adjacência para rede social (dirigido + não-dirigido)."""

    def __init__(self, n_vertices: int):
        """[SOCIAL-26] Inicializa grafo com n vértices (0 a n-1)."""
        self._n = n_vertices
        self._adj_dirigida = [[] for _ in range(n_vertices)]
        self._adj_nao_dirigida = [[] for _ in range(n_vertices)]

    def social_adicionar_aresta(self, u: int, v: int) -> None:
        """[SOCIAL-26] Adiciona aresta dirigida u->v e não-dirigida u<->v."""
        self._adj_dirigida[u].append(v)
        self._adj_nao_dirigida[u].append(v)
        self._adj_nao_dirigida[v].append(u)

    def social_vizinhos(self, u: int) -> list[int]:
        """[SOCIAL-26] Retorna cópia dos vizinhos na versão não-dirigida."""
        return self._adj_nao_dirigida[u][:]

    def social_vizinhos_dirigidos(self, u: int) -> list[int]:
        """[SOCIAL-26] Retorna cópia dos vizinhos na versão dirigida (saída)."""
        return self._adj_dirigida[u][:]

    def social_bfs(self, inicio: int) -> list[int]:
        """[SOCIAL-26] BFS iterativo com queue própria; retorna vértices do componente."""
        visitado = [False] * self._n
        componente = []
        queue = [inicio]
        qi = 0
        visitado[inicio] = True
        while qi < len(queue):
            u = queue[qi]
            qi += 1
            componente.append(u)
            for v in self._adj_nao_dirigida[u]:
                if not visitado[v]:
                    visitado[v] = True
                    queue.append(v)
        return componente

    def social_dfs(self, inicio: int, visitado: list[bool]) -> None:
        """[SOCIAL-26] DFS iterativo com stack própria; marca visitado in-place."""
        stack = [inicio]
        while stack:
            u = stack.pop()
            if visitado[u]:
                continue
            visitado[u] = True
            for v in self._adj_nao_dirigida[u]:
                if not visitado[v]:
                    stack.append(v)

    def social_componentes(self) -> list[list[int]]:
        """[SOCIAL-26] Retorna lista de componentes conexos (não-dirigido), ordenada por tamanho desc."""
        visitado = [False] * self._n
        componentes = []
        for u in range(self._n):
            if not visitado[u]:
                # BFS inline para compartilhar array visitado
                comp = []
                queue = [u]
                qi = 0
                visitado[u] = True
                while qi < len(queue):
                    x = queue[qi]
                    qi += 1
                    comp.append(x)
                    for v in self._adj_nao_dirigida[x]:
                        if not visitado[v]:
                            visitado[v] = True
                            queue.append(v)
                componentes.append(comp)
        componentes.sort(key=len, reverse=True)
        return componentes

    def social_grau_entrada(self, u: int) -> int:
        """[SOCIAL-26] Número de arestas dirigidas que chegam em u (seguidores)."""
        count = 0
        for adj in self._adj_dirigida:
            for v in adj:
                if v == u:
                    count += 1
        return count

    def social_grau_saida(self, u: int) -> int:
        """[SOCIAL-26] Número de arestas dirigidas que saem de u (seguidos)."""
        return len(self._adj_dirigida[u])

    def social_isolado(self, u: int) -> bool:
        """[SOCIAL-26] Verifica se vértice u tem grau 0 (isolado)."""
        return len(self._adj_dirigida[u]) == 0 and len(self._adj_nao_dirigida[u]) == 0