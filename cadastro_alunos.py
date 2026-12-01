"""Interface gráfica do sistema de cadastro de alunos."""

from __future__ import annotations

import sqlite3
from pathlib import Path

try:
    import PySimpleGUI as sg
except ImportError:
    try:
        import FreeSimpleGUI as sg
    except ImportError as erro:
        raise SystemExit(
            "Instale a dependência com: python -m pip install -r requirements.txt"
        ) from erro

from db_alunos import (
    atualizar_aluno,
    buscar_alunos,
    criar_tabela,
    excluir_aluno,
    exportar_csv,
    inserir_aluno,
)


BANCO = Path(__file__).resolve().with_name("alunos.sqlite3")
COLUNAS = ["Matrícula", "Nome", "Curso", "E-mail"]


def criar_layout() -> list:
    """Monta o formulário, a busca, os comandos e a tabela de resultados."""
    return [
        [
            sg.Text(
                "CADASTRO DE ALUNOS",
                font=("Arial", 22, "bold"),
                text_color="#17324d",
                justification="center",
                expand_x=True,
            )
        ],
        [
            sg.Text(
                "Tarefa 04 • SQLite • INE5201",
                font=("Arial", 10),
                text_color="#52616b",
                justification="center",
                expand_x=True,
            )
        ],
        [
            sg.Frame(
                "Dados do aluno",
                [
                    [
                        sg.Text("Matrícula *", size=(12, 1)),
                        sg.Input(key="-MATRICULA-", size=(22, 1)),
                        sg.Text("Nome *", size=(10, 1)),
                        sg.Input(key="-NOME-", size=(36, 1)),
                    ],
                    [
                        sg.Text("Curso *", size=(12, 1)),
                        sg.Input(key="-CURSO-", size=(22, 1)),
                        sg.Text("E-mail", size=(10, 1)),
                        sg.Input(key="-EMAIL-", size=(36, 1)),
                    ],
                ],
                expand_x=True,
            )
        ],
        [
            sg.Button("Cadastrar", key="-CADASTRAR-", size=(12, 1)),
            sg.Button("Editar", key="-EDITAR-", size=(10, 1)),
            sg.Button("Excluir", key="-EXCLUIR-", size=(10, 1)),
            sg.Button("Limpar", key="-LIMPAR-", size=(10, 1)),
            sg.Button("Exportar CSV", key="-CSV-", size=(13, 1)),
        ],
        [
            sg.Text("Buscar por nome ou matrícula:", font=("Arial", 10, "bold")),
            sg.Input(key="-BUSCA-", size=(34, 1), enable_events=True),
            sg.Button("Buscar", key="-BUSCAR-", size=(10, 1)),
            sg.Button("Mostrar todos", key="-TODOS-", size=(12, 1)),
        ],
        [
            sg.Table(
                values=[],
                headings=COLUNAS,
                key="-TABELA-",
                auto_size_columns=False,
                col_widths=[14, 28, 24, 30],
                justification="left",
                num_rows=12,
                enable_events=True,
                select_mode=sg.TABLE_SELECT_MODE_BROWSE,
                alternating_row_color="#edf3f7",
                expand_x=True,
                expand_y=True,
            )
        ],
        [
            sg.Text(
                "Campos com * são obrigatórios. Selecione uma linha para editar ou excluir.",
                key="-STATUS-",
                size=(100, 2),
                font=("Arial", 10),
                text_color="#315b7d",
            )
        ],
        [sg.Button("Sair", key="-SAIR-", size=(10, 1))],
    ]


