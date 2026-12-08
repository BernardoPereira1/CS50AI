# Trabalho Prático: Parser (Gramáticas Livres de Contexto e Análise Sintática)

**Unidade Curricular:** Inteligência Artificial  
**Curso:** Licenciatura em Engenharia de Sistemas e Tecnologias Informáticas (LESTI) — 3.º Ano  
**Instituição:** Universidade do Algarve (UAlg)  
**Ano Letivo:** 2026/2027  
**Docente:** Jaime A. Martins  

---
## 1. Introdução e Enquadramento

O presente trabalho prático enquadra-se no módulo de **Linguagem (Processamento de Linguagem Natural)** da unidade curricular de Inteligência Artificial, tendo por base o projeto *Parser* do programa curricular *CS50's Introduction to Artificial Intelligence with Python* da Universidade de Harvard.

O objetivo central consiste em construir um analisador sintático (*parser*) capaz de determinar a estrutura gramatical de frases em inglês, através de uma **Gramática Livre de Contexto** (*Context-Free Grammar*, CFG) e da biblioteca `nltk`:
- **Símbolos terminais:** as palavras do vocabulário, cada uma associada à sua categoria gramatical (nome, verbo, adjetivo, etc.).
- **Símbolos não-terminais:** as regras de produção que descrevem como as palavras se combinam em sintagmas e frases.

O objetivo prático não é apenas reconhecer se uma frase é gramatical, mas também gerar a respetiva **árvore sintática** e extrair automaticamente os **noun phrase chunks**, isto é, os sintagmas nominais mínimos da frase.

---

## 2. Modelação Gramatical e Implementação

### 2.1. Símbolos Terminais (Vocabulário)
Cada palavra pertence a uma categoria gramatical, definida na constante `TERMINALS` (fornecida pelo CS50):

| Símbolo | Categoria | Exemplos |
|---|---|---|
| `N` | Nome | *holmes*, *pipe*, *armchair* |
| `V` | Verbo | *sat*, *lit*, *chuckled* |
| `Adj` | Adjetivo | *red*, *dreadful*, *little* |
| `Adv` | Advérbio | *down*, *here*, *never* |
| `Det` | Determinante | *a*, *the*, *my* |
| `P` | Preposição | *in*, *on*, *before* |
| `Conj` | Conjunção | *and*, *until* |

### 2.2. Regras de Produção (Não-Terminais)
As regras definidas na constante `NONTERMINALS` descrevem a estrutura das frases:

$$S \rightarrow NP\ VP \mid S\ Conj\ S$$
$$NP \rightarrow N \mid Det\ N \mid Det\ AP\ N \mid NP\ PP$$
$$AP \rightarrow Adj \mid Adj\ AP$$
$$VP \rightarrow V \mid V\ NP \mid VP\ PP \mid VP\ Adv \mid Adv\ VP \mid VP\ Conj\ VP$$
$$PP \rightarrow P\ NP$$

| Não-terminal | Significado | Exemplo |
|---|---|---|
| `S` | Frase | *holmes sat* |
| `NP` | Sintagma nominal | *the palm of my hand* |
| `AP` | Sintagma adjetival | *little moist red* |
| `VP` | Sintagma verbal | *never said a word* |
| `PP` | Sintagma preposicional | *in the red armchair* |

