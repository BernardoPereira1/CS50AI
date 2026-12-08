import nltk
import sys

# Vocabulário (fornecido pelo CS50): associa cada palavra à sua categoria.
TERMINALS = """
Adj -> "country" | "dreadful" | "enigmatical" | "little" | "moist" | "red"
Adv -> "down" | "here" | "never"
Conj -> "and" | "until"
Det -> "a" | "an" | "his" | "my" | "the"
N -> "armchair" | "companion" | "day" | "door" | "hand" | "he" | "himself"
N -> "holmes" | "home" | "i" | "mess" | "paint" | "palm" | "pipe" | "she"
N -> "smile" | "thursday" | "walk" | "we" | "word"
P -> "at" | "before" | "in" | "of" | "on" | "to"
V -> "arrived" | "came" | "chuckled" | "had" | "lit" | "said" | "sat"
V -> "smiled" | "tell" | "were"
"""

# Regras de produção da gramática.
#   S  : frase (sujeito + predicado, ou duas frases ligadas por conjunção)
#   NP : sintagma nominal   ("holmes", "the red armchair", "the palm of my hand")
#   VP : sintagma verbal    ("sat", "lit a pipe", "never said a word")
#   AP : sintagma adjetival ("little moist red") -> permite vários adjetivos
#   PP : sintagma preposicional ("in the red armchair")
NONTERMINALS = """
S -> NP VP | S Conj S

NP -> N | Det N | Det AP N | NP PP
AP -> Adj | Adj AP

VP -> V | V NP | VP PP | VP Adv | Adv VP | VP Conj VP

PP -> P NP
"""

grammar = nltk.CFG.fromstring(NONTERMINALS + TERMINALS)
parser = nltk.ChartParser(grammar)


def main():

    # Se for indicado um ficheiro, lê a frase a partir dele
    if len(sys.argv) == 2:
        with open(sys.argv[1]) as f:
            s = f.read()

    # Caso contrário, pede a frase ao utilizador
    else:
        s = input("Sentence: ")

    # Converte a frase numa lista de palavras
    try:
        s = preprocess(s)
    except LookupError:
        sys.exit("Tokenizador do NLTK em falta. Corre:\n"
                 "python -c \"import nltk; nltk.download('punkt_tab')\"")

    # Tenta analisar a frase (ValueError = palavra fora do vocabulário)
    try:
        trees = list(parser.parse(s))
    except ValueError as e:
        print(e)
        return
    if not trees:
        print("Could not parse sentence.")
        return

    # Imprime cada árvore possível e os respetivos noun phrase chunks
    for tree in trees:
        tree.pretty_print()

        print("Noun Phrase Chunks")
        for np in np_chunk(tree):
            print(" ".join(np.flatten()))


def preprocess(sentence):
    """
    Converte `sentence` numa lista de palavras em minúsculas,
    descartando os tokens que não contêm nenhum carácter alfabético
    (pontuação, números, etc.).
    """
    tokens = nltk.word_tokenize(sentence.lower())
    return [token for token in tokens if any(c.isalpha() for c in token)]


def np_chunk(tree):
    """
    Devolve a lista de todos os noun phrase chunks da árvore,
    isto é, as subárvores com rótulo "NP" que não contêm
    nenhuma outra subárvore "NP" no seu interior.
    """
    chunks = []
    for subtree in tree.subtrees(lambda t: t.label() == "NP"):
        # subtrees() inclui a própria subárvore, por isso contamos
        # quantos NP existem: se houver só 1, é a própria (NP mínima)
        nps = list(subtree.subtrees(lambda t: t.label() == "NP"))
        if len(nps) == 1:
            chunks.append(subtree)
    return chunks


if __name__ == "__main__":
    main()