def main() -> None:
    """Inicializa o banco e processa os eventos da janela."""
    try:
        criar_tabela(BANCO)
    except (OSError, sqlite3.Error) as erro:
        sg.popup_error(f"Não foi possível preparar o banco de dados:\n{erro}")
        return

    janela = sg.Window(
        "Cadastro de Alunos — Tarefa 04",
        criar_layout(),
        finalize=True,
        resizable=True,
        size=(1040, 700),
        margins=(18, 16),
    )
    alunos_visiveis: list[dict[str, str]] = []
    matricula_original: str | None = None

    def atualizar_tabela(termo: str = "") -> None:
        nonlocal alunos_visiveis
        try:
            alunos_visiveis = buscar_alunos(termo, BANCO)
            linhas = [
                [
                    aluno["matricula"],
                    aluno["nome"],
                    aluno["curso"],
                    aluno["email"],
                ]
                for aluno in alunos_visiveis
            ]
            janela["-TABELA-"].update(values=linhas)
            janela["-STATUS-"].update(
                f"{len(linhas)} aluno(s) listado(s).",
                text_color="#315b7d",
            )
        except sqlite3.Error as erro:
            janela["-STATUS-"].update(
                f"Erro ao consultar o banco: {erro}",
                text_color="#a23b3b",
            )

    def limpar_formulario(limpar_busca: bool = False) -> None:
        nonlocal matricula_original
        matricula_original = None
        for chave in ("-MATRICULA-", "-NOME-", "-CURSO-", "-EMAIL-"):
            janela[chave].update("")
        janela["-TABELA-"].update(select_rows=[])
        if limpar_busca:
            janela["-BUSCA-"].update("")

    def dados_do_formulario(valores: dict) -> dict[str, str]:
        return {
            "matricula": valores.get("-MATRICULA-", ""),
            "nome": valores.get("-NOME-", ""),
            "curso": valores.get("-CURSO-", ""),
            "email": valores.get("-EMAIL-", ""),
        }

    atualizar_tabela()

    while True:
        evento, valores = janela.read()
        if evento in (sg.WIN_CLOSED, "-SAIR-"):
            break

        if evento == "-CADASTRAR-":
            try:
                inserir_aluno(dados_do_formulario(valores), BANCO)
                sg.popup_ok("Aluno cadastrado com sucesso.")
                limpar_formulario()
                atualizar_tabela(valores.get("-BUSCA-", ""))
            except ValueError as erro:
                sg.popup_error(str(erro))
            except sqlite3.IntegrityError:
                sg.popup_error("Essa matrícula já está cadastrada.")
            except sqlite3.Error as erro:
                sg.popup_error(f"Erro ao cadastrar aluno:\n{erro}")

        elif evento == "-EDITAR-":
            if matricula_original is None:
                sg.popup_error("Selecione um aluno na tabela antes de editar.")
                continue
            try:
                atualizado = atualizar_aluno(
                    matricula_original,
                    dados_do_formulario(valores),
                    BANCO,
                )
                if not atualizado:
                    sg.popup_error("O aluno selecionado não foi encontrado.")
                else:
                    sg.popup_ok("Cadastro atualizado com sucesso.")
                    limpar_formulario()
                    atualizar_tabela(valores.get("-BUSCA-", ""))
            except ValueError as erro:
                sg.popup_error(str(erro))
            except sqlite3.IntegrityError:
                sg.popup_error("A nova matrícula já pertence a outro aluno.")
            except sqlite3.Error as erro:
                sg.popup_error(f"Erro ao atualizar cadastro:\n{erro}")

        elif evento == "-EXCLUIR-":
            if matricula_original is None:
                sg.popup_error("Selecione um aluno na tabela antes de excluir.")
                continue
            resposta = sg.popup_yes_no(
                f"Confirma excluir o cadastro de matrícula {matricula_original}?"
            )
            if resposta == "Yes":
                try:
                    if excluir_aluno(matricula_original, BANCO):
                        sg.popup_ok("Aluno excluído.")
                    else:
                        sg.popup_error("O aluno selecionado não foi encontrado.")
                    limpar_formulario()
                    atualizar_tabela(valores.get("-BUSCA-", ""))
                except sqlite3.Error as erro:
                    sg.popup_error(f"Erro ao excluir cadastro:\n{erro}")

        elif evento in ("-BUSCAR-", "-TODOS-"):
            termo = "" if evento == "-TODOS-" else valores.get("-BUSCA-", "")
            janela["-BUSCA-"].update(termo)
            atualizar_tabela(termo)

        elif evento == "-LIMPAR-":
            limpar_formulario(limpar_busca=True)
            atualizar_tabela()

        elif evento == "-CSV-":
            destino = Path(__file__).resolve().with_name("alunos_exportados.csv")
            try:
                quantidade = exportar_csv(destino, BANCO)
                sg.popup_ok(
                    f"{quantidade} registro(s) exportado(s) para:\n{destino.name}"
                )
            except (OSError, sqlite3.Error) as erro:
                sg.popup_error(f"Não foi possível exportar o CSV:\n{erro}")

        elif evento == "-TABELA-":
            selecionadas = valores.get("-TABELA-", [])
            if selecionadas:
                indice = selecionadas[0]
                if 0 <= indice < len(alunos_visiveis):
                    aluno = alunos_visiveis[indice]
                    matricula_original = aluno["matricula"]
                    janela["-MATRICULA-"].update(aluno["matricula"])
                    janela["-NOME-"].update(aluno["nome"])
                    janela["-CURSO-"].update(aluno["curso"])
                    janela["-EMAIL-"].update(aluno["email"])
                    janela["-STATUS-"].update(
                        f"Selecionado: {aluno['nome']} "
                        f"(matrícula {aluno['matricula']}).",
                        text_color="#315b7d",
                    )

    janela.close()


if __name__ == "__main__":
    main()
