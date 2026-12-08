"""
Feature complexa: análise das funções sintáticas em português.

A partir da árvore produzida pelo parser, identifica as funções sintáticas
de cada constituinte da frase (sujeito, predicado, complemento direto,
complementos circunstanciais, modificadores do nome, ...), classifica as
orações e as conjunções, e traduz para português o núcleo de cada
constituinte. O resultado é apresentado como uma árvore em texto.

Utilização:
    python funcoes_sintaticas.py                   (pede a frase)
    python funcoes_sintaticas.py sentences/4.txt   (lê de um ficheiro)
    python funcoes_sintaticas.py sentences/9.txt --todas
    python funcoes_sintaticas.py sentences/10.txt --compacto
"""

import argparse
import sys

from nltk import Tree

from parser import parser, preprocess

# ---------------------------------------------------------------------------
# Conhecimento linguístico (glossário e classes de palavras)
# ---------------------------------------------------------------------------

# Tradução de cada palavra do vocabulário (verbos no infinitivo)
GLOSSARIO = {
    # Adjetivos
    "country": "campestre", "dreadful": "terrível",
    "enigmatical": "enigmático", "little": "pequeno",
    "moist": "húmido", "red": "vermelho",
    # Advérbios
    "down": "para baixo", "here": "aqui", "never": "nunca",
    # Conjunções
    "and": "e", "until": "até que",
    # Determinantes
    "a": "um/uma", "an": "um/uma", "his": "seu/sua, dele",
    "my": "meu/minha", "the": "o/a",
    # Nomes e pronomes
    "armchair": "poltrona", "companion": "companheiro", "day": "dia",
    "door": "porta", "hand": "mão", "he": "ele",
    "himself": "si mesmo", "holmes": "Holmes", "home": "casa",
    "i": "eu", "mess": "estado lastimável", "paint": "tinta",
    "palm": "palma", "pipe": "cachimbo", "she": "ela",
    "smile": "sorriso", "thursday": "quinta-feira", "walk": "passeio",
    "we": "nós", "word": "palavra",
    # Preposições
    "at": "em/a", "before": "antes de", "in": "em", "of": "de",
    "on": "em", "to": "para",
    # Verbos
    "arrived": "chegar", "came": "vir", "chuckled": "rir-se",
    "had": "ter", "lit": "acender", "said": "dizer", "sat": "sentar-se",
    "smiled": "sorrir", "tell": "contar", "were": "estar/ser",
}

PRONOMES_PESSOAIS = {"i", "he", "she", "we"}
PRONOMES_REFLEXOS = {"himself"}
NOMES_PROPRIOS = {"holmes", "thursday"}
# Tempo verbal (por omissão, pretérito perfeito)
TEMPOS_VERBAIS = {"tell": "infinitivo", "were": "pretérito imperfeito"}

ARTIGOS_DEFINIDOS = {"the"}
ARTIGOS_INDEFINIDOS = {"a", "an"}
POSSESSIVOS = {"his", "my"}

# Pistas semânticas para classificar complementos circunstanciais
NOMES_TEMPO = {"day", "thursday"}
NOMES_MODO = {"mess"}
NOMES_LUGAR = {"home"}
PREPOSICOES_TEMPO = {"before", "until"}
PREPOSICOES_LUGAR = {"at", "in", "on"}

ADVERBIOS = {
    "never": "Complemento circunstancial de tempo (negação)",
    "down": "Complemento circunstancial de lugar",
    "here": "Complemento circunstancial de lugar",
}

# Conjunção -> (classe da conjunção, função da 1.ª oração, da 2.ª oração)
CONJUNCOES = {
    "and": ("Conjunção coordenativa copulativa",
            "Oração coordenada", "Oração coordenada copulativa"),
    "until": ("Conjunção subordinativa temporal",
              "Oração subordinante",
              "Oração subordinada adverbial temporal"),
}


