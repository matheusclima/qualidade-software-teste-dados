"""Mesma tarefa de script.py, agora com pandas (dica opcional do enunciado).

As duas versões têm o mesmo contrato: mesmas exceções, mesmas mensagens de erro
e a mesma média. A diferença está em como a validação é feita — aqui de forma
vetorizada, sobre a coluna inteira, em vez de linha por linha.

Uso:
    python script_pandas.py [caminho_do_csv]
"""

import sys
from pathlib import Path

import pandas as pd

from script import MEDIA_APROVACAO, NOTA_MAXIMA, NOTA_MINIMA


def media_notas(notas):
    """Média de uma Series (ou de qualquer sequência numérica).

    Levanta ValueError se estiver vazia e TypeError se a coluna não for numérica.
    """
    serie = pd.Series(notas, dtype="object" if len(notas) == 0 else None)
    if serie.empty:
        raise ValueError("Lista de notas vazia")
    if pd.api.types.is_bool_dtype(serie):
        raise TypeError(f"Nota não numérica: {serie.iloc[0]!r}")
    if not pd.api.types.is_numeric_dtype(serie):
        # dtype object: pode ter string, None ou bool misturado com número
        ruins = serie[serie.map(lambda v: isinstance(v, bool) or not isinstance(v, (int, float)))]
        raise TypeError(f"Nota não numérica: {ruins.iloc[0]!r}")
    return float(serie.mean())


def carregar_notas(caminho):
    """Lê o CSV com pandas e devolve um DataFrame validado (colunas aluno, nota).

    Levanta FileNotFoundError se o arquivo não existe e ValueError se o cabeçalho
    não tem as colunas obrigatórias ou se alguma nota é inválida.
    """
    caminho = Path(caminho)
    if not caminho.is_file():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    # dtype=str: deixa a conversão a cargo da validação, e não do parser do pandas,
    # que transformaria "abc" em coluna object e 11 em nota aceita.
    df = pd.read_csv(caminho, dtype=str, keep_default_na=False)

    faltando = {"aluno", "nota"} - set(df.columns)
    if faltando:
        raise ValueError(
            f"Colunas obrigatórias ausentes no CSV: {', '.join(sorted(faltando))}"
        )

    df = df[["aluno", "nota"]].copy()
    df["aluno"] = df["aluno"].str.strip()
    # +2: linha 1 é o cabeçalho e o índice do pandas começa em 0
    linha = df.index + 2

    vazios = df["aluno"] == ""
    if vazios.any():
        raise ValueError(f"Linha {linha[vazios][0]}: nome do aluno vazio")

    bruta = df["nota"].str.strip().str.replace(",", ".", regex=False)
    df["nota"] = pd.to_numeric(bruta, errors="coerce")

    invalidas = df["nota"].isna()
    if invalidas.any():
        i = invalidas.to_numpy().argmax()
        raise ValueError(
            f"Linha {linha[i]}: nota inválida para {df['aluno'].iloc[i]!r}: "
            f"{bruta.iloc[i]!r}"
        )

    fora = ~df["nota"].between(NOTA_MINIMA, NOTA_MAXIMA)
    if fora.any():
        i = fora.to_numpy().argmax()
        raise ValueError(
            f"Linha {linha[i]}: nota fora da faixa {NOTA_MINIMA:g}-{NOTA_MAXIMA:g} "
            f"para {df['aluno'].iloc[i]!r}: {df['nota'].iloc[i]:g}"
        )

    return df.reset_index(drop=True)


def main(caminho="notas.csv"):
    df = carregar_notas(caminho)
    media = media_notas(df["nota"])
    df["situacao"] = df["nota"].map(
        lambda n: "aprovado" if n >= MEDIA_APROVACAO else "reprovado"
    )

    print(f"Arquivo: {caminho}")
    print(f"Alunos: {len(df)}")
    print(f"Média da turma: {media:.2f}")
    aprovados = int((df["situacao"] == "aprovado").sum())
    print(f"Aprovados (nota >= {MEDIA_APROVACAO:g}): {aprovados}/{len(df)}")
    print(df.to_string(index=False))
    return media


if __name__ == "__main__":  # pragma: no cover - ponto de entrada da linha de comando
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else "notas.csv")
    except (FileNotFoundError, ValueError, TypeError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        sys.exit(1)
