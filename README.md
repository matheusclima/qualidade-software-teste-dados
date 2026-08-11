# Trabalho Prático — Qualidade de Software

Script de processamento de um dataset de notas (CSV com as colunas `aluno` e `nota`) e sua
suíte de testes automatizados em pytest.

Disciplina: Qualidade de Software — Prof. Ingo Wolter (Estácio).

## Arquivos

| Arquivo | Descrição |
|---|---|
| `script_pandas.py` | entrega principal: leitura e validação com pandas |
| `script.py` | versão equivalente só com biblioteca padrão (`csv`, `pathlib`) |
| `test_script.py` | 3 casos: dados válidos, dados corrompidos, cenário-limite |
| `notas.csv` | dataset de exemplo (5 alunos) |
| `notas_invalido.csv` | dataset corrompido (nota `abc`), usado por um dos testes |
| `relatorio.html` / `relatorio.pdf` | relatório do trabalho |

## Como rodar

```bash
pip install -r requirements.txt

python script.py               # versão stdlib, usa notas.csv
python script_pandas.py        # versão pandas
python script.py outro.csv     # outro dataset
```

## Testes e cobertura

```bash
python -m pytest -v

python -m coverage run -m pytest -q
python -m coverage report -m --include="script_pandas.py"   # 64%
python -m coverage html                                     # relatório em htmlcov/
```

Os 3 casos cobrem 64% do módulo. As linhas descobertas são as validações que nenhum deles
aciona (arquivo inexistente, coluna ausente, nota fora da faixa, entrada não numérica) e a
`main` — está detalhado no relatório.
