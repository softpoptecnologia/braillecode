"""
Narração em português da lógica do programa.
Espelho do CodeLogicNarrator do Flutter (flutter_llm).
"""

from __future__ import annotations

import re


def narrar(codigo_python: str) -> str:
    linhas = []
    for raw in codigo_python.replace("\t", "    ").splitlines():
        t = raw.strip()
        if t and not t.startswith("#"):
            linhas.append(raw)

    if not linhas:
        return (
            "Não consegui identificar um programa nos blocos. "
            "Tente outra foto com os blocos bem enquadrados."
        )

    partes: list[str] = [
        "Pronto. Li os blocos e montei o seguinte programa."
    ]
    variaveis: set[str] = set()
    passo = 0
    i = 0

    while i < len(linhas):
        raw = linhas[i]
        indent = _nivel_indent(raw)
        line = raw.strip()

        if line.startswith("if ") and line.endswith(":"):
            passo += 1
            condicao = line[3:-1].strip()
            partes.append(
                f"Passo {passo}: há uma decisão. "
                f"Se {_expr(condicao)}, então:"
            )
            i += 1
            entao: list[str] = []
            while i < len(linhas) and _nivel_indent(linhas[i]) > indent:
                inner = linhas[i].strip()
                if inner == "else:" or (
                    inner.startswith("elif ") and inner.endswith(":")
                ):
                    break
                entao.append(_stmt(inner, variaveis))
                i += 1
            partes.append(
                "nenhuma ação foi definida para o caso verdadeiro."
                if not entao
                else ". Depois, ".join(entao) + "."
            )

            if i < len(linhas) and linhas[i].strip() == "else:":
                partes.append("Caso contrário:")
                i += 1
                senao: list[str] = []
                while i < len(linhas) and _nivel_indent(linhas[i]) > indent:
                    senao.append(_stmt(linhas[i].strip(), variaveis))
                    i += 1
                partes.append(
                    "nenhuma ação no senão."
                    if not senao
                    else ". Depois, ".join(senao) + "."
                )
            continue

        passo += 1
        partes.append(f"Passo {passo}: {_stmt(line, variaveis)}.")
        i += 1

    if variaveis:
        nomes = sorted(variaveis)
        if len(nomes) == 1:
            partes.append(f"A variável usada foi {nomes[0]}.")
        else:
            partes.append(f"As variáveis usadas foram {', '.join(nomes)}.")

    partes.append("Esse é o programa construído a partir dos seus blocos.")
    return " ".join(partes)


def _nivel_indent(line: str) -> int:
    return (len(line) - len(line.lstrip(" "))) // 2


def _stmt(line: str, variaveis: set[str]) -> str:
    m = re.match(r"^print\s*\((.*)\)\s*$", line, re.I)
    if m:
        return f"mostro na saída {_expr(m.group(1).strip())}"

    m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)$", line)
    if m:
        nome, valor = m.group(1), m.group(2).strip()
        variaveis.add(nome)
        return (
            f"li a variável {nome} e guardei nela o valor {_expr(valor)}"
        )

    if line == "pass":
        return "não faço nada neste ponto"
    return f"executo {_expr(line)}"


def _expr(expression: str) -> str:
    e = expression.strip()
    m = re.match(r"""^["'](.*)["']$""", e)
    if m:
        return f'o texto "{m.group(1)}"'
    if re.match(r"^-?\d+(\.\d+)?$", e):
        return e

    reps = [
        ("<=", " menor ou igual a "),
        (">=", " maior ou igual a "),
        ("==", " igual a "),
        ("!=", " diferente de "),
        (" and ", " e "),
        (" or ", " ou "),
        (" not ", " não "),
        ("+", " mais "),
        ("-", " menos "),
        ("*", " vezes "),
        ("/", " dividido por "),
        ("%", " resto da divisão por "),
        (">", " maior que "),
        ("<", " menor que "),
        ("=", " igual a "),
    ]
    for a, b in reps:
        e = e.replace(a, b)
    return re.sub(r"\s+", " ", e).strip()
