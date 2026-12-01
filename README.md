# Sistema_de_Controle_de_Estoque 
# Sistema de Cadastro de Alunos

Trabalho prático desenvolvido para a disciplina de Introdução à Ciência da Computação (INE5201) da Universidade Federal de Santa Catarina (UFSC). O projeto consiste na implementação de uma aplicação de gerenciamento acadêmico em Python, integrando persistência de dados em banco relacional SQLite, operações completas de CRUD (cadastro, consulta, edição e exclusão), exportação em CSV e uma interface gráfica interativa.

## Tecnologias Utilizadas

* **Python 3.10+** (linguagem de programação)
* **PySimpleGUI / FreeSimpleGUI** (Biblioteca para construção da interface gráfica do usuário)
* **SQLite** (Sistema de gerenciamento de banco de dados relacional embutido)
* **Git & GitHub** (Controle de versão e versionamento em blocos sequenciais)

## Como Executar

1. Certifique-se de possuir o Python 3.10 ou superior instalado em seu ambiente.
2. Instale a dependência gráfica necessária executando o gerenciador de pacotes através do arquivo `requirements.txt` (ou via **Tools → Manage packages** no Thonny):

```bash
python -m pip install -r requirements.txt
```

3. Mantenha os arquivos `cadastro_alunos.py`, `db_alunos.py` e `banco.sql` no mesmo diretório e execute o script principal através do terminal (ou pressione **F5** no Thonny):

```bash
python cadastro_alunos.py
```

## Funcionalidades e Estrutura

* **Gerenciamento de Registros:** Cadastro, listagem em tabela, busca por trecho de nome ou matrícula, edição e exclusão com confirmação.
* **Persistência e Validação:** Criação automática do banco `alunos.sqlite3` a partir do script `banco.sql` (com `matricula` como chave primária única), validação de campos obrigatórios e formato de e-mail, além de exportação opcional para `alunos_exportados.csv`.
* **Testes Automatizados:** Suíte de verificação das operações de banco de dados via `python -m unittest discover -s tests -v`.

---

**Relato de uso do GitHub Copilot:**

O GitHub Copilot foi utilizado como assistente de inteligência artificial durante o desenvolvimento da Tarefa 04 (Sistema de Cadastro de Alunos) para auxiliar nas seguintes etapas:

1. Sugestão e estruturação inicial do esquema relacional (`banco.sql`) e do módulo de acesso a dados (`db_alunos.py`) utilizando consultas parametrizadas em SQLite.
2. Apoio na implementação das regras de validação de campos obrigatórios, unicidade de matrícula, formatação de e-mail e exportação de dados para CSV.
3. Auxílio na criação dos testes unitários automatizados (`tests`) para validar as operações de inserção, busca, atualização e remoção no banco.
4. Suporte na montagem do layout interativo e no tratamento de eventos da tabela e do formulário utilizando PySimpleGUI/FreeSimpleGUI (`cadastro_alunos.py`).