# ---------------------------------------------------------------------------
# Estrutura de resultado
# ---------------------------------------------------------------------------

class Funcao:
    """
    Um nó da análise: a função sintática (`papel`), as palavras que a
    desempenham (`texto`), uma nota opcional (classe/tradução) e os
    constituintes internos (`filhos`).
    """

    def __init__(self, papel, texto, nota="", filhos=None):
        self.papel = papel
        self.texto = texto
        self.nota = nota
        self.filhos = filhos or []


# ---------------------------------------------------------------------------
# Funções auxiliares sobre árvores
# ---------------------------------------------------------------------------

def texto(arvore):
    """Palavras de uma subárvore, separadas por espaços."""
    return " ".join(arvore.leaves())


def rotulos(arvore):
    """Tuplo com os rótulos dos filhos (lado direito da regra usada)."""
    return tuple(f.label() for f in arvore if isinstance(f, Tree))


def nucleo_nome(np):
    """Devolve o nome que é núcleo de um NP (desce por NP -> NP PP)."""
    for filho in np:
        if filho.label() == "N":
            return filho[0]
        if filho.label() == "NP":
            return nucleo_nome(filho)
    return None


def verbo_principal(vp):
    """Devolve o primeiro verbo encontrado dentro de um VP."""
    for sub in vp.subtrees(lambda t: t.label() == "V"):
        return sub[0]
    return None


def classe_nome(palavra):
    """Classifica um nome: pronome pessoal/reflexo, próprio ou comum."""
    if palavra in PRONOMES_PESSOAIS:
        return "pronome pessoal"
    if palavra in PRONOMES_REFLEXOS:
        return "pronome reflexo"
    if palavra in NOMES_PROPRIOS:
        return "nome próprio"
    return "nome comum"


def classe_determinante(palavra):
    """Classifica um determinante: artigo definido/indefinido, possessivo."""
    if palavra in ARTIGOS_DEFINIDOS:
        return "artigo definido"
    if palavra in ARTIGOS_INDEFINIDOS:
        return "artigo indefinido"
    if palavra in POSSESSIVOS:
        return "determinante possessivo"
    return "determinante"


def traduzir(palavra):
    """Tradução da palavra (ou '?' se não estiver no glossário)."""
    return GLOSSARIO.get(palavra, "?")


# ---------------------------------------------------------------------------
# Análise dos grupos nominais (NP) e preposicionais (PP)
# ---------------------------------------------------------------------------

def partes_np(np):
    """Lista as funções internas de um NP (determinante, núcleo, ...)."""
    if rotulos(np) == ("NP", "PP"):
        # NP -> NP PP: o PP modifica/complementa o nome
        pp = np[1]
        preposicao = pp[0][0]
        if preposicao == "of":
            papel = "Complemento do nome"
        else:
            papel = "Modificador do nome (preposicional)"
        return partes_np(np[0]) + [analisar_pp(pp, papel)]

    partes = []
    for filho in np:
        if filho.label() == "Det":
            palavra = filho[0]
            partes.append(Funcao(
                "Determinante", palavra,
                f"{classe_determinante(palavra)}: {traduzir(palavra)}"))
        elif filho.label() == "AP":
            adjetivos = filho.leaves()
            traducoes = ", ".join(traduzir(a) for a in adjetivos)
            partes.append(Funcao("Modificador do nome (adjetival)",
                                 texto(filho), traducoes))
        elif filho.label() == "N":
            palavra = filho[0]
            partes.append(Funcao(
                "Núcleo", palavra,
                f"{classe_nome(palavra)}: {traduzir(palavra)}"))
    return partes


def analisar_np(np, papel):
    """Cria a função de um NP. Um NP com uma só palavra não é expandido."""
    partes = partes_np(np)
    if len(partes) == 1 and partes[0].papel == "Núcleo":
        return Funcao(papel, texto(np), partes[0].nota)
    return Funcao(papel, texto(np), filhos=partes)


