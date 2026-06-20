import time
import random


class MinHeap:
    def __init__(self):
        self._prioridades = []
        self._ids = []

    def __len__(self):
        return len(self._prioridades)

    def vazio(self):
        return not self._prioridades

    def push(self, prioridade, id_tarefa):
        prio, ids = self._prioridades, self._ids
        prio.append(prioridade)
        ids.append(id_tarefa)
        i = len(prio) - 1
        while i > 0:
            pai = (i - 1) >> 1
            if prio[i] < prio[pai]:
                prio[i], prio[pai] = prio[pai], prio[i]
                ids[i], ids[pai] = ids[pai], ids[i]
                i = pai
            else:
                break

    def pop(self):
        prio, ids = self._prioridades, self._ids
        n = len(prio)
        if n == 0:
            raise IndexError("heap vazia")
        prio_topo, id_topo = prio[0], ids[0]
        n -= 1
        if n == 0:
            prio.pop()
            ids.pop()
            return prio_topo, id_topo

        prio[0], ids[0] = prio[n], ids[n]
        prio.pop()
        ids.pop()

        i = 0
        while True:
            esq, dir_ = 2 * i + 1, 2 * i + 2
            menor = i
            if esq < n and prio[esq] < prio[menor]:
                menor = esq
            if dir_ < n and prio[dir_] < prio[menor]:
                menor = dir_
            if menor == i:
                break
            prio[i], prio[menor] = prio[menor], prio[i]
            ids[i], ids[menor] = ids[menor], ids[i]
            i = menor

        return prio_topo, id_topo


class AgendadorOtimizado:
    def __init__(self):
        self._heap = MinHeap()
        self._tarefas = {}

    def adicionar_tarefa(self, id_tarefa: str, tempo: int, tecnologia: str):
        self._tarefas[id_tarefa] = (tempo, tecnologia)
        self._heap.push(tempo, id_tarefa)

    def executar_proxima(self, tecnologia_atual: str, penalidade: int) -> str:
        heap, tarefas = self._heap, self._tarefas
        while not heap.vazio():
            prioridade_armazenada, id_tarefa = heap.pop()
            tempo, tecnologia = tarefas[id_tarefa]
            prioridade_real = tempo if tecnologia == tecnologia_atual else tempo + penalidade

            if prioridade_real == prioridade_armazenada:
                del tarefas[id_tarefa]
                return id_tarefa

            heap.push(prioridade_real, id_tarefa)

        return None


def _teste_basico():
    tarefas_iniciais = [
        ("T1", 15, "Python"),
        ("T2", 8, "Java"),
        ("T3", 22, "Docker"),
        ("T4", 5, "Java"),
        ("T5", 12, "Python"),
        ("T6", 18, "Docker"),
        ("T7", 4, "C++"),
    ]

    agendador = AgendadorOtimizado()
    for id_tarefa, tempo, tecnologia in tarefas_iniciais:
        agendador.adicionar_tarefa(id_tarefa, tempo, tecnologia)

    tecnologia_atual = "Python"
    penalidade = 5
    ordem = []
    while True:
        proxima = agendador.executar_proxima(tecnologia_atual, penalidade)
        if proxima is None:
            break
        ordem.append(proxima)
        tecnologia_atual = dict((t[0], t[2]) for t in tarefas_iniciais)[proxima]

    print("Ordem de execucao:", ordem)


def _teste_performance(n=50_000):
    random.seed(42)
    tecnologias = ["Python", "Java", "Docker", "C++", "Go", "Rust"]
    agendador = AgendadorOtimizado()
    tecnologia_da_tarefa = {}

    inicio = time.perf_counter()
    for i in range(n):
        tech = random.choice(tecnologias)
        id_tarefa = f"T{i}"
        tecnologia_da_tarefa[id_tarefa] = tech
        agendador.adicionar_tarefa(id_tarefa, random.randint(1, 100), tech)

    tecnologia_atual = "Python"
    penalidade = 5
    executadas = 0
    while True:
        proxima = agendador.executar_proxima(tecnologia_atual, penalidade)
        if proxima is None:
            break
        executadas += 1
        tecnologia_atual = tecnologia_da_tarefa[proxima]

    fim = time.perf_counter()
    print(f"{executadas} tarefas processadas em {fim - inicio:.4f} s")


if __name__ == "__main__":
    _teste_basico()
    _teste_performance()
