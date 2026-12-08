"""
Atividade Final - AED II - Rede Social
"""
import aedlib
from tabela_hash import TabelaDispersaSocial
from grafo import GrafoSocial
from heap import MonteSocial
from avl import ArvoreAVLSocial
from ordenacao import OrdenadorSocial


def social_carregar_e_preparar():
    """Carrega CSVs e constrói todas as estruturas de dados."""
    usuarios, seguidores, posts = aedlib.social_carregar_dados()

    # Mapeia id (string) -> índice 0-based
    n = len(usuarios)
    id_para_idx = {}
    for i, u in enumerate(usuarios):
        id_para_idx[u[0]] = i

    # 1. Tabela hash: @usuario -> dados do usuário
    hash_usuarios = TabelaDispersaSocial(4001)
    for u in usuarios:
        # u = [id, @usuario, nome, data_cadastro]
        hash_usuarios.social_inserir(u[1], {
            'id': u[0],
            'usuario': u[1],
            'nome': u[2],
            'data_cadastro': u[3],
            'idx': id_para_idx[u[0]],
        })

    # 2. Grafo: arestas dirigidas (segue) + não-dirigidas (comunidades)
    grafo = GrafoSocial(n)
    for seg in seguidores:
        # seg = [seguidor, seguido] (ids)
        u = id_para_idx[seg[0]]
        v = id_para_idx[seg[1]]
        grafo.social_adicionar_aresta(u, v)

    # 3. AVL: posts indexados por data
    avl_posts = ArvoreAVLSocial()
    for p in posts:
        # p = [id, autor, data, curtidas, texto]
        avl_posts.social_inserir(p[2], {
            'id': p[0],
            'autor': p[1],
            'data': p[2],
            'curtidas': int(p[3]),
            'texto': p[4],
        })

    # 4. Contadores para ranking
    # posts por autor (para somar curtidas)
    posts_por_autor = [[] for _ in range(n)]
    for p in posts:
        autor_idx = id_para_idx[p[1]]
        posts_por_autor[autor_idx].append(int(p[3]))

    return {
        'usuarios': usuarios,
        'seguidores': seguidores,
        'posts': posts,
        'id_para_idx': id_para_idx,
        'hash_usuarios': hash_usuarios,
        'grafo': grafo,
        'avl_posts': avl_posts,
        'posts_por_autor': posts_por_autor,
        'n': n,
    }


def cmd_buscar(ctx, args):
    """BUSCAR @usuario"""
    if len(args) != 2:
        print("Uso: BUSCAR @usuario")
        return
    usuario = args[1]
    dados = ctx['hash_usuarios'].social_buscar(usuario)
    if not dados:
        print(f"Usuário {usuario} não encontrado.")
        return

    idx = dados['idx']
    grafo = ctx['grafo']
    posts_autor = ctx['posts_por_autor'][idx]

    print(f"Usuario: {dados['usuario']}")
    print(f"Nome: {dados['nome']}")
    print(f"Data de cadastro: {dados['data_cadastro']}")
    print(f"Segue: {grafo.social_grau_saida(idx)}")
    print(f"Seguidores: {grafo.social_grau_entrada(idx)}")
    print(f"Posts: {len(posts_autor)}")


def cmd_sugerir(ctx, args):
    """SUGERIR @usuario k"""
    if len(args) != 3:
        print("Uso: SUGERIR @usuario k")
        return
    usuario = args[1]
    try:
        k = int(args[2])
    except ValueError:
        print("k deve ser um número inteiro.")
        return

    dados = ctx['hash_usuarios'].social_buscar(usuario)
    if not dados:
        print(f"Usuário {usuario} não encontrado.")
        return

    idx = dados['idx']
    grafo = ctx['grafo']

    # Quem o usuário segue (saída)
    segue = set(grafo.social_vizinhos_dirigidos(idx))
    # Candidatos: vizinhos dos vizinhos (distância 2 no grafo não-dirigido)
    candidatos_contagem = {}
    for viz in grafo.social_vizinhos(idx):
        for viz2 in grafo.social_vizinhos(viz):
            if viz2 == idx or viz2 in segue:
                continue
            candidatos_contagem[viz2] = candidatos_contagem.get(viz2, 0) + 1

    if not candidatos_contagem:
        print("Nenhuma sugestão disponível.")
        return

    # Heap min-heap de tamanho k para top-k
    heap = MonteSocial(eh_max=False)
    for cand_idx, count in candidatos_contagem.items():
        heap.social_inserir(count, cand_idx)
        if heap.social_tamanho() > k:
            heap.social_extrair_topo()

    # Extrai e ordena desc
    sugestoes = []
    while not heap.social_eh_vazia():
        count, cand_idx = heap.social_extrair_topo()
        # Busca @usuario do candidato
        for u in ctx['usuarios']:
            if ctx['id_para_idx'][u[0]] == cand_idx:
                sugestoes.append((count, u[1]))
                break
    sugestoes.sort(key=lambda x: (-x[0], x[1]))

    print(f"Sugestões para {usuario} (top {k}):")
    for count, cand_usuario in sugestoes:
        print(f"  {cand_usuario} ({count} conexões em comum)")


