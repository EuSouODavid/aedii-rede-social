class OrdenadorSocial:
    """[SOCIAL-26] Merge Sort O(n log n) para ranking de usuários por engajamento."""

    @staticmethod
    def _merge(esq: list, dir: list) -> list:
        """[SOCIAL-26] Merge de duas listas ordenadas; criterio: (-engajamento, usuario)."""
        resultado = []
        i = j = 0
        while i < len(esq) and j < len(dir):
            # esq[i] e dir[j] são tuplas: (engajamento, usuario, dados_extras)
            # Ordena por engajamento DESC (maior primeiro), depois usuario ASC
            if esq[i][0] > dir[j][0]:
                resultado.append(esq[i])
                i += 1
            elif esq[i][0] < dir[j][0]:
                resultado.append(dir[j])
                j += 1
            else:
                # Empate no engajamento: usuario alfabético (ASC)
                if esq[i][1] <= dir[j][1]:
                    resultado.append(esq[i])
                    i += 1
                else:
                    resultado.append(dir[j])
                    j += 1
        # Adiciona restantes
        while i < len(esq):
            resultado.append(esq[i])
            i += 1
        while j < len(dir):
            resultado.append(dir[j])
            j += 1
        return resultado

    def social_merge_sort(self, lista: list) -> list:
        """[SOCIAL-26] Merge Sort recursivo; retorna nova lista ordenada (não modifica original)."""
        if len(lista) <= 1:
            return lista[:]
        meio = len(lista) // 2
        esq = self.social_merge_sort(lista[:meio])
        dir = self.social_merge_sort(lista[meio:])
        return self._merge(esq, dir)