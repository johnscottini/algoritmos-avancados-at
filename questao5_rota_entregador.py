import heapq
import math


GRAFO = {
    "Centro": [("Botafogo", 18), ("Tijuca", 16), ("Madureira", 34)],
    "Barra": [("Jacarepagua", 16), ("Ipanema", 32), ("Centro", 40)],
    "Botafogo": [("Copacabana", 10), ("Ipanema", 14), ("Centro", 20)],
    "Copacabana": [("Ipanema", 9), ("Botafogo", 12), ("Centro", 28)],
    "Ipanema": [("Copacabana", 10), ("Botafogo", 16), ("Barra", 30)],
    "Tijuca": [("Centro", 18), ("Madureira", 26), ("Botafogo", 22)],
    "Madureira": [("Tijuca", 30), ("Centro", 35), ("Jacarepagua", 28)],
    "Jacarepagua": [("Barra", 18), ("Madureira", 26)],
}

DELIVERIES = [
    ("Copacabana", 10, 45, 4),
    ("Ipanema", 25, 75, 5),
    ("Tijuca", 15, 60, 3),
    ("Madureira", 60, 130, 3),
    ("Jacarepagua", 80, 150, 2),
    ("Botafogo", 20, 70, 2),
]

HUB_A = "Centro"
HUB_B = "Barra"


def mostrar_adjacencia(grafo, vertice):
    print(f"Vizinhos de {vertice}:")
    for destino, peso in grafo.get(vertice, []):
        print(f"   {vertice} -> {destino} ({peso} min)")


def dijkstra(grafo, origem):
    dist = {v: math.inf for v in grafo}
    dist[origem] = 0
    prev = {v: None for v in grafo}
    visitados = set()

    fila = [(0, origem)]
    while fila:
        d_atual, u = heapq.heappop(fila)
        if u in visitados:
            continue
        visitados.add(u)
        for v, peso in grafo.get(u, []):
            novo_d = d_atual + peso
            if novo_d < dist[v]:
                dist[v] = novo_d
                prev[v] = u
                heapq.heappush(fila, (novo_d, v))

    return dist, prev


class CalculadoraDeRotas:
    def __init__(self, grafo, pontos_relevantes):
        self.grafo = grafo
        self._dist = {}
        self._prev = {}
        for origem in pontos_relevantes:
            dist, prev = dijkstra(grafo, origem)
            self._dist[origem] = dist
            self._prev[origem] = prev

    def travel_cost(self, u, v):
        if u not in self._dist:
            dist, prev = dijkstra(self.grafo, u)
            self._dist[u] = dist
            self._prev[u] = prev
        return self._dist[u].get(v, math.inf)

    def caminho(self, u, v):
        if u not in self._prev:
            self.travel_cost(u, v)
        prev = self._prev[u]
        if v not in prev or self.travel_cost(u, v) == math.inf:
            return None
        rota = [v]
        atual = v
        while atual != u:
            atual = prev[atual]
            if atual is None:
                return None
            rota.append(atual)
        rota.reverse()
        return rota


def escolher_hub_inicial(calc, pontos_entrega):
    custo_centro = sum(calc.travel_cost("Centro", b) for b in pontos_entrega)
    custo_barra = sum(calc.travel_cost("Barra", b) for b in pontos_entrega)
    print(f"Soma de custos a partir de Centro: {custo_centro}")
    print(f"Soma de custos a partir de Barra: {custo_barra}")
    return "Centro" if custo_centro <= custo_barra else "Barra"


def simular_entrega(calc, hub_inicial, entregas):
    pendentes = list(entregas)
    t = 0
    atual = hub_inicial
    rota = [hub_inicial]
    log = []
    atrasos = []

    while pendentes:
        heap = []
        for idx, (bairro, ini, fim, prioridade) in enumerate(pendentes):
            custo = calc.travel_cost(atual, bairro)
            if custo == math.inf:
                continue
            chegada_sem_espera = t + custo
            risco = max(0, chegada_sem_espera - fim)
            chave = (-prioridade, risco, custo, bairro)
            heapq.heappush(heap, (chave, idx))

        if not heap:
            print("AVISO: nenhuma entrega pendente tem caminho a partir de", atual)
            break

        _, idx_escolhido = heapq.heappop(heap)
        bairro, ini, fim, prioridade = pendentes.pop(idx_escolhido)

        custo = calc.travel_cost(atual, bairro)
        t_antes = t
        chegada = t + custo
        espera = max(0, ini - chegada)
        chegada_real = chegada + espera
        dentro_da_janela = chegada_real <= fim
        atraso = 0 if dentro_da_janela else chegada_real - fim

        log.append({
            "bairro": bairro,
            "prioridade": prioridade,
            "t_antes": t_antes,
            "custo": custo,
            "espera": espera,
            "t_depois": chegada_real,
            "status": "no prazo" if dentro_da_janela else "ATRASADO",
            "atraso": atraso,
        })
        if not dentro_da_janela:
            atrasos.append((bairro, chegada_real, atraso))

        t = chegada_real
        atual = bairro
        rota.append(bairro)

    custo_centro = calc.travel_cost(atual, "Centro")
    custo_barra = calc.travel_cost(atual, "Barra")
    if custo_centro <= custo_barra:
        hub_final, custo_volta = "Centro", custo_centro
    else:
        hub_final, custo_volta = "Barra", custo_barra

    t += custo_volta
    rota.append(hub_final)

    return {
        "rota": rota,
        "tempo_total": t,
        "log": log,
        "atrasos": atrasos,
    }


def imprimir_log(resultado):
    print("\n=== Log de execucao (uma linha por decisao) ===")
    for item in resultado["log"]:
        print(
            f"  entrega={item['bairro']:<12} prioridade={item['prioridade']} "
            f"t_antes={item['t_antes']:>4} custo={item['custo']:>3} "
            f"espera={item['espera']:>3} t_depois={item['t_depois']:>4} "
            f"status={item['status']}"
        )


def imprimir_relatorio(resultado):
    print("\n=== Relatorio final ===")
    print("Rota completa:", " -> ".join(resultado["rota"]))
    print(f"Tempo total: {resultado['tempo_total']} min (desde 09:00)")
    if resultado["atrasos"]:
        print("Entregas fora da janela:")
        for bairro, chegada, atraso in resultado["atrasos"]:
            print(f"   {bairro}: chegou em t={chegada} min, atraso de {atraso} min")
    else:
        print("Nenhuma entrega ficou fora da janela.")


def main():
    print("=== Validacao de adjacencia ===")
    mostrar_adjacencia(GRAFO, "Centro")
    mostrar_adjacencia(GRAFO, "Madureira")

    bairros_entrega = [d[0] for d in DELIVERIES]
    pontos_relevantes = set(bairros_entrega) | {HUB_A, HUB_B}
    calc = CalculadoraDeRotas(GRAFO, pontos_relevantes)

    print("\n=== Escolha do hub inicial ===")
    hub_inicial = escolher_hub_inicial(calc, bairros_entrega)
    print(f"Hub escolhido: {hub_inicial}")

    print(f"\ntravel_cost(Centro, Madureira) = {calc.travel_cost('Centro', 'Madureira')}")
    print(f"travel_cost(Barra, Tijuca) = {calc.travel_cost('Barra', 'Tijuca')}")

    resultado = simular_entrega(calc, hub_inicial, DELIVERIES)
    imprimir_log(resultado)
    imprimir_relatorio(resultado)


if __name__ == "__main__":
    main()