Decisões de modelação:
- **Recursividade:** as regras `NP -> NP PP`, `AP -> Adj AP`, `S -> S Conj S` e `VP -> VP Conj VP` permitem gerar frases de comprimento arbitrário, como *"the palm of my hand"*, *"a little moist red paint"* ou orações coordenadas por *"and"*/*"until"*.
- **Advérbios no sintagma verbal:** `Adv VP` (*"never said"*) e `VP Adv` (*"sat down"*, *"were at the door here"*) fazem com que o advérbio modifique o verbo e não o sujeito.
- **Sem sobregeração:** a gramática rejeita frases agramaticais como *"Holmes sat in red armchair"* (falta determinante), *"Armchair on the sat Holmes"* ou *"Holmes and he"*.

### 2.3. Algoritmo de Análise
A gramática é carregada com `nltk.CFG.fromstring` e analisada por um `nltk.ChartParser`, que recorre a **programação dinâmica** para guardar numa tabela (*chart*) os constituintes já reconhecidos, evitando recomputações. O parser devolve **todas** as árvores possíveis: mais do que uma árvore significa que a frase é ambígua segundo a gramática.

### 2.4. Funções Implementadas
- **`preprocess(sentence)`:** converte a frase para minúsculas, tokeniza-a com `nltk.word_tokenize` e descarta os tokens sem qualquer carácter alfabético (pontuação, números).
- **`np_chunk(tree)`:** percorre todas as subárvores com rótulo `NP` e devolve apenas as que **não contêm outro `NP`** no seu interior (sintagmas nominais mínimos).

### 2.5. Exemplo de Execução
Para a frase *"Holmes lit a pipe."*:
```
            S
   _________|___
  |             VP
  |      _______|___
  NP    |           NP
  |     |        ___|___
  N     V      Det      N
  |     |       |       |
holmes lit      a      pipe

Noun Phrase Chunks
holmes
a pipe
```

### 2.6. Resumo dos Resultados Obtidos
| # | Frase | Resultado | Noun Phrase Chunks |
|---|---|---|---|
| 1 | *Holmes sat.* | ✅ | holmes |
| 2 | *Holmes lit a pipe.* | ✅ | holmes · a pipe |
| 3 | *We arrived the day before Thursday.* | ✅ | we · the day · thursday |
| 4 | *Holmes sat in the red armchair and he chuckled.* | ✅ | holmes · the red armchair · he |
| 5 | *My companion smiled an enigmatical smile.* | ✅ | my companion · an enigmatical smile |
| 6 | *Holmes chuckled to himself.* | ✅ | holmes · himself |
| 7 | *She never said a word until we were at the door here.* | ✅ | she · a word · we · the door |
| 8 | *Holmes sat down and lit his pipe.* | ✅ | holmes · his pipe |
| 9 | *I had a country walk on Thursday and came home in a dreadful mess.* | ✅ | i · a country walk · thursday · home · a dreadful mess |
| 10 | *I had a little moist red paint in the palm of my hand.* | ✅ | i · a little moist red paint · the palm · my hand |

### 2.7. Ambiguidade Estrutural
Algumas frases produzem mais do que uma árvore (por exemplo, a frase 9 gera 6 e a frase 10 gera 5). Isto não é um erro: corresponde à **ambiguidade de ligação de sintagmas preposicionais** (*PP attachment*), um fenómeno real da língua. Em *"I had a little moist red paint in the palm of my hand"*, o sintagma *"in the palm"* pode modificar *"paint"* (a tinta que estava na palma) ou o verbo *"had"* (tinha-a na palma). Sem conhecimento semântico, ambas as leituras são gramaticalmente válidas. Os noun phrase chunks extraídos são os mesmos em todas as árvores.

---

## 3. Funcionalidades Extra Desenvolvidas com Apoio de IA

Em conformidade com a grelha de avaliação e a política de desenvolvimento assistido por IA, foram concebidas e implementadas três funcionalidades modulares no branch `features`. Todas importam o `parser.py` sem o alterar, pelo que os testes do `check50` não são afetados.

### 3.1. Análise das Funções Sintáticas em Português (`funcoes_sintaticas.py`) — *feature complexa*
* **Branch:** `features`
* **Documentação:** `FEATURE_funcoes_sintaticas.md`
* **Descrição:** Percorre recursivamente a árvore sintática e identifica a função de cada constituinte com a terminologia da gramática portuguesa: sujeito, predicado (simples ou composto), complemento direto e indireto, complementos circunstanciais de tempo, lugar e modo, determinantes, modificadores e complementos do nome. Classifica também o tipo de frase e de oração (coordenada copulativa, subordinada adverbial temporal) e traduz cada palavra para português. Para frases ambíguas, permite comparar todas as interpretações (`--todas`).

### 3.2. Métricas das Árvores Sintáticas (`metricas.py`) — *feature regular*
* **Branch:** `features`
* **Documentação:** `FEATURE_metricas.md`
* **Descrição:** Calcula para cada frase o número de árvores (fator de ambiguidade), a altura, o número de nós, o fator de ramificação médio, o número de sintagmas de cada tipo e de NP chunks. Apresenta uma tabela comparativa no terminal, com médias e destaques, e exporta-a para CSV (`--csv`).

### 3.3. Sugestões para Palavras Desconhecidas (`sugestoes.py`) — *feature simples*
* **Branch:** `features`
* **Documentação:** `FEATURE_sugestoes.md`
* **Descrição:** Em vez de terminar com um erro quando a frase contém palavras fora do vocabulário, identifica-as e sugere as mais parecidas (*"Querias dizer 'holmes'?"*) com `difflib`. Depois, oferece-se para analisar a frase corrigida.

---

## 4. Declaração e Política de Uso de Inteligência Artificial

Em estrito cumprimento do regulamento e da política institucional da UAlg (RT.89/2026) para a avaliação da componente prática:

- **Ferramentas Utilizadas:** Modelos de Linguagem de Larga Escala (LLM / IA Generativa — Claude *[acrescentar outras, se aplicável]*).
- **Finalidade:**
  1. Análise do projeto e explicação do funcionamento do `ChartParser` e das regras da gramática.
  2. Validação das 10 frases de teste e identificação de limitações da gramática (adjetivos múltiplos, posição dos advérbios, regra redundante `S -> N V`).
  3. Revisão da gramática, simplificação de `np_chunk` e adição de comentários ao código.
  4. Sugestão e implementação das funcionalidades extra (`funcoes_sintaticas.py`, `metricas.py` e `sugestoes.py`).
  5. Geração da documentação técnica (este README e os ficheiros `FEATURE_*.md`).
- **Transparência e Domínio:** Toda a lógica gerada com auxílio das ferramentas foi inspecionada, testada com `check50` e assimilada pelo estudante para a respetiva defesa presencial.

### Exemplos de Prompts e Respostas

#### Exemplo 1: Análise do projeto
- **Prompt:** *"Analisa este projeto, diz-me o que faz e como funciona"*
- **Output Resumido da IA:** *"O programa usa uma gramática livre de contexto e um ChartParser do NLTK para gerar a árvore sintática de uma frase e extrair os sintagmas nominais mínimos. A regra Det Adj N aceita apenas um adjetivo, pelo que a frase 10 não é reconhecida; a regra S -> N V é redundante e gera árvores duplicadas."*

#### Exemplo 2: Correção da gramática
- **Prompt:** *"Então melhora o código atual e melhora o que for preciso, adiciona comentarios se necessário também"*
- **Output Resumido da IA:** *"Foi introduzido um sintagma adjetival recursivo (AP -> Adj | Adj AP) para aceitar vários adjetivos seguidos, os advérbios passaram para o sintagma verbal (Adv VP, VP Adv), e foram removidas as regras S -> N V e NP -> NP Adv, que geravam árvores duplicadas. As 10 frases passam a ser reconhecidas e as frases agramaticais continuam a ser rejeitadas."*

---

## 5. Instruções de Execução

### Instalação de Dependências:
```bash
pip install -r requirements.txt
python -c "import nltk; nltk.download('punkt_tab')"
```

### Análise de uma Frase de Teste:
```bash
python parser.py sentences/1.txt
```

### Análise de uma Frase Introduzida pelo Utilizador:
```bash
python parser.py
```

### Análise das Funções Sintáticas em Português:
```bash
python funcoes_sintaticas.py sentences/4.txt
python funcoes_sintaticas.py sentences/9.txt --todas
```

### Métricas das Árvores Sintáticas:
```bash
python metricas.py
python metricas.py sentences/9.txt --csv metricas.csv
```

### Sugestões para Palavras Desconhecidas:
```bash
python sugestoes.py
```

### Validação com Ferramentas CS50:
```bash
check50 ai50/projects/2024/x/parser
style50 parser.py
```
