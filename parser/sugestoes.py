"""
Feature simples: sugestões para palavras desconhecidas ("Did you mean...?").

Quando a frase contém palavras que não existem no vocabulário da gramática,
em vez de terminar com um erro, o programa indica quais são essas palavras,
sugere as palavras conhecidas mais parecidas e oferece-se para analisar a
frase corrigida.

Utilização:
    python sugestoes.py                  (pede a frase ao utilizador)
    python sugestoes.py sentences/1.txt  (lê a frase de um ficheiro)
"""

import difflib
import sys

from parser import grammar, np_chunk, parser, preprocess

# Vocabulário completo: todos os símbolos terminais (strings) da gramática.
VOCABULARIO = sorted({
    simbolo
    for producao in grammar.productions()
    for simbolo in producao.rhs()
    if isinstance(simbolo, str)
})


def palavras_desconhecidas(palavras):
    """Devolve as palavras que não fazem parte do vocabulário."""
    return [p for p in palavras if p not in VOCABULARIO]


def sugerir(palavra, n=3, limite=0.6):
    """
    Devolve até `n` palavras do vocabulário semelhantes a `palavra`.
    Usa a medida de semelhança do difflib (0 = nada a ver, 1 = igual);
    só são devolvidas palavras com semelhança >= `limite`.
    """
    return difflib.get_close_matches(palavra, VOCABULARIO, n=n, cutoff=limite)


def corrigir(palavras):
    """
    Substitui cada palavra desconhecida pela sugestão mais próxima.
    Devolve a lista corrigida, ou None se alguma palavra não tiver sugestão.
    """
    corrigidas = []
    for palavra in palavras:
        if palavra in VOCABULARIO:
            corrigidas.append(palavra)
            continue
        sugestoes = sugerir(palavra)
        if not sugestoes:
            return None
        corrigidas.append(sugestoes[0])
    return corrigidas


def analisar(palavras):
    """Analisa a lista de palavras e imprime as árvores e os NP chunks."""
    arvores = list(parser.parse(palavras))
    if not arvores:
        print("Could not parse sentence.")
        return
    for arvore in arvores:
        arvore.pretty_print()
        print("Noun Phrase Chunks")
        for np in np_chunk(arvore):
            print(" ".join(np.flatten()))


def main():
    # Lê a frase de um ficheiro ou do teclado (igual ao parser.py)
    if len(sys.argv) == 2:
        with open(sys.argv[1]) as f:
            frase = f.read()
    else:
        frase = input("Sentence: ")

    try:
        palavras = preprocess(frase)
    except LookupError:
        sys.exit("Tokenizador do NLTK em falta. Corre:\n"
                 "python -c \"import nltk; nltk.download('punkt_tab')\"")

    desconhecidas = palavras_desconhecidas(palavras)

    # Todas as palavras são conhecidas: análise normal
    if not desconhecidas:
        analisar(palavras)
        return

    # Mostra cada palavra desconhecida e as respetivas sugestões
    for palavra in desconhecidas:
        sugestoes = sugerir(palavra)
        if sugestoes:
            alternativas = " ou ".join(f'"{s}"' for s in sugestoes)
            print(f'Palavra desconhecida: "{palavra}". '
                  f"Querias dizer {alternativas}?")
        else:
            print(f'Palavra desconhecida: "{palavra}" (sem sugestões).')

    # Se todas as palavras tiverem sugestão, propõe a frase corrigida
    corrigida = corrigir(palavras)
    if corrigida is None:
        print("Não é possível corrigir a frase automaticamente.")
        return

    print(f"\nFrase corrigida: {' '.join(corrigida)}")
    try:
        resposta = input("Analisar a frase corrigida? [S/n] ")
    except EOFError:
        resposta = "n"
    if resposta.strip().lower() in ("", "s", "sim", "y", "yes"):
        analisar(corrigida)


if __name__ == "__main__":
    main()
