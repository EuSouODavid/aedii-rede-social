# Atividade Final AED II: Rede Social 
###### Revisado e embelezado pelo meu amigão claude
---

## 1. O que foi feito

Todas as 6 funcionalidades obrigatórias (itens 3.1 a 3.6) foram implementadas e testadas:

| Funcionalidade | Comando | Status |
|----------------|---------|--------|
| 3.1 Busca de usuário | `BUSCAR @usuario` | ✅ Completa |
| 3.2 Sugestão de amigos | `SUGERIR @usuario k` | ✅ Completa |
| 3.3 Detecção de comunidades | `COMUNIDADES` | ✅ Completa |
| 3.4 Posts por intervalo de datas | `POSTS_ENTRE data1 data2` | ✅ Completa |
| 3.5 Top seguidos / Top curtidos | `TOP_SEGUIDOS k` / `TOP_CURTIDOS k` | ✅ Completa |
| 3.6 Ranking por engajamento | `RANKING` | ✅ Completa |


## 2. Como foi feito

### Organização do código (`py/`)

| Arquivo | Classe principal | Responsabilidade |
|---------|------------------|------------------|
| `tabela_hash.py` | `TabelaDispersaSocial` | Tabela hash com encadeamento externo para busca O(1) de usuários por `@usuario` |
| `grafo.py` | `GrafoSocial` | Lista de adjacência dupla (dirigida para segue/seguidores; não-dirigida para comunidades) + BFS/DFS próprios |
| `heap.py` | `MonteSocial` | Heap array-based configurável (max-heap para TOP_*; min-heap de tamanho k para SUGERIR) |
| `avl.py` | `ArvoreAVLSocial`, `NoArvoreSocial` | Árvore AVL auto-balanceada indexando posts por data + range query podada |
| `ordenacao.py` | `OrdenadorSocial` | Merge Sort O(n log n) estável para ranking (engajamento DESC, @usuario ASC) |
| `main.py` | — | Carrega CSVs via `aedlib`, instancia estruturas, processa comandos interativos |

### Fluxo de inicialização (`main.py` → `social_carregar_e_preparar`)

1. Carrega 3 CSVs (`usuarios.csv`, `seguidores.csv`, `posts.csv`) via `aedlib.social_carregar_dados()`
2. Cria mapa `id (string) → índice 0..n-1`
3. Popula `TabelaDispersaSocial` com todos os usuários (chave = `@usuario`)
4. Constrói `GrafoSocial` com 15.000 arestas dirigidas + não-dirigidas
5. Insere 20.000 posts na `ArvoreAVLSocial` (chave = data `AAAA-MM-DD`)
6. Prepara array `posts_por_autor` para soma de curtidas no ranking

---

## 3. Escolhas tomadas e por quê

### Tabela Hash (`TabelaDispersaSocial`)
- **Função hash**: Polinomial rolling (base 31, módulo primo 4001). Simples, boa distribuição para strings curtas como `@usuario`.
- **Tratamento de colisões**: Encadeamento externo (lista de listas `[chave, valor]`). Fácil de implementar, sem clustering primário.
- **Tamanho da tabela**: 4001 (primo ≈ 2× n_usuários = 2000). Fator de carga ~0.5 → poucas colisões, busca O(1) amortizado.

### Árvore AVL (`ArvoreAVLSocial`)
- **Por que AVL e não lista ordenada?** Inserção de 20.000 posts: lista ordenada seria O(n²) = 400M ops; AVL garante O(n log n) ≈ 300k ops. Consulta por intervalo em AVL poda ramos (O(log n + k) vs O(n) da lista).
- **Rotações**: Implementadas 4 casos (LL, LR, RR, RL) via `_balancear` chamado após cada inserção recursiva.
- **Range query**: `_buscar_intervalo_rec` faz poda: se `chave < inicio` só desce à direita; se `chave > fim` só à esquerda; senão in-order (esq, atual, dir).

### Heap (`MonteSocial`)
- **Max-heap** para `TOP_SEGUIDOS` e `TOP_CURTIDOS`: extrai o maior k vezes → O(k log n).
- **Min-heap de tamanho k** para `SUGERIR`: mantém apenas os k melhores candidatos enquanto itera; se heap > k, remove o menor (topo da min-heap). Complexidade O(m log k) onde m = candidatos, muito melhor que O(m log m) para k << m.
- **Implementação única** com flag `eh_max` no construtor; `_comparar` inverte a lógica.

### Ordenação (`OrdenadorSocial`)
- **Merge Sort** (não Quick Sort nem Heap Sort): O(n log n) **garantido** no pior caso, **estável** (importante para desempate alfabético), e naturalmente recursivo/divide-e-conquista.
- **Chave composta**: `(-engajamento, @usuario)` → engajamento descendente, usuário ascendente.

### Grafo (`GrafoSocial`)
- **Lista de adjacência** (array de arrays): O(n + m) espaço, ideal para grafo esparso (2000 vértices, 15000 arestas).
- **Duas adjacências**: `_adj_dirigida` (segue → seguido) para graus entrada/saída; `_adj_nao_dirigida` (bidirecional) para BFS/DFS de componentes.
- **BFS iterativo** com queue própria (list + índice) para `social_componentes` e `social_bfs`; **DFS iterativo** com stack própria para `social_dfs`.
- **Componentes**: varre vértices 0..n-1, BFS nos não visitados, coleta componentes, ordena por tamanho descendente.

