# FEATURE: Análise das Funções Sintáticas em Português

**Tipo:** Feature complexa  
**Ficheiro:** `funcoes_sintaticas.py`  
**Branch:** `features`

---

## 1. Objetivo

O `parser.py` produz árvores com rótulos estruturais (`NP`, `VP`, `PP`, ...), mas não diz **que papel** cada constituinte desempenha na frase. Esta feature percorre a árvore e identifica as **funções sintáticas** de cada constituinte, com a terminologia da gramática portuguesa:

- **Sujeito** e **Predicado** (simples ou composto)
- **Verbo** (com o infinitivo em português e o tempo verbal)
- **Complemento direto** e **Complemento indireto**
- **Complementos circunstanciais** de tempo, lugar e modo
- **Determinante** (artigo definido/indefinido, possessivo), **Núcleo**, **Modificador do nome** e **Complemento do nome**
- **Tipo de frase** (simples ou complexa) e **tipo de oração** (coordenada copulativa, subordinante, subordinada adverbial temporal)

Cada palavra relevante é acompanhada da sua tradução para português.

---

## 2. Utilização

```bash
python funcoes_sintaticas.py                         # pede a frase
python funcoes_sintaticas.py sentences/4.txt         # lê de um ficheiro
python funcoes_sintaticas.py sentences/9.txt --todas # todas as interpretações
python funcoes_sintaticas.py sentences/10.txt --compacto  # sem detalhe interno
```

| Opção | Efeito |
|---|---|
| `--todas` | Analisa todas as árvores de uma frase ambígua (por omissão, só a primeira). |
| `--compacto` | Mostra apenas as funções principais, sem expandir o interior dos grupos nominais. |

---

## 3. Exemplo

```
$ python funcoes_sintaticas.py sentences/4.txt
Frase complexa (coordenação): holmes sat in the red armchair and he chuckled
├─ Oração coordenada: holmes sat in the red armchair
│  ├─ Sujeito: holmes  (nome próprio: Holmes)
│  └─ Predicado: sat in the red armchair
│     ├─ Verbo: sat  (sentar-se, pretérito perfeito)
│     └─ Complemento circunstancial de lugar: in the red armchair
│        ├─ Preposição: in  (em)
│        └─ Grupo nominal: the red armchair
│           ├─ Determinante: the  (artigo definido: o/a)
│           ├─ Modificador do nome (adjetival): red  (vermelho)
│           └─ Núcleo: armchair  (nome comum: poltrona)
├─ Conjunção coordenativa copulativa: and  (e)
└─ Oração coordenada copulativa: he chuckled
   ├─ Sujeito: he  (pronome pessoal: ele)
   └─ Predicado: chuckled
      └─ Verbo: chuckled  (rir-se, pretérito perfeito)
```

---

## 4. Como Funciona

### 4.1. Percurso recursivo da árvore
A análise segue a estrutura da gramática. Cada função trata um tipo de sintagma e chama as outras recursivamente:

| Função | Regra(s) tratada(s) | Resultado |
|---|---|---|
| `analisar_oracao` | `S -> NP VP`, `S -> S Conj S` | Sujeito + Predicado, ou duas orações + conjunção |
| `funcoes_predicado` | `VP -> V`, `V NP`, `VP PP`, `VP Adv`, `Adv VP`, `VP Conj VP` | Verbo e complementos, ou predicado composto |
| `analisar_np` / `partes_np` | `NP -> N`, `Det N`, `Det AP N`, `NP PP` | Determinante, modificadores, núcleo, complemento do nome |
| `analisar_pp` | `PP -> P NP` | Preposição + grupo nominal |

As regras recursivas do `VP` (`VP -> VP PP`, `VP Adv`, `Adv VP`) são **"achatadas"**: todos os complementos do mesmo verbo aparecem ao mesmo nível, como numa análise gramatical feita à mão.

### 4.2. Classificação dos complementos
A estrutura da árvore não chega para distinguir, por exemplo, um complemento de tempo de um de lugar. Por isso, a feature usa **pistas lexicais** (pequenos conjuntos de palavras definidos no início do ficheiro):

- **Preposição:** `before`/`until` → tempo; `at`/`in`/`on` → lugar; `to` → complemento indireto; `of` dentro de um NP → complemento do nome.
- **Núcleo do grupo nominal:** `day`/`thursday` → tempo (mesmo sem preposição, como em *"arrived the day"*); `mess` → modo; `home` depois de um verbo de movimento → lugar.
- **Advérbio:** `never` → tempo (negação); `down`/`here` → lugar.
- **Conjunção:** `and` → coordenação copulativa; `until` → subordinação adverbial temporal.

### 4.3. Frases ambíguas
Quando o parser devolve várias árvores, cada uma corresponde a uma **interpretação diferente**. Com `--todas` é possível compará-las. Na frase 9, por exemplo, *"in a dreadful mess"* pode modificar só *"came home"* ou todo o predicado composto.

---

## 5. Limitações

- A classificação dos complementos baseia-se em regras e listas de palavras, por isso só é fiável para o vocabulário da gramática. Uma palavra nova exige atualizar o `GLOSSARIO` e, se for o caso, as listas de pistas.
- É usada a terminologia tradicional (complementos circunstanciais). Algumas classificações podem ser discutíveis em casos de fronteira, como *"sat in the armchair"* (complemento circunstancial ou oblíquo).
- A tradução é feita palavra a palavra (glossário). Não é uma tradução da frase completa.

---

## 6. Desenvolvimento com IA

- **Ferramenta:** Claude (Anthropic)
- **Prompt:** *"Preciso que me dês ideias para adicionar features ao trabalho além da base"*, seguido da escolha de *"Funções sintáticas em PT"* entre as opções propostas.
- **Contributo da IA:** desenho da estratégia (percurso recursivo + pistas lexicais), implementação, testes com as 10 frases de `sentences/` e esta documentação.
