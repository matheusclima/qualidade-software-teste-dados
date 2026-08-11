"""Processamento de um dataset de notas (CSV com as colunas "aluno" e "nota").

Uso:
    python script.py [caminho_do_csv]
"""

import csv
import sys
from pathlib import Path

NOTA_MINIMA = 0.0
NOTA_MAXIMA = 10.0
MEDIA_APROVACAO = 7.0


def media_notas(notas):
    """Média aritmética de uma sequência de notas numéricas.

    Levanta ValueError se a sequência estiver vazia e TypeError se algum item
    não for numérico (bool é rejeitado de propósito: True/False não são notas).
    """
    notas = list(notas)
    if not notas:
        raise ValueError("Lista de notas vazia")
    for nota in notas:
        if isinstance(nota, bool) or not isinstance(nota, (int, float)):
            raise TypeError(f"Nota não numérica: {nota!r}")
    return sum(notas) / len(notas)


def carregar_notas(caminho):
    """Lê o CSV e devolve uma lista de tuplas (aluno, nota).

    Levanta FileNotFoundError se o arquivo não existe e ValueError se o
    cabeçalho não tem as colunas obrigatórias ou se alguma nota é inválida.
    """
    caminho = Path(caminho)
    if not caminho.is_file():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    with caminho.open(newline="", encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo)
        colunas = set(leitor.fieldnames or [])
        faltando = {"aluno", "nota"} - colunas
        if faltando:
            raise ValueError(
                f"Colunas obrigatórias ausentes no CSV: {', '.join(sorted(faltando))}"
            )

        alunos = []
        # leitor.line_num aponta a linha física do arquivo, útil na mensagem de erro
        for linha in leitor:
            aluno = (linha["aluno"] or "").strip()
            bruta = (linha["nota"] or "").strip()
            if not aluno:
                raise ValueError(f"Linha {leitor.line_num}: nome do aluno vazio")
            try:
                nota = float(bruta.replace(",", "."))
            except ValueError:
                raise ValueError(
                    f"Linha {leitor.line_num}: nota inválida para {aluno!r}: {bruta!r}"
                ) from None
            if not NOTA_MINIMA <= nota <= NOTA_MAXIMA:
                raise ValueError(
                    f"Linha {leitor.line_num}: nota fora da faixa "
                    f"{NOTA_MINIMA:g}-{NOTA_MAXIMA:g} para {aluno!r}: {nota:g}"
                )
            alunos.append((aluno, nota))

    return alunos


def main(caminho="notas.csv"):
    alunos = carregar_notas(caminho)
    media = media_notas([nota for _, nota in alunos])
    aprovados = [aluno for aluno, nota in alunos if nota >= MEDIA_APROVACAO]

    print(f"Arquivo: {caminho}")
    print(f"Alunos: {len(alunos)}")
    print(f"Média da turma: {media:.2f}")  # arredonda só na apresentação
    print(f"Aprovados (nota >= {MEDIA_APROVACAO:g}): {len(aprovados)}/{len(alunos)}")
    for aluno, nota in alunos:
        situacao = "aprovado" if nota >= MEDIA_APROVACAO else "reprovado"
        print(f"  {aluno:<12} {nota:5.1f}  {situacao}")
    return media


if __name__ == "__main__":  # pragma: no cover - ponto de entrada da linha de comando
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else "notas.csv")
    except (FileNotFoundError, ValueError, TypeError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        sys.exit(1)