---

## 4. Complexidade de cada comando

| Comando | Complexidade | Justificativa |
|---------|--------------|---------------|
| `BUSCAR @usuario` | **O(1)** médio | Hash direta; colisões raras (fator carga 0.5) |
| `SUGERIR @usuario k` | **O(d² + m log k)** | d = grau do usuário; m = candidatos (vizinhos dos vizinhos ≤ d²); min-heap tamanho k |
| `COMUNIDADES` | **O(n + m)** | BFS visita cada vértice e aresta não-dirigida uma vez |
| `POSTS_ENTRE d1 d2` | **O(log n + k)** | AVL: desce até intervalo (log n) + in-order podado visitando só k resultados |
| `TOP_SEGUIDOS k` | **O(n + k log n)** | Insere n usuários na max-heap (O(n) com heapify implícito via inserções) + k extrações |
| `TOP_CURTIDOS k` | **O(p + k log p)** | p = 20.000 posts; mesma lógica |
| `RANKING` | **O(n log n)** | Merge Sort nos n usuários; cálculo de engajamento O(1) por usuário (graus + soma curtidas pré-computadas) |

*Obs: n = 2000 usuários, m = 15000 arestas, p = 20000 posts, k ≪ n.*

---

## 5. Testes feitos manualmente

### Casos de borda (conforme especificação)

| Caso | Comando | Entrada | Saída obtida |
|------|---------|---------|--------------|
| Usuário inexistente | `BUSCAR` | `@usuario_inexistente` | `Usuário @usuario_inexistente não encontrado.` |
| Usuário inexistente | `SUGERIR` | `@usuario_inexistente 5` | `Usuário @usuario_inexistente não encontrado.` |
| k > candidatos | `SUGERIR` | `@henrique_nascimento 1000` | Retorna todos os 13 candidatos ordenados, sem erro |
| k > total | `TOP_SEGUIDOS` | `TOP_SEGUIDOS 5000` | Retorna todos 2000 usuários ordenados, sem erro |
| k > total | `TOP_CURTIDOS` | `TOP_CURTIDOS 5000` | Retorna todos 20000 posts ordenados, sem erro |
| Datas invertidas | `POSTS_ENTRE` | `2025-12-31 2025-01-01` | Troca internamente; retorna 10926 posts (jan–dez 2025) |
| Intervalo sem posts | `POSTS_ENTRE` | `2020-01-01 2020-12-31` | `Posts entre 2020-01-01 e 2020-12-31: 0 encontrado(s)` |
| Usuário isolado | `SUGERIR` | `@mariana_gomes 5` | `Nenhuma sugestão disponível.` |
| Usuário isolado | `COMUNIDADES` | — | Conta 58 usuários isolados (comunidades de tamanho 1 sem arestas) |

### Testes funcionais principais

```bash
> BUSCAR @henrique_nascimento
Usuario: @henrique_nascimento
Nome: Henrique Nascimento
Data de cadastro: 2022-10-26
Segue: 10
Seguidores: 12
Posts: 8

> SUGERIR @henrique_nascimento 5
Sugestões para @henrique_nascimento (top 5):
  @andre_ferreira (5 conexões em comum)
  @andre_martins2 (5 conexões em comum)
  @gabriela_ferreira (5 conexões em comum)
  @larissa_gomes (5 conexões em comum)
  @yasmin_almeida (4 conexões em comum)

> COMUNIDADES
Comunidades: 76
  Comunidade 1: 930 usuários
  Comunidade 2: 620 usuários
  ...
Usuários isolados: 58

> POSTS_ENTRE 2025-01-01 2025-01-31
Posts entre 2025-01-01 e 2025-01-31: 986 encontrado(s)
  2025-01-01 | @quesia_almeida2 | 1 curtidas | Prova sabe livro isso viagem faculdade dados código hash heap resolver
  ... (ordem cronológica)

> TOP_SEGUIDOS 5
Top 5 mais seguidos:
  @nicolas_mendes (110 seguidores)
  @renata_pinto (109 seguidores)
  @mariana_costa (109 seguidores)
  @larissa_moreira (108 seguidores)
  @isabela_freitas3 (108 seguidores)

> TOP_CURTIDOS 5
Top 5 posts mais curtidos:
  2025-06-16 | @zeca_pinto | 2988 curtidas | De jogo de fim viagem livro café bom árvore cansado estruturas
  2025-01-17 | @ursula_martins | 1274 curtidas | Sol café finalmente ontem sabe algoritmo ruim
  ...

> RANKING
Ranking de engajamento (top 20):
  1. @zeca_pinto - engajamento: 3012 (seguidores: 7, curtidas: 2998)
  2. @ursula_martins - engajamento: 1301 (seguidores: 5, curtidas: 1291)
  ...
```

Todos os comandos executam em tempo aceitável (< 1s cada) para o volume de dados especificado (2.000 usuários, 15.000 conexões, 20.000 posts).

---

## Conclusão

A implementação atende integralmente aos requisitos dos itens 3.1 a 3.6:
- Estruturas de dados próprias (hash, AVL, heap, grafo, merge sort)
- Sem uso de `dict`, `set`, `sorted()`, `heapq`, `list.sort()` ou bibliotecas externas
- Convenções `aedlib 2.6` seguidas (nomes de classe, prefixo `social_`, tag `[SOCIAL-26]`)
- Casos de borda tratados sem crashes
- Complexidades conforme especificação teórica