def cmd_comunidades(ctx, args):
    """COMUNIDADES"""
    grafo = ctx['grafo']
    componentes = grafo.social_componentes()

    isolados = 0
    for comp in componentes:
        if len(comp) == 1 and grafo.social_isolado(comp[0]):
            isolados += 1

    print(f"Comunidades: {len(componentes)}")
    for i, comp in enumerate(componentes, 1):
        print(f"  Comunidade {i}: {len(comp)} usuários")
    print(f"Usuários isolados: {isolados}")


def cmd_posts_entre(ctx, args):
    """POSTS_ENTRE data1 data2"""
    if len(args) != 3:
        print("Uso: POSTS_ENTRE data1 data2 (formato AAAA-MM-DD)")
        return
    data1, data2 = args[1], args[2]

    posts = ctx['avl_posts'].social_buscar_intervalo(data1, data2)

    print(f"Posts entre {data1} e {data2}: {len(posts)} encontrado(s)")
    for p in posts:
        # Busca @usuario pelo autor id
        autor_usuario = None
        for u in ctx['usuarios']:
            if u[0] == p['autor']:
                autor_usuario = u[1]
                break
        print(f"  {p['data']} | @{autor_usuario} | {p['curtidas']} curtidas | {p['texto']}")


def cmd_top_seguidos(ctx, args):
    """TOP_SEGUIDOS k"""
    if len(args) != 2:
        print("Uso: TOP_SEGUIDOS k")
        return
    try:
        k = int(args[1])
    except ValueError:
        print("k deve ser um número inteiro.")
        return

    grafo = ctx['grafo']
    heap = MonteSocial(eh_max=True)

    for i in range(ctx['n']):
        seguidores_count = grafo.social_grau_entrada(i)
        if seguidores_count > 0:
            # Busca @usuario
            usuario = ctx['usuarios'][i][1]
            heap.social_inserir(seguidores_count, usuario)

    print(f"Top {k} mais seguidos:")
    count = 0
    while not heap.social_eh_vazia() and count < k:
        seg_count, usuario = heap.social_extrair_topo()
        print(f"  {usuario} ({seg_count} seguidores)")
        count += 1


def cmd_top_curtidos(ctx, args):
    """TOP_CURTIDOS k"""
    if len(args) != 2:
        print("Uso: TOP_CURTIDOS k")
        return
    try:
        k = int(args[1])
    except ValueError:
        print("k deve ser um número inteiro.")
        return

    # posts do CSV: [id, autor, data, curtidas, texto]
    posts = ctx['posts']
    heap = MonteSocial(eh_max=True)

    for p in posts:
        curtidas = int(p[3])
        autor_id = p[1]
        data = p[2]
        texto = p[4]
        # Busca @usuario pelo autor id
        autor_usuario = None
        for u in ctx['usuarios']:
            if u[0] == autor_id:
                autor_usuario = u[1]
                break
        heap.social_inserir(curtidas, (data, autor_usuario, texto))

    print(f"Top {k} posts mais curtidos:")
    count = 0
    while not heap.social_eh_vazia() and count < k:
        curtidas, (data, autor, texto) = heap.social_extrair_topo()
        print(f"  {data} | @{autor} | {curtidas} curtidas | {texto}")
        count += 1


def cmd_ranking(ctx, args):
    """RANKING"""
    grafo = ctx['grafo']
    posts_por_autor = ctx['posts_por_autor']
    ordenador = OrdenadorSocial()

    ranking_data = []
    for i in range(ctx['n']):
        seguidores = grafo.social_grau_entrada(i)
        soma_curtidas = sum(posts_por_autor[i])
        engajamento = seguidores * 2 + soma_curtidas
        usuario = ctx['usuarios'][i][1]
        ranking_data.append((engajamento, usuario, {'idx': i, 'seguidores': seguidores, 'curtidas': soma_curtidas}))

    ordenado = ordenador.social_merge_sort(ranking_data)

    print("Ranking de engajamento (top 20):")
    for pos, (eng, user, extra) in enumerate(ordenado[:20], 1):
        print(f"  {pos}. @{user} - engajamento: {eng} (seguidores: {extra['seguidores']}, curtidas: {extra['curtidas']})")


def main():
    print("Carregando dados...")
    ctx = social_carregar_e_preparar()
    print(f"Usuários carregados:  {ctx['n']}")
    print(f"Conexões carregadas:  {len(ctx['seguidores'])}")
    print(f"Posts carregados:     {len(ctx['posts'])}")
    print()
    print("Comandos disponíveis:")
    print("  BUSCAR @usuario")
    print("  SUGERIR @usuario k")
    print("  COMUNIDADES")
    print("  POSTS_ENTRE data1 data2")
    print("  TOP_SEGUIDOS k")
    print("  TOP_CURTIDOS k")
    print("  RANKING")
    print("  SAIR")
    print()

    comandos = {
        'BUSCAR': cmd_buscar,
        'SUGERIR': cmd_sugerir,
        'COMUNIDADES': cmd_comunidades,
        'POSTS_ENTRE': cmd_posts_entre,
        'TOP_SEGUIDOS': cmd_top_seguidos,
        'TOP_CURTIDOS': cmd_top_curtidos,
        'RANKING': cmd_ranking,
    }

    while True:
        try:
            entrada = input("> ").strip()
        except EOFError:
            break
        if not entrada:
            continue
        partes = entrada.split()
        cmd = partes[0].upper()
        if cmd == 'SAIR':
            break
        if cmd in comandos:
            comandos[cmd](ctx, partes)
        else:
            print(f"Comando desconhecido: {cmd}")
        print()


if __name__ == "__main__":
    main()