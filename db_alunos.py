"""Acesso ao banco SQLite do sistema de cadastro de alunos."""

from __future__ import annotations

import csv
import re
import sqlite3
from pathlib import Path
from typing import Mapping


PASTA_PROJETO = Path(__file__).resolve().parent
BANCO_PADRAO = PASTA_PROJETO / "alunos.sqlite3"
SCRIPT_SQL = PASTA_PROJETO / "banco.sql"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def criar_conexao(caminho: str | Path = BANCO_PADRAO) -> sqlite3.Connection:
    """Abre uma conexão e habilita as chaves estrangeiras do SQLite."""
    conexao = sqlite3.connect(caminho)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def criar_tabela(caminho: str | Path = BANCO_PADRAO) -> None:
    """Executa o script SQL versionado para criar a tabela de alunos."""
    with criar_conexao(caminho) as conexao:
        conexao.executescript(SCRIPT_SQL.read_text(encoding="utf-8"))


def validar_dados(dados: Mapping[str, str]) -> dict[str, str]:
    """Valida e normaliza os campos antes de inserir ou editar um aluno."""
    aluno = {
        "matricula": str(dados.get("matricula", "")).strip(),
        "nome": str(dados.get("nome", "")).strip(),
        "curso": str(dados.get("curso", "")).strip(),
        "email": str(dados.get("email", "")).strip(),
    }

    obrigatorios = {
        "matrícula": aluno["matricula"],
        "nome": aluno["nome"],
        "curso": aluno["curso"],
    }
    faltantes = [campo for campo, valor in obrigatorios.items() if not valor]
    if faltantes:
        raise ValueError("Preencha os campos obrigatórios: " + ", ".join(faltantes) + ".")

    if aluno["email"] and not EMAIL_RE.fullmatch(aluno["email"]):
        raise ValueError("Informe um e-mail válido ou deixe o campo em branco.")

    return aluno


def inserir_aluno(
    dados: Mapping[str, str],
    caminho: str | Path = BANCO_PADRAO,
) -> None:
    """Insere um aluno; a matrícula duplicada é rejeitada pela chave primária."""
    aluno = validar_dados(dados)
    with criar_conexao(caminho) as conexao:
        conexao.execute(
            """
            INSERT INTO alunos (matricula, nome, curso, email)
            VALUES (:matricula, :nome, :curso, :email)
            """,
            aluno,
        )


def buscar_aluno(
    matricula: str,
    caminho: str | Path = BANCO_PADRAO,
) -> dict[str, str] | None:
    """Busca um aluno pela matrícula exata."""
    with criar_conexao(caminho) as conexao:
        linha = conexao.execute(
            """
            SELECT matricula, nome, curso, email
            FROM alunos
            WHERE matricula = ?
            """,
            (matricula.strip(),),
        ).fetchone()
    return dict(linha) if linha else None


def buscar_alunos(
    termo: str = "",
    caminho: str | Path = BANCO_PADRAO,
) -> list[dict[str, str]]:
    """Lista alunos ou filtra por trecho do nome ou da matrícula."""
    termo = termo.strip()
    with criar_conexao(caminho) as conexao:
        if termo:
            padrao = f"%{termo}%"
            linhas = conexao.execute(
                """
                SELECT matricula, nome, curso, email
                FROM alunos
                WHERE nome LIKE ? COLLATE NOCASE
                   OR matricula LIKE ? COLLATE NOCASE
                ORDER BY nome COLLATE NOCASE, matricula
                """,
                (padrao, padrao),
            ).fetchall()
        else:
            linhas = conexao.execute(
                """
                SELECT matricula, nome, curso, email
                FROM alunos
                ORDER BY nome COLLATE NOCASE, matricula
                """
            ).fetchall()
    return [dict(linha) for linha in linhas]


def listar_todos(caminho: str | Path = BANCO_PADRAO) -> list[dict[str, str]]:
    """Retorna todos os alunos cadastrados."""
    return buscar_alunos("", caminho)


def atualizar_aluno(
    matricula_original: str,
    dados: Mapping[str, str],
    caminho: str | Path = BANCO_PADRAO,
) -> bool:
    """Atualiza os dados de um aluno, permitindo trocar a matrícula."""
    aluno = validar_dados(dados)
    with criar_conexao(caminho) as conexao:
        cursor = conexao.execute(
            """
            UPDATE alunos
            SET matricula = :matricula, nome = :nome,
                curso = :curso, email = :email
            WHERE matricula = :matricula_original
            """,
            {**aluno, "matricula_original": matricula_original.strip()},
        )
    return cursor.rowcount > 0


def excluir_aluno(
    matricula: str,
    caminho: str | Path = BANCO_PADRAO,
) -> bool:
    """Exclui um aluno pela matrícula e informa se havia registro."""
    with criar_conexao(caminho) as conexao:
        cursor = conexao.execute(
            "DELETE FROM alunos WHERE matricula = ?",
            (matricula.strip(),),
        )
    return cursor.rowcount > 0


def exportar_csv(
    arquivo_csv: str | Path,
    caminho: str | Path = BANCO_PADRAO,
) -> int:
    """Exporta a lista atual para CSV UTF-8 com BOM para abrir no Excel."""
    alunos = listar_todos(caminho)
    destino = Path(arquivo_csv)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=["matricula", "nome", "curso", "email"],
            delimiter=";",
        )
        escritor.writeheader()
        escritor.writerows(alunos)
    return len(alunos)
