"""Matriz de transição de estados do sistema T, CPU, D1 e D2.

O programa usa apenas listas como estruturas de dados. Para cada estado, ele
considera as consultas atendidas durante um time slot, calcula seus possíveis
destinos e monta a matriz P de probabilidades de transição em um passo.
"""


def gerar_estados(n):
    """Gera todos os estados [T, CPU, D1, D2] cuja soma é n."""
    estados = []

    for t in range(n, -1, -1):
        for cpu in range(n - t, -1, -1):
            for d1 in range(n - t - cpu, -1, -1):
                d2 = n - t - cpu - d1
                estados.append([t, cpu, d1, d2])

    return estados


def fatorial(numero):
    resultado = 1
    for valor in range(2, numero + 1):
        resultado *= valor
    return resultado


def quantidade_esperada_de_estados(n, m):
    """Calcula L(N, M) = C(M + N - 1, M - 1)."""
    return fatorial(m + n - 1) // (fatorial(m - 1) * fatorial(n))


def validar_matriz_roteamento(matriz):
    """Confere se R é quadrada e se cada linha representa probabilidades."""
    if len(matriz) == 0:
        return False

    for linha in matriz:
        if len(linha) != len(matriz):
            return False

        soma = 0.0
        for valor in linha:
            if valor < 0:
                return False
            soma += valor

        if abs(soma - 1.0) > 0.0000001:
            return False

    return True


def indice_do_estado(estado_procurado, estados):
    """Retorna a posição de um estado na lista de estados."""
    for indice in range(len(estados)):
        if estados[indice] == estado_procurado:
            return indice
    return -1


def criar_matriz_vazia(tamanho):
    matriz = []
    for _ in range(tamanho):
        linha = []
        for _ in range(tamanho):
            linha.append(0.0)
        matriz.append(linha)
    return matriz


def consultas_atendidas(estado):
    """Indica quantas consultas podem sair de cada estação no time slot.

    T possui um terminal para cada consulta, portanto todas podem pensar ao
    mesmo tempo. CPU, D1 e D2 têm somente um servidor cada.
    """
    atendidas = [estado[0], 0, 0, 0]

    for indice in range(1, 4):
        if estado[indice] > 0:
            atendidas[indice] = 1

    return atendidas


def consultas_que_ficam_na_fila(estado):
    """Remove do estado as consultas que serão atendidas neste intervalo."""
    atendidas = consultas_atendidas(estado)
    fila = []

    for indice in range(4):
        fila.append(estado[indice] - atendidas[indice])

    return fila


def distribuicoes_de_destino(quantidade, probabilidades):
    """Gera as divisões possíveis de consultas entre os destinos.

    Cada item retornado possui o formato [distribuição, probabilidade].
    Para uma única consulta, por exemplo, só aparecem os destinos cuja
    probabilidade em R é diferente de zero.
    """
    resultados = []
    distribuicao_atual = [0, 0, 0, 0]

    def montar(destino, restantes):
        if destino == len(probabilidades) - 1: #Já chegamos ao último destino? Se sim, todas as consultas restantes precisam ir para ele.
            if probabilidades[destino] == 0 and restantes > 0: #Verifica se o destino tem probabilidade zero e ainda sobraram consultas. Ai encerra a tentativa
                return

            distribuicao_atual[destino] = restantes #chegou ao últmo destino e não tem probabilidade 0, todas que sobraram  vão pra ele
            probabilidade = fatorial(quantidade) #começa o calculo da probabilidade da distribuição atual

            for indice in range(len(probabilidades)): #percorre os 4 destinos
                parte = distribuicao_atual[indice] #Descobre quantas consultas foram para o destino atual
                probabilidade *= probabilidades[indice] ** parte #Multiplica a probabilidade pela chance do destino elevada à quantidade de consultas que foram para ele.
                probabilidade /= fatorial(parte) #Multiplica a probabilidade pela chance do destino elevada à quantidade de consultas que foram para ele.

            resultados.append([distribuicao_atual[:], probabilidade]) #guarda o resultado encontrado criando uma cópia da lista
            return

        for parte in range(restantes + 1): #testa quantas consultas podem ir para o destino atual
            if probabilidades[destino] == 0 and parte > 0: #Verifica se estamos tentando colocar consultas em um destino que tem probabilidade zero
                continue

            distribuicao_atual[destino] = parte #Registra quantas consultas vão para o destino atual
            montar(destino + 1, restantes - parte) #A função chama a si mesma para continuar a distribuição.

    montar(0, quantidade)
    return resultados


