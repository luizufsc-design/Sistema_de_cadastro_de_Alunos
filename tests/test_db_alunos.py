import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from db_alunos import (  # noqa: E402
    atualizar_aluno,
    buscar_aluno,
    buscar_alunos,
    criar_tabela,
    excluir_aluno,
    exportar_csv,
    inserir_aluno,
    validar_dados,
)


class TesteCadastroAlunos(unittest.TestCase):
    def setUp(self):
        self.pasta_temporaria = tempfile.TemporaryDirectory()
        self.banco = Path(self.pasta_temporaria.name) / "teste.sqlite3"
        criar_tabela(self.banco)

    def tearDown(self):
        self.pasta_temporaria.cleanup()

    def aluno(self, matricula="2026001", nome="Ana Silva"):
        return {
            "matricula": matricula,
            "nome": nome,
            "curso": "Computação",
            "email": "ana@example.com",
        }

    def test_cadastra_e_busca_aluno(self):
        inserir_aluno(self.aluno(), self.banco)
        encontrado = buscar_aluno("2026001", self.banco)
        self.assertEqual(encontrado["nome"], "Ana Silva")
        self.assertEqual(len(buscar_alunos(caminho=self.banco)), 1)

    def test_matricula_duplicada_e_rejeitada(self):
        inserir_aluno(self.aluno(), self.banco)
        with self.assertRaises(sqlite3.IntegrityError):
            inserir_aluno(self.aluno(nome="Outra Pessoa"), self.banco)

    def test_atualiza_dados_e_matricula(self):
        inserir_aluno(self.aluno(), self.banco)
        novo = self.aluno("2026002", "Ana Souza")
        self.assertTrue(atualizar_aluno("2026001", novo, self.banco))
        self.assertIsNone(buscar_aluno("2026001", self.banco))
        self.assertEqual(buscar_aluno("2026002", self.banco)["nome"], "Ana Souza")

    def test_busca_por_trecho_de_nome_ou_matricula(self):
        inserir_aluno(self.aluno(), self.banco)
        inserir_aluno(self.aluno("2026002", "Bruno Lima"), self.banco)
        self.assertEqual(len(buscar_alunos("ana", self.banco)), 1)
        self.assertEqual(len(buscar_alunos("2026002", self.banco)), 1)

    def test_exclui_aluno(self):
        inserir_aluno(self.aluno(), self.banco)
        self.assertTrue(excluir_aluno("2026001", self.banco))
        self.assertFalse(excluir_aluno("2026001", self.banco))

    def test_validacoes_de_campos_e_email(self):
        with self.assertRaises(ValueError):
            validar_dados(self.aluno(matricula=""))
        with self.assertRaises(ValueError):
            validar_dados({**self.aluno(), "email": "email-invalido"})

    def test_exporta_csv(self):
        inserir_aluno(self.aluno(), self.banco)
        arquivo = Path(self.pasta_temporaria.name) / "alunos.csv"
        self.assertEqual(exportar_csv(arquivo, self.banco), 1)
        self.assertIn("Ana Silva", arquivo.read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
