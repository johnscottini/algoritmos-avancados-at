class _NoTrie:
    __slots__ = ("filhos", "fim_palavra", "peso")

    def __init__(self):
        self.filhos = {}
        self.fim_palavra = False
        self.peso = 0


class _ChaveOrdemReversa:
    __slots__ = ("termo",)

    def __init__(self, termo):
        self.termo = termo

    def __lt__(self, outro):
        return self.termo > outro.termo

    def __eq__(self, outro):
        return self.termo == outro.termo


class _MinHeapTopK:
    def __init__(self, k):
        self._k = k
        self._dados = []

    def _chave(self, item):
        return (item[0], item[1])

    def adicionar(self, peso, termo):
        item = (peso, _ChaveOrdemReversa(termo), termo)
        if len(self._dados) < self._k:
            self._dados.append(item)
            self._sobe(len(self._dados) - 1)
        elif self._chave(item) > self._chave(self._dados[0]):
            self._dados[0] = item
            self._desce(0)

    def _sobe(self, i):
        dados = self._dados
        while i > 0:
            pai = (i - 1) // 2
            if self._chave(dados[i]) < self._chave(dados[pai]):
                dados[i], dados[pai] = dados[pai], dados[i]
                i = pai
            else:
                break

    def _desce(self, i):
        dados = self._dados
        n = len(dados)
        while True:
            esq, dir_ = 2 * i + 1, 2 * i + 2
            menor = i
            if esq < n and self._chave(dados[esq]) < self._chave(dados[menor]):
                menor = esq
            if dir_ < n and self._chave(dados[dir_]) < self._chave(dados[menor]):
                menor = dir_
            if menor == i:
                break
            dados[i], dados[menor] = dados[menor], dados[i]
            i = menor

    def extrair_ordenado(self):
        termos = [(peso, termo) for peso, _, termo in self._dados]
        termos.sort(key=lambda par: (-par[0], par[1]))
        return [termo for _, termo in termos]


class BuscadorPrefixo:
    def __init__(self):
        self._raiz = _NoTrie()

    def inserir_termo(self, termo: str, peso: int):
        no = self._raiz
        for c in termo:
            no = no.filhos.setdefault(c, _NoTrie())
        if not no.fim_palavra or peso > no.peso:
            no.peso = peso
        no.fim_palavra = True

    def _localizar_no(self, prefixo: str):
        no = self._raiz
        for c in prefixo:
            no = no.filhos.get(c)
            if no is None:
                return None
        return no

    def sugerir_top_k(self, prefixo: str, k: int) -> list:
        no_prefixo = self._localizar_no(prefixo)
        if no_prefixo is None or k <= 0:
            return []

        heap = _MinHeapTopK(k)
        pilha = [(no_prefixo, prefixo)]
        while pilha:
            no, termo_atual = pilha.pop()
            if no.fim_palavra:
                heap.adicionar(no.peso, termo_atual)
            for c, filho in no.filhos.items():
                pilha.append((filho, termo_atual + c))

        return heap.extrair_ordenado()


def _teste_basico():
    banco_de_palavras = [
        ("teclado", 45),
        ("tecnologia", 90),
        ("tecnico", 75),
        ("tecido", 30),
        ("computacao", 100),
        ("computador", 100),
        ("compilador", 85),
        ("complexo", 85),
        ("componente", 60),
        ("compartilhar", 95),
        ("comunidade", 70),
        ("comunismo", 10),
        ("copo", 40),
        ("carro", 55),
    ]

    buscador = BuscadorPrefixo()
    for termo, peso in banco_de_palavras:
        buscador.inserir_termo(termo, peso)

    print("prefixo 'tec', top 5:", buscador.sugerir_top_k("tec", 5))
    print("prefixo 'comp', top 3:", buscador.sugerir_top_k("comp", 3))
    print("prefixo 'com', top 10:", buscador.sugerir_top_k("com", 10))
    print("prefixo 'xyz', top 3:", buscador.sugerir_top_k("xyz", 3))

    buscador.inserir_termo("carro", 20)
    buscador.inserir_termo("carro", 99)
    print("apos atualizacoes, prefixo 'car':", buscador.sugerir_top_k("car", 5))


def _teste_performance(n=50_000):
    import time
    import random
    import string

    random.seed(7)
    buscador = BuscadorPrefixo()

    inicio = time.perf_counter()
    termos = []
    for _ in range(n):
        tamanho = random.randint(3, 10)
        termo = "".join(random.choices(string.ascii_lowercase, k=tamanho))
        peso = random.randint(1, 1000)
        termos.append(termo)
        buscador.inserir_termo(termo, peso)

    for termo in termos[:200]:
        buscador.sugerir_top_k(termo[:2], 10)
    fim = time.perf_counter()
    print(f"{n} termos inseridos + 200 buscas top-10 em {fim - inicio:.4f} s")


if __name__ == "__main__":
    _teste_basico()
    _teste_performance()
