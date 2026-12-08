# FEATURE: Sugestões para Palavras Desconhecidas ("Did you mean...?")

**Tipo:** Feature simples  
**Ficheiro:** `sugestoes.py`  
**Branch:** `features`

---

## 1. Objetivo

No `parser.py`, uma única palavra fora do vocabulário (por exemplo, um erro de digitação) faz o programa terminar com `Grammar does not cover some of the input words`. Esta feature identifica as palavras desconhecidas, sugere as palavras conhecidas mais parecidas e oferece-se para analisar a frase corrigida.

---

## 2. Utilização

```bash
python sugestoes.py                  # pede a frase
python sugestoes.py sentences/1.txt  # lê a frase de um ficheiro
```

---

## 3. Exemplo

```
$ python sugestoes.py
Sentence: Holms lit a pipr.
Palavra desconhecida: "holms". Querias dizer "holmes" ou "home"?
Palavra desconhecida: "pipr". Querias dizer "pipe"?

Frase corrigida: holmes lit a pipe
Analisar a frase corrigida? [S/n] s
(árvore e noun phrase chunks)
```

Se alguma palavra não tiver sugestões (por exemplo, *"Watson"*), o programa indica-o e não tenta corrigir.

---

## 4. Como Funciona

1. **Vocabulário:** é extraído automaticamente da gramática, percorrendo `grammar.productions()` e guardando os símbolos terminais (strings). Assim, a feature continua a funcionar se forem acrescentadas palavras ao `parser.py`.
2. **Deteção:** cada palavra da frase pré-processada é comparada com o vocabulário.
3. **Sugestão:** `difflib.get_close_matches` calcula a semelhança entre a palavra desconhecida e cada palavra conhecida (rácio entre 0 e 1, baseado nas maiores subsequências comuns). Devolve até 3 palavras com semelhança ≥ 0.6.
4. **Correção:** cada palavra desconhecida é substituída pela melhor sugestão e, se o utilizador aceitar, a frase corrigida é analisada com o mesmo `parser`.

---

## 5. Limitações

- Só corrige erros de escrita, não palavras novas: *"Watson"* não tem nenhuma palavra parecida no vocabulário.
- A melhor sugestão é escolhida apenas pela semelhança de escrita, sem considerar a categoria gramatical que a frase precisa naquela posição.

---

## 6. Desenvolvimento com IA

- **Ferramenta:** Claude (Anthropic)
- **Prompt:** escolha de *"Did you mean"* entre as features propostas pela IA.
- **Contributo da IA:** implementação e esta documentação.
