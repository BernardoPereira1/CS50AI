# FEATURE: Métricas das Árvores Sintáticas

**Tipo:** Feature regular  
**Ficheiro:** `metricas.py`  
**Branch:** `features`

---

## 1. Objetivo

Quantificar a estrutura das árvores geradas pelo parser e comparar as frases entre si: quão **profundas**, **ramificadas** e **ambíguas** são, e que tipos de sintagma contêm.

---

## 2. Utilização

```bash
python metricas.py                      # tabela com todas as frases de sentences/
python metricas.py sentences/9.txt      # uma frase, árvore a árvore
python metricas.py --csv metricas.csv   # exporta a tabela para CSV
```

---

## 3. Métricas Calculadas

| Coluna | Significado |
|---|---|
| **Palavras** | Nº de palavras depois do `preprocess` |
| **Árvores** | Nº de árvores possíveis (fator de ambiguidade) |
| **Altura** | Nº de níveis da árvore (`Tree.height()`, que conta as palavras como um nível) |
| **Nós** | Nº total de nós: internos (sintagmas e categorias) + folhas (palavras) |
| **Ramif.** | Fator de ramificação médio: nº de arestas ÷ nº de nós internos |
| **S, NP, VP, PP, AP** | Nº de sintagmas de cada tipo |
| **Chunks** | Nº de noun phrase chunks (resultado de `np_chunk`) |

No modo global, as métricas estruturais são as da **primeira árvore** de cada frase. No modo de uma só frase, aparece uma linha por árvore, o que permite ver como as interpretações diferem.

---

## 4. Exemplo

```
$ python metricas.py
Frase  Palavras  Árvores  Altura  Nós  Ramif.  S  NP  VP  PP  AP  Chunks
-----  --------  -------  ------  ---  ------  -  --  --  --  --  ------
    1         2        1       4    7     1.2  1   1   1   0   0       1
    ...
    9        14        6       9   43    1.45  1   5   5   2   2       5
   10        13        5      10   39    1.46  1   6   1   2   3       4

Frase mais ambígua: 9 (6 árvores)
Frase mais profunda: 10 (altura 10)
Frases reconhecidas: 10/10
```

```
$ python metricas.py sentences/9.txt
   Frase  Palavras  Árvores  Altura  Nós  Ramif.  S  NP  VP  PP  AP  Chunks
Árvore 1        14        6       9   43    1.45  1   5   5   2   2       5
Árvore 2        14        6       9   43    1.45  1   6   4   2   2       5
...
A frase é ambígua: 6 árvores, alturas entre 8 e 9.
```

---

## 5. Observações

- O número de **árvores** cresce com o número de sintagmas preposicionais e de conjunções, porque cada um pode ligar-se a vários pontos da frase (*PP attachment*).
- Árvores da mesma frase têm o mesmo número de nós, mas diferem na **altura** e na distribuição de `NP` e `VP`: o mesmo `PP` pode pertencer a um sintagma nominal ou a um verbal.
- A frase 10 é a mais profunda por causa do sintagma adjetival recursivo (`AP -> Adj AP`) e dos `PP` encadeados.

---

## 6. Desenvolvimento com IA

- **Ferramenta:** Claude (Anthropic)
- **Prompt:** escolha de *"Métricas das árvores"* entre as features propostas pela IA.
- **Contributo da IA:** escolha das métricas, implementação, exportação para CSV e esta documentação.
