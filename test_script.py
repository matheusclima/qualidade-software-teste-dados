"""Testes automatizados do processamento de notas (pytest).

Três casos, um por cenário exigido no enunciado: dados corretos, dados
corrompidos e cenário-limite. Testam a implementação com pandas
(`script_pandas`), que é a usada como entrega principal.
"""

from pathlib import Path

import pytest

from script_pandas import carregar_notas, media_notas

BASE = Path(__file__).parent


# --- 1. Dados corretos -------------------------------------------------------


def test_dados_validos():
    df = carregar_notas(BASE / "notas.csv")
    assert len(df) == 5
    assert df.loc[0, "aluno"] == "Ana Souza"
    assert media_notas(df["nota"]) == pytest.approx(7.2)


# --- 2. Dados corrompidos ----------------------------------------------------


def test_nota_invalida():
    # notas_invalido.csv tem "abc" na linha 3; o erro deve apontar a linha
    with pytest.raises(ValueError, match="Linha 3: nota inválida"):
        carregar_notas(BASE / "notas_invalido.csv")


# --- 3. Cenário-limite -------------------------------------------------------


def test_turma_vazia(tmp_path):
    csv = tmp_path / "vazio.csv"
    csv.write_text("aluno,nota\n", encoding="utf-8")
    assert carregar_notas(csv).empty
    with pytest.raises(ValueError, match="vazia"):
        media_notas(carregar_notas(csv)["nota"])
