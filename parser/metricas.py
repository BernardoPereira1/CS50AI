"""
Feature regular: métricas das árvores sintáticas.

Calcula, para cada frase, um conjunto de métricas sobre as árvores geradas
pelo parser: número de árvores (ambiguidade), altura, número de nós, fator
de ramificação, número de sintagmas de cada tipo e número de NP chunks.

Utilização:
    python metricas.py                       (todas as frases de sentences/)
    python metricas.py sentences/9.txt       (uma frase, árvore a árvore)
    python metricas.py --csv metricas.csv    (exporta a tabela para CSV)
"""

import argparse
import csv
import os
import sys

from parser import np_chunk, parser, preprocess

# Tipos de sintagma contados (não-terminais da gramática)
SINTAGMAS = ("S", "NP", "VP", "PP", "AP")

# Colunas da tabela: (chave, cabeçalho)
COLUNAS = [
    ("frase", "Frase"),
    ("palavras", "Palavras"),
    ("arvores", "Árvores"),
    ("altura", "Altura"),
    ("nos", "Nós"),
    ("ramificacao", "Ramif."),
    ("S", "S"),
    ("NP", "NP"),
    ("VP", "VP"),
    ("PP", "PP"),
    ("AP", "AP"),
    ("chunks", "Chunks"),
]


def metricas_arvore(arvore):
    """
    Calcula as métricas estruturais de uma árvore:
      - altura: nº de níveis (nltk conta as folhas como um nível)
      - nos: nº total de nós (internos + folhas/palavras)
      - ramificacao: nº médio de filhos por nó interno
      - S, NP, VP, PP, AP: nº de sintagmas de cada tipo
      - chunks: nº de noun phrase chunks (NP mínimas)
    """
    internos = list(arvore.subtrees())
    arestas = sum(len(no) for no in internos)
    resultado = {
        "altura": arvore.height(),
        "nos": len(internos) + len(arvore.leaves()),
        "ramificacao": round(arestas / len(internos), 2),
        "chunks": len(np_chunk(arvore)),
    }
    for tipo in SINTAGMAS:
        resultado[tipo] = sum(1 for no in internos if no.label() == tipo)
    return resultado


def metricas_frase(nome, frase):
    """
    Calcula as métricas de uma frase. As métricas estruturais são as da
    primeira árvore; a coluna "arvores" indica quantas árvores existem.
    Devolve (linha da tabela, lista de árvores).
    """
    palavras = preprocess(frase)
    arvores = list(parser.parse(palavras))
    linha = {"frase": nome, "palavras": len(palavras), "arvores": len(arvores)}
    if arvores:
        linha.update(metricas_arvore(arvores[0]))
    return linha, arvores


def imprimir_tabela(linhas):
    """Imprime as linhas como uma tabela alinhada no terminal."""
    larguras = {
        chave: max(len(titulo), *(len(str(lin.get(chave, "-")))
                                  for lin in linhas))
        for chave, titulo in COLUNAS
    }
    print("  ".join(titulo.rjust(larguras[chave])
                    for chave, titulo in COLUNAS))
    print("  ".join("-" * larguras[chave] for chave, _ in COLUNAS))
    for linha in linhas:
        print("  ".join(str(linha.get(chave, "-")).rjust(larguras[chave])
                        for chave, _ in COLUNAS))


def media(linhas, chave):
    """Média de uma coluna, ignorando frases que não foram reconhecidas."""
    valores = [lin[chave] for lin in linhas if chave in lin]
    return round(sum(valores) / len(valores), 2) if valores else "-"


def ficheiros_frases(pasta="sentences"):
    """Lista os ficheiros .txt da pasta, ordenados numericamente."""
    nomes = [n for n in os.listdir(pasta) if n.endswith(".txt")]
    nomes.sort(key=lambda n: int(n[:-4]) if n[:-4].isdigit() else n)
    return [os.path.join(pasta, n) for n in nomes]


def relatorio_global(ficheiros, caminho_csv=None):
    """Tabela com uma linha por frase, médias e destaques."""
    linhas = []
    for caminho in ficheiros:
        with open(caminho) as f:
            nome = os.path.splitext(os.path.basename(caminho))[0]
            linha, _ = metricas_frase(nome, f.read())
            linhas.append(linha)

    imprimir_tabela(linhas)

    # Linha de médias
    medias = {"frase": "Média"}
    for chave, _ in COLUNAS[1:]:
        medias[chave] = media(linhas, chave)
    print()
    imprimir_tabela([medias])

    # Destaques
    validas = [lin for lin in linhas if lin["arvores"] > 0]
    falhadas = [lin["frase"] for lin in linhas if lin["arvores"] == 0]
    if validas:
        ambigua = max(validas, key=lambda lin: lin["arvores"])
        profunda = max(validas, key=lambda lin: lin["altura"])
        print(f"\nFrase mais ambígua: {ambigua['frase']} "
              f"({ambigua['arvores']} árvores)")
        print(f"Frase mais profunda: {profunda['frase']} "
              f"(altura {profunda['altura']})")
    print(f"Frases reconhecidas: {len(validas)}/{len(linhas)}")
    if falhadas:
        print(f"Frases não reconhecidas: {', '.join(falhadas)}")

    if caminho_csv:
        exportar_csv(linhas, caminho_csv)


def relatorio_frase(caminho, caminho_csv=None):
    """Para uma só frase, mostra as métricas de cada árvore possível."""
    with open(caminho) as f:
        frase = f.read()
    _, arvores = metricas_frase(caminho, frase)
    print(f"Frase: {frase.strip()}")
    if not arvores:
        print("Could not parse sentence.")
        return

    linhas = []
    for i, arvore in enumerate(arvores, start=1):
        linha = {"frase": f"Árvore {i}",
                 "palavras": len(arvore.leaves()),
                 "arvores": len(arvores)}
        linha.update(metricas_arvore(arvore))
        linhas.append(linha)
    imprimir_tabela(linhas)

    alturas = {lin["altura"] for lin in linhas}
    if len(arvores) > 1:
        print(f"\nA frase é ambígua: {len(arvores)} árvores, "
              f"alturas entre {min(alturas)} e {max(alturas)}.")

    if caminho_csv:
        exportar_csv(linhas, caminho_csv)


def exportar_csv(linhas, caminho):
    """Guarda as linhas da tabela num ficheiro CSV."""
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=[c for c, _ in COLUNAS],
                                  restval="")
        escritor.writeheader()
        escritor.writerows(linhas)
    print(f"\nTabela exportada para {caminho}")


def main():
    argumentos = argparse.ArgumentParser(
        description="Métricas das árvores sintáticas do parser.")
    argumentos.add_argument("ficheiro", nargs="?",
                            help="ficheiro com uma frase (por omissão: "
                                 "todas as frases de sentences/)")
    argumentos.add_argument("--csv", metavar="CAMINHO",
                            help="exportar a tabela para um ficheiro CSV")
    args = argumentos.parse_args()

    try:
        if args.ficheiro:
            relatorio_frase(args.ficheiro, args.csv)
        else:
            relatorio_global(ficheiros_frases(), args.csv)
    except LookupError:
        sys.exit("Tokenizador do NLTK em falta. Corre:\n"
                 "python -c \"import nltk; nltk.download('punkt_tab')\"")
    except ValueError as e:
        sys.exit(f"Erro: {e}")

    # Legenda das colunas
    print("\nAltura: nº de níveis da árvore | Nós: nós internos + palavras"
          "\nRamif.: nº médio de filhos por nó | Chunks: NP mínimas")


if __name__ == "__main__":
    main()
