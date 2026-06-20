from collections import deque

rede_microsservicos = {
    "Auth": ["Gateway", "Billing"],
    "Gateway": ["Frontend", "MobileApp"],
    "Billing": ["Notification", "Analytics"],
    "Frontend": ["CacheUI"],
    "MobileApp": ["CacheUI", "Logger"],
    "Notification": ["Logger"],
    "Analytics": [],
    "CacheUI": [],
    "Logger": [],
}


def mapear_raio_falha_bfs(grafo, no_inicial):
    visitados = {no_inicial}
    fila = deque([no_inicial])
    ordem = [no_inicial]

    while fila:
        atual = fila.popleft()
        for vizinho in grafo.get(atual, []):
            if vizinho not in visitados:
                visitados.add(vizinho)
                fila.append(vizinho)
                ordem.append(vizinho)

    return ordem


def encontrar_cadeia_profunda_dfs(grafo, no_inicial):
    caminho = [no_inicial]
    visitados = {no_inicial}
    atual = no_inicial

    while True:
        proximo = None
        for vizinho in grafo.get(atual, []):
            if vizinho not in visitados:
                proximo = vizinho
                break
        if proximo is None:
            break
        caminho.append(proximo)
        visitados.add(proximo)
        atual = proximo

    return caminho


def main():
    print("=== Ordem de mitigacao (BFS a partir de Auth) ===")
    ordem_bfs = mapear_raio_falha_bfs(rede_microsservicos, "Auth")
    print(ordem_bfs)

    print("\n=== Cadeia critica mais profunda (DFS a partir de Auth) ===")
    cadeia_dfs = encontrar_cadeia_profunda_dfs(rede_microsservicos, "Auth")
    print(cadeia_dfs)


if __name__ == "__main__":
    main()
