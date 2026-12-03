# LADESC - UECE - Projeto de Algoritmo 3

**Prof. JEB Maia**

---

A figura representa um sistema no qual $N$ terminais (T) geram consultas (*query*) que são processadas pela CPU, seguem para um dos discos D1 ou D2, e cuja resposta retorna ao terminal que a emitiu. O usuário no terminal pensa sobre a resposta até emitir nova consulta.

O modelo funciona em tempo discreto (*time slots*) e é caracterizado pela matriz de roteamento $R^{M \times M}$, a qual informa as probabilidades do próximo dispositivo no caminho que uma consulta faz, ao final de cada *time slot*. A matriz de roteamento para o sistema da figura é dada por

$$
R =
\begin{bmatrix}
0.2 & 0.8 & 0 & 0 \\
0 & 0.2 & 0.3 & 0.5 \\
0.9 & 0 & 0.1 & 0 \\
0.7 & 0 & 0 & 0.3
\end{bmatrix}.
$$

Define-se o **estado** $E = [n_1, n_2, n_3, n_4]$ do sistema como o vetor cujos componentes são o número de consultas, em serviço ou esperando em fila, em cada uma das $M$ estações T, CPU, D1, D2. Ao final de cada *time slot*, as consultas se movimentam (ou não) e o estado do sistema muda.

O número de estados possíveis é

$$
L(N, M) = \binom{M+N-1}{M-1},
$$

que corresponde ao número de modos de colocar $N$ bolas em $M$ urnas. Exemplo: $L(2, 4) = 10$.

## Questão

Construir um algoritmo e o procedimento Python correspondente, *utilizando exclusivamente a estrutura LISTA*¹, sem qualquer *package*, para gerar a **matriz de probabilidades de transição de estados em um passo** $P^{L \times L}$, sendo dados a matriz de roteamento $R$ e o número de transações $N$.

Testar para a figura com $N = 2, 3, 4, 5$.

Note que as estações CPU, D1 e D2 atendem uma transação de cada vez (um servidor), enquanto que na estação T os terminais ativos "pensam" em paralelo ($N$ servidores).

## Variações desafiadoras

- **(a)** Suponha que a *query* volta para o fim da fila ao final de um *time slot*.
- **(b)** Suponha que alguns tempos de serviço ou "pensando" são fixos, diferentes entre si e diferentes do *time slot*.

## Figura 1: Diagrama do sistema computacional

Descrição do diagrama (a imagem original não pôde ser incluída em texto):

```
        ┌──────────────────────────────────────────────┐
        │                                              │
        ▼                                              │
   ┌─────────┐  0.2(auto)                              │
   │Terminais│──────────► CPU ──0.3──► D1 (auto 0.1) ──┤
   │ (Jobs)  │   (T→CPU 0.8)  │                        │
   └─────────┘                └─0.5──► D2 (auto 0.3) ──┘
```

Probabilidades indicadas na figura:

| Estação | Permanece (laço) | Destinos |
|---------|------------------|----------|
| T (terminais) | 0.2 | CPU: 0.8 |
| CPU | 0.2 | D1: 0.3, D2: 0.5 |
| D1 | 0.1 | T: 0.9 |
| D2 | 0.3 | T: 0.7 |

Esses valores correspondem exatamente às linhas da matriz $R$ acima.

---

¹ Existe uma linguagem para IA chamada LISP que é basicamente programação com lista. Programar em Python utilizando somente listas é aproximadamente programar em LISP.