def proximos_estados(estado, matriz_roteamento):
    """Calcula os estados alcançáveis em um passo e suas probabilidades.

    O resultado tem itens no formato [estado_destino, probabilidade]. Estados
    iguais que surgem de caminhos diferentes são reunidos em uma única entrada.
    """
    atendidas = consultas_atendidas(estado)
    fila = consultas_que_ficam_na_fila(estado)
    opcoes_por_estacao = []

    for estacao in range(4):
        opcoes_por_estacao.append(
            distribuicoes_de_destino(atendidas[estacao], matriz_roteamento[estacao])
        )

    resultados = []
    entradas = [0, 0, 0, 0]

    def combinar(estacao, probabilidade):
        if estacao == 4:
            proximo = []
            for indice in range(4):
                proximo.append(fila[indice] + entradas[indice])

            indice = indice_do_estado(proximo, [item[0] for item in resultados])
            if indice == -1:
                resultados.append([proximo, probabilidade])
            else:
                resultados[indice][1] += probabilidade
            return

        for opcao in opcoes_por_estacao[estacao]:
            distribuicao = opcao[0]
            probabilidade_da_opcao = opcao[1]

            for destino in range(4):
                entradas[destino] += distribuicao[destino]

            combinar(estacao + 1, probabilidade * probabilidade_da_opcao)

            for destino in range(4):
                entradas[destino] -= distribuicao[destino]

    combinar(0, 1.0)
    return resultados


def montar_matriz_transicao(estados, matriz_roteamento):
    """Monta P, em que P[i][j] é a chance de ir do estado i ao estado j."""
    tamanho = len(estados)
    matriz_p = criar_matriz_vazia(tamanho)

    for origem in range(tamanho):
        transicoes = proximos_estados(estados[origem], matriz_roteamento)

        for transicao in transicoes:
            destino = indice_do_estado(transicao[0], estados)
            matriz_p[origem][destino] += transicao[1]

    return matriz_p


def linhas_sao_validas(matriz_p):
    """Verifica se cada linha de P soma 1, dentro de uma pequena tolerância."""
    for linha in matriz_p:
        soma = 0.0
        for valor in linha:
            if valor < -0.0000001:
                return False
            soma += valor

        if abs(soma - 1.0) > 0.0000001:
            return False

    return True


def mostrar_matriz(estados, matriz_p):
    """Exibe P com os estados usados como referência para linhas e colunas."""
    print("\nEstados (a ordem define as linhas e colunas de P):")
    for indice in range(len(estados)):
        print(indice, estados[indice])

    print("\nMatriz de transição P:")
    for linha in matriz_p:
        valores = []
        for valor in linha:
            valores.append(f"{valor:.6f}")
        print("[" + ", ".join(valores) + "]")


R = [
    [0.2, 0.8, 0.0, 0.0],
    [0.0, 0.2, 0.3, 0.5],
    [0.9, 0.0, 0.1, 0.0],
    [0.7, 0.0, 0.0, 0.3],
]


def main():
    if not validar_matriz_roteamento(R):
        print("A matriz de roteamento R não é válida.")
        return

    n = int(input("Digite o número de transações (2, 3, 4 ou 5): "))
    if n < 0:
        print("O número de transações não pode ser negativo.")
        return

    estados = gerar_estados(n)
    matriz_p = montar_matriz_transicao(estados, R)

    print("\nQuantidade de estados encontrada:", len(estados))
    print("Quantidade esperada:", quantidade_esperada_de_estados(n, 4))
    print("Todas as linhas de P somam 1:", linhas_sao_validas(matriz_p))

    mostrar_matriz(estados, matriz_p)


if __name__ == "__main__":
    main()