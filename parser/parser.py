import nltk
import sys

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

NONTERMINALS = """
S -> N V
S -> NP VP
S -> S Conj S

NP -> N
NP -> Det N
NP -> Det Adj N
NP -> NP PP
NP -> NP Adv

VP -> V
VP -> V NP
VP -> V PP
VP -> V Adv
VP -> VP Conj VP

PP -> P NP
"""

grammar = nltk.CFG.fromstring(NONTERMINALS + TERMINALS)
parser = nltk.ChartParser(grammar)


def main():

    # If filename specified, read sentence from file
    if len(sys.argv) == 2:
        with open(sys.argv[1]) as f:
            s = f.read()

    # Otherwise, get sentence as input
    else:
        s = input("Sentence: ")

    # Convert input into list of words
    s = preprocess(s)

    # Attempt to parse sentence
    try:
        trees = list(parser.parse(s))
    except ValueError as e:
        print(e)
        return
    if not trees:
        print("Could not parse sentence.")
        return

    # Print each tree with noun phrase chunks
    for tree in trees:
        tree.pretty_print()

        print("Noun Phrase Chunks")
        for np in np_chunk(tree):
            print(" ".join(np.flatten()))


def preprocess(sentence):
    # Converte a frase para minúsculas e tokeniza em palavras.
    tokens = nltk.word_tokenize(sentence.lower())
    # Mantém apenas tokens que têm pelo menos uma letra (descarta pontuação/números puros).
    return [token for token in tokens if any(c.isalpha() for c in token)]


def np_chunk(tree):
    """
    Devolve todas as NP que NÃO contêm outras NP dentro delas (noun phrase chunks mínimas).
    Percorre toda a árvore recursivamente.
    """
    # Lista onde serão guardados os chunks mínimos (NP sem NP internas).
    chunks = []

    # Função auxiliar: verifica recursivamente se existe alguma NP descendente.
    def has_inner_np(node):
        if not isinstance(node, nltk.Tree):
            return False
        for child in node:
            if isinstance(child, nltk.Tree):
                if child.label() == "NP" or has_inner_np(child):
                    return True
        return False

    # Percorre cada subárvore rotulada como NP e guarda apenas as que não têm NP internas.
    for subtree in tree.subtrees(lambda t: isinstance(t, nltk.Tree) and t.label() == "NP"):
        if not has_inner_np(subtree):
            chunks.append(subtree)

    # Devolve a lista de NP mínimas.
    return chunks



if __name__ == "__main__":
    main()
