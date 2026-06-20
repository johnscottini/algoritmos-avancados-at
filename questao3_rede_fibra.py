ARESTAS = [
    ("Coruna", "Vigo", 171),
    ("Coruna", "Valladolid", 455),
    ("Vigo", "Valladolid", 356),
    ("Oviedo", "Bilbao", 304),
    ("Oviedo", "Valladolid", 280),
    ("Bilbao", "Valladolid", 395),
    ("Bilbao", "Zaragoza", 324),
    ("Bilbao", "Madrid", 325),
    ("Zaragoza", "Barcelona", 296),
    ("Barcelona", "Gerona", 100),
    ("Valladolid", "Madrid", 193),
    ("Madrid", "Badajoz", 403),
    ("Madrid", "Jaen", 335),
    ("Madrid", "Albacete", 251),
    ("Madrid", "Valencia", 349),
    ("Albacete", "Valencia", 191),
    ("Albacete", "Murcia", 150),
    ("Albacete", "Jaen", 66),
    ("Valencia", "Murcia", 241),
    ("Jaen", "Sevilla", 242),
    ("Jaen", "Granada", 256),
    ("Granada", "Murcia", 278),
    ("Sevilla", "Cadiz", 125),
]

GRAU_MAXIMO_PADRAO = 3
GRAU_MAXIMO_MADRID = 4


def grau_maximo(cidade):
    return GRAU_MAXIMO_MADRID if cidade == "Madrid" else GRAU_MAXIMO_PADRAO


class UnionFind:
    def __init__(self, elementos):
        self._pai = {e: e for e in elementos}
        self._rank = {e: 0 for e in elementos}

    def find(self, x):
        while self._pai[x] != x:
            self._pai[x] = self._pai[self._pai[x]]
            x = self._pai[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self._rank[ra] < self._rank[rb]:
            ra, rb = rb, ra
        self._pai[rb] = ra
        if self._rank[ra] == self._rank[rb]:
            self._rank[ra] += 1
        return True


def construir_arvore_grau_limitado(arestas):
    cidades = set()
    for u, v, _ in arestas:
        cidades.add(u)
        cidades.add(v)

    uf = UnionFind(cidades)
    grau_atual = {c: 0 for c in cidades}
    arvore = []

    for u, v, peso in sorted(arestas, key=lambda a: a[2]):
        if uf.find(u) == uf.find(v):
            continue
        if grau_atual[u] >= grau_maximo(u) or grau_atual[v] >= grau_maximo(v):
            continue
        uf.union(u, v)
        grau_atual[u] += 1
        grau_atual[v] += 1
        arvore.append((u, v, peso))

    componentes = {uf.find(c) for c in cidades}
    conectado = len(componentes) == 1
    return arvore, conectado


def _vizinhos_na_arvore(arvore):
    adj = {}
    for u, v, peso in arvore:
        adj.setdefault(u, []).append((v, peso))
        adj.setdefault(v, []).append((u, peso))
    return adj


def _componentes_ao_remover(arvore, aresta_removida):
    u_rem, v_rem, _ = aresta_removida
    adj = _vizinhos_na_arvore([a for a in arvore if a != aresta_removida])

    visitados = {u_rem}
    pilha = [u_rem]
    while pilha:
        atual = pilha.pop()
        for vizinho, _ in adj.get(atual, []):
            if vizinho not in visitados:
                visitados.add(vizinho)
                pilha.append(vizinho)
    return visitados


def analisar_resiliencia(arvore, todas_arestas):
    custo_total_arvore = sum(p for _, _, p in arvore)

    pior_salto = -1
    aresta_critica = None
    melhor_substituta = None
    custo_total_com_falha = None

    for aresta in arvore:
        lado_a = _componentes_ao_remover(arvore, aresta)

        substituta = None
        for u, v, peso in todas_arestas:
            if (u, v, peso) == aresta:
                continue
            de_lados_diferentes = (u in lado_a) != (v in lado_a)
            if de_lados_diferentes:
                if substituta is None or peso < substituta[2]:
                    substituta = (u, v, peso)

        if substituta is None:
            continue

        salto = substituta[2] - aresta[2]
        if salto > pior_salto:
            pior_salto = salto
            aresta_critica = aresta
            melhor_substituta = substituta
            custo_total_com_falha = custo_total_arvore - aresta[2] + substituta[2]

    return aresta_critica, melhor_substituta, custo_total_com_falha


def main():
    arvore, conectado = construir_arvore_grau_limitado(ARESTAS)

    print("=== Arvore principal (custo minimo com grau limitado) ===")
    for u, v, peso in arvore:
        print(f"  {u} -- {v} : {peso}")
    custo_total = sum(p for _, _, p in arvore)
    print(f"Custo total: {custo_total}")
    print(f"Conecta todas as cidades? {'sim' if conectado else 'NAO - heuristica falhou'}")

    aresta_critica, backup, novo_custo = analisar_resiliencia(arvore, ARESTAS)
    print("\n=== Analise de resiliencia ===")
    if aresta_critica is None:
        print("Nenhuma aresta da arvore tem substituta disponivel no mapa original.")
    else:
        print(f"Aresta mais critica: {aresta_critica[0]} -- {aresta_critica[1]} (peso {aresta_critica[2]})")
        print(f"Aresta de backup sugerida: {backup[0]} -- {backup[1]} (peso {backup[2]})")
        print(f"Novo custo total da rede apos a falha: {novo_custo}")


if __name__ == "__main__":
    main()