def analisar_pp(pp, papel):
    """Cria a função de um PP: preposição + grupo nominal."""
    preposicao = pp[0][0]
    return Funcao(papel, texto(pp), filhos=[
        Funcao("Preposição", preposicao, traduzir(preposicao)),
        analisar_np(pp[1], "Grupo nominal"),
    ])


# ---------------------------------------------------------------------------
# Classificação dos complementos do verbo
# ---------------------------------------------------------------------------

def papel_np_verbal(np, verbo):
    """Função de um NP que segue diretamente o verbo."""
    nome = nucleo_nome(np)
    if nome in NOMES_TEMPO:
        # "arrived the day ..." -> indica quando
        return "Complemento circunstancial de tempo"
    if nome in NOMES_LUGAR and verbo in ("came", "arrived"):
        # "came home" -> indica para onde
        return "Complemento circunstancial de lugar"
    return "Complemento direto"


def papel_pp_verbal(pp):
    """Função de um PP ligado ao verbo, a partir da preposição e do nome."""
    preposicao = pp[0][0]
    nome = nucleo_nome(pp[1])
    if preposicao in PREPOSICOES_TEMPO or nome in NOMES_TEMPO:
        return "Complemento circunstancial de tempo"
    if nome in NOMES_MODO:
        return "Complemento circunstancial de modo"
    if preposicao == "to":
        return "Complemento indireto"
    if preposicao in PREPOSICOES_LUGAR:
        return "Complemento circunstancial de lugar"
    return "Complemento circunstancial"


def funcao_verbo(palavra):
    """Função do verbo, com o infinitivo em português e o tempo verbal."""
    tempo = TEMPOS_VERBAIS.get(palavra, "pretérito perfeito")
    return Funcao("Verbo", palavra, f"{traduzir(palavra)}, {tempo}")


# ---------------------------------------------------------------------------
# Análise do predicado (VP) e das orações (S)
# ---------------------------------------------------------------------------

def funcoes_predicado(vp):
    """
    Percorre um VP e devolve a lista das suas funções (verbo, complementos).
    As regras recursivas (VP -> VP PP, VP Adv, Adv VP) são "achatadas",
    de forma a listar todos os constituintes ao mesmo nível.
    """
    if rotulos(vp) == ("VP", "Conj", "VP"):
        # Predicado composto: dois predicados ligados por conjunção
        conjuncao = vp[1][0]
        classe = CONJUNCOES.get(conjuncao, ("Conjunção", "", ""))[0]
        return [Funcao("Predicado composto", texto(vp), filhos=[
            Funcao("Predicado 1", texto(vp[0]),
                   filhos=funcoes_predicado(vp[0])),
            Funcao(classe, conjuncao, traduzir(conjuncao)),
            Funcao("Predicado 2", texto(vp[2]),
                   filhos=funcoes_predicado(vp[2])),
        ])]

    verbo = verbo_principal(vp)
    funcoes = []
    for filho in vp:
        rotulo = filho.label()
        if rotulo == "VP":
            funcoes += funcoes_predicado(filho)
        elif rotulo == "V":
            funcoes.append(funcao_verbo(filho[0]))
        elif rotulo == "NP":
            funcoes.append(analisar_np(filho, papel_np_verbal(filho, verbo)))
        elif rotulo == "PP":
            funcoes.append(analisar_pp(filho, papel_pp_verbal(filho)))
        elif rotulo == "Adv":
            palavra = filho[0]
            funcoes.append(Funcao(ADVERBIOS.get(palavra, "Advérbio"),
                                  palavra, traduzir(palavra)))
    return funcoes


def analisar_oracao(s, papel):
    """Analisa um S: oração simples (NP VP) ou duas orações ligadas."""
    if rotulos(s) == ("S", "Conj", "S"):
        conjuncao = s[1][0]
        classe, papel1, papel2 = CONJUNCOES.get(
            conjuncao, ("Conjunção", "Oração", "Oração"))
        return Funcao(papel, texto(s), filhos=[
            analisar_oracao(s[0], papel1),
            Funcao(classe, conjuncao, traduzir(conjuncao)),
            analisar_oracao(s[2], papel2),
        ])

    sujeito, predicado = s[0], s[1]
    funcoes = funcoes_predicado(predicado)

    # Se todo o predicado for composto, evita um nível repetido na árvore
    if len(funcoes) == 1 and funcoes[0].papel == "Predicado composto":
        no_predicado = Funcao("Predicado composto", texto(predicado),
                              filhos=funcoes[0].filhos)
    else:
        no_predicado = Funcao("Predicado", texto(predicado), filhos=funcoes)

    return Funcao(papel, texto(s), filhos=[
        analisar_np(sujeito, "Sujeito"),
        no_predicado,
    ])


def tipo_frase(arvore):
    """Frase simples (uma oração) ou complexa (várias orações)."""
    if rotulos(arvore) == ("S", "Conj", "S"):
        conjuncao = arvore[1][0]
        if conjuncao == "until":
            return "Frase complexa (subordinação)"
        return "Frase complexa (coordenação)"
    return "Frase simples"


# ---------------------------------------------------------------------------
# Apresentação
# ---------------------------------------------------------------------------

def desenhar(funcao, compacto=False, prefixo="", ultimo=True, raiz=True):
    """Devolve as linhas da árvore de funções, com ramos em texto."""
    linha = f"{funcao.papel}: {funcao.texto}"
    if funcao.nota:
        linha += f"  ({funcao.nota})"

    if raiz:
        linhas = [linha]
        prefixo_filhos = ""
    else:
        linhas = [prefixo + ("└─ " if ultimo else "├─ ") + linha]
        prefixo_filhos = prefixo + ("   " if ultimo else "│  ")

    filhos = funcao.filhos
    # No modo compacto não se expande o interior dos grupos nominais
    if compacto and not funcao.papel.startswith(("Oração", "Frase",
                                                 "Predicado")):
        filhos = []

    for i, filho in enumerate(filhos):
        linhas += desenhar(filho, compacto, prefixo_filhos,
                           i == len(filhos) - 1, raiz=False)
    return linhas


def main():
    argumentos = argparse.ArgumentParser(
        description="Análise das funções sintáticas em português.")
    argumentos.add_argument("ficheiro", nargs="?",
                            help="ficheiro com a frase (por omissão, pede-a)")
    argumentos.add_argument("--todas", action="store_true",
                            help="analisar todas as árvores (interpretações)")
    argumentos.add_argument("--compacto", action="store_true",
                            help="não expandir o interior dos grupos")
    args = argumentos.parse_args()

    if args.ficheiro:
        with open(args.ficheiro) as f:
            frase = f.read()
    else:
        frase = input("Sentence: ")

    try:
        palavras = preprocess(frase)
        arvores = list(parser.parse(palavras))
    except LookupError:
        sys.exit("Tokenizador do NLTK em falta. Corre:\n"
                 "python -c \"import nltk; nltk.download('punkt_tab')\"")
    except ValueError as e:
        sys.exit(f"{e}\nSugestão: experimenta python sugestoes.py")

    if not arvores:
        sys.exit("Could not parse sentence.")

    escolhidas = arvores if args.todas else arvores[:1]
    for i, arvore in enumerate(escolhidas, start=1):
        if len(arvores) > 1:
            print(f"=== Interpretação {i} de {len(arvores)} ===")
        raiz = analisar_oracao(arvore, tipo_frase(arvore))
        print("\n".join(desenhar(raiz, args.compacto)))
        print()

    if len(arvores) > 1 and not args.todas:
        print(f"Nota: a frase é ambígua ({len(arvores)} árvores). "
              "Usa --todas para ver todas as interpretações.")


if __name__ == "__main__":
    main()
