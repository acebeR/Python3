
import sqlite3
from pathlib import Path

from flask import Blueprint, request, redirect, url_for

from flask import Blueprint, request, redirect, url_for, send_file
from io import BytesIO
from openpyxl import Workbook, load_workbook
# ==========================================
# CONFIGURAÇÕES
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]
BANCO = BASE_DIR / "financeiro.db"

cadastro_bp = Blueprint(
    "cadastro",
    __name__,
    template_folder=".",
    static_folder="static"
)


# ==========================================
# CONEXÃO COM BANCO DE DADOS
# ==========================================

def conectar():
    conexao = sqlite3.connect(BANCO)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao

@cadastro_bp.route("/excluir-pessoa/<int:id>", methods=["POST"])
def excluir_pessoa(id):
    with conectar() as conexao:
        # Remove a pessoa como responsável por alguma despesa
        conexao.execute("""
            UPDATE despesas
            SET pagador_id = NULL
            WHERE pagador_id = ?
        """, (id,))

        # Exclui a pessoa
        # Os vínculos com despesas serão removidos automaticamente
        conexao.execute("""
            DELETE FROM pessoas
            WHERE id = ?
        """, (id,))

    return redirect(url_for("inicio"))
# ==========================================
# CRIAÇÃO DAS TABELAS
# ==========================================

def criar_tabela():

    with conectar() as conexao:

        # Tabela de despesas
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS despesas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                valor REAL NOT NULL
            )
        """)

        # Tabela de pessoas
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS pessoas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE COLLATE NOCASE
            )
        """)

        # Verifica se a coluna pagador_id existe
        colunas = conexao.execute(
            "PRAGMA table_info(despesas)"
        ).fetchall()

        nomes_colunas = [
            coluna["name"] for coluna in colunas
        ]

        # Adiciona a coluna sem apagar despesas antigas
        if "pagador_id" not in nomes_colunas:
            conexao.execute("""
                ALTER TABLE despesas
                ADD COLUMN pagador_id INTEGER
            """)

        # Tabela de relacionamento entre despesas e pessoas
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS despesas_pessoas (
                despesa_id INTEGER NOT NULL,
                pessoa_id INTEGER NOT NULL,

                PRIMARY KEY (despesa_id, pessoa_id),

                FOREIGN KEY (despesa_id)
                    REFERENCES despesas(id) ON DELETE CASCADE,

                FOREIGN KEY (pessoa_id)
                    REFERENCES pessoas(id) ON DELETE CASCADE
            )
        """)



# ==========================================
# CADASTRAR PESSOA
# ==========================================

@cadastro_bp.route("/cadastrar-pessoa", methods=["POST"])
def cadastrar_pessoa():

    nome = request.form.get("nome_pessoa", "").strip()

    if nome:

        try:
            with conectar() as conexao:

                conexao.execute("""
                    INSERT INTO pessoas (nome)
                    VALUES (?)
                """, (nome,))

        except sqlite3.IntegrityError:
            pass

    return redirect(url_for("inicio"))


# ==========================================
# LISTAR PESSOAS
# ==========================================

def listar_pessoas():

    with conectar() as conexao:

        return conexao.execute("""
            SELECT *
            FROM pessoas
            ORDER BY nome
        """).fetchall()


# ==========================================
# LISTAR DESPESAS
# ==========================================

def listar_despesas():

    with conectar() as conexao:

        return conexao.execute("""
            SELECT
                d.*,

                p.nome AS pagador,

                (
                    SELECT GROUP_CONCAT(pe.nome, ', ')
                    FROM despesas_pessoas dp
                    JOIN pessoas pe
                        ON pe.id = dp.pessoa_id
                    WHERE dp.despesa_id = d.id
                ) AS pessoas_envolvidas,

                (
                    SELECT GROUP_CONCAT(dp.pessoa_id, ',')
                    FROM despesas_pessoas dp
                    WHERE dp.despesa_id = d.id
                ) AS pessoas_ids

            FROM despesas d

            LEFT JOIN pessoas p
                ON p.id = d.pagador_id

            ORDER BY d.id DESC

        """).fetchall()


# ==========================================
# CADASTRAR DESPESA
# ==========================================

@cadastro_bp.route("/cadastrar", methods=["POST"])
def cadastrar():

    nome = request.form.get("nome", "").strip()
    valor = request.form.get("valor", "").strip()

    pessoa_ids = request.form.getlist("pessoa_ids")
    pagador_id = request.form.get("pagador_id")

    try:

        valor = float(valor.replace(",", "."))

        if not nome or valor <= 0:
            return redirect(url_for("inicio"))

        with conectar() as conexao:

            # Insere a despesa
            cursor = conexao.execute("""
                INSERT INTO despesas
                    (nome, valor, pagador_id)
                VALUES (?, ?, ?)
            """, (
                nome,
                valor,
                pagador_id or None
            ))

            despesa_id = cursor.lastrowid

            # Insere as pessoas envolvidas
            for pessoa_id in pessoa_ids:

                conexao.execute("""
                    INSERT OR IGNORE INTO despesas_pessoas
                        (despesa_id, pessoa_id)
                    VALUES (?, ?)
                """, (
                    despesa_id,
                    pessoa_id
                ))

    except ValueError:
        pass

    return redirect(url_for("inicio"))


# ==========================================
# EDITAR DESPESA
# ==========================================

@cadastro_bp.route("/editar/<int:id>", methods=["POST"])
def editar(id):

    nome = request.form.get("nome", "").strip()
    valor = request.form.get("valor", "").strip()

    pessoa_ids = request.form.getlist("pessoa_ids")
    pagador_id = request.form.get("pagador_id")

    try:

        valor = float(valor.replace(",", "."))

        if not nome or valor <= 0:
            return redirect(url_for("inicio"))

        with conectar() as conexao:

            # Atualiza os dados da despesa
            conexao.execute("""
                UPDATE despesas

                SET
                    nome = ?,
                    valor = ?,
                    pagador_id = ?

                WHERE id = ?

            """, (
                nome,
                valor,
                pagador_id or None,
                id
            ))

            # Remove os relacionamentos antigos
            conexao.execute("""
                DELETE FROM despesas_pessoas
                WHERE despesa_id = ?
            """, (id,))

            # Salva os novos relacionamentos
            for pessoa_id in pessoa_ids:

                conexao.execute("""
                    INSERT OR IGNORE INTO despesas_pessoas
                        (despesa_id, pessoa_id)
                    VALUES (?, ?)
                """, (
                    id,
                    pessoa_id
                ))

    except ValueError:
        pass

    return redirect(url_for("inicio"))


# ==========================================
# EXCLUIR DESPESA
# ==========================================

@cadastro_bp.route("/excluir/<int:id>", methods=["POST"])
def excluir(id):

    with conectar() as conexao:

        conexao.execute("""
            DELETE FROM despesas_pessoas
            WHERE despesa_id = ?
        """, (id,))

        conexao.execute("""
            DELETE FROM despesas
            WHERE id = ?
        """, (id,))

    return redirect(url_for("inicio"))


# ==========================================
# EXPORTAR DESPESAS PARA EXCEL
# ==========================================

@cadastro_bp.route("/baixar-excel")
def baixar_excel():

    workbook = Workbook()
    planilha = workbook.active
    planilha.title = "Despesas"

    # Cabeçalhos
    planilha.append([
        "Despesa",
        "Valor",
        "Pessoas envolvidas",
        "Quem pagou"
    ])

    despesas = listar_despesas()

    for despesa in despesas:
        planilha.append([
            despesa["nome"],
            despesa["valor"],
            despesa["pessoas_envolvidas"] or "",
            despesa["pagador"] or ""
        ])

    # Ajustar largura das colunas
    planilha.column_dimensions["A"].width = 30
    planilha.column_dimensions["B"].width = 15
    planilha.column_dimensions["C"].width = 40
    planilha.column_dimensions["D"].width = 25

    arquivo = BytesIO()
    workbook.save(arquivo)
    arquivo.seek(0)

    return send_file(
        arquivo,
        as_attachment=True,
        download_name="minhas_despesas.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


# ==========================================
# IMPORTAR DESPESAS DO EXCEL
# ==========================================

@cadastro_bp.route("/carregar-excel", methods=["POST"])
def carregar_excel():

    arquivo = request.files.get("arquivo")

    if not arquivo or not arquivo.filename.endswith(".xlsx"):
        return "Selecione um arquivo Excel válido (.xlsx).", 400

    try:
        workbook = load_workbook(arquivo, data_only=True)
        planilha = workbook["Despesas"]

        # Verificar cabeçalhos
        cabecalhos = [
            str(c.value).strip() if c.value is not None else ""
            for c in planilha[1]
        ]

        obrigatorios = [
            "Despesa",
            "Valor",
            "Pessoas envolvidas",
            "Quem pagou"
        ]

        if not all(campo in cabecalhos for campo in obrigatorios):
            return "A planilha não possui os cabeçalhos esperados.", 400

        colunas = {
            nome: cabecalhos.index(nome)
            for nome in obrigatorios
        }

        with conectar() as conexao:

            for linha in planilha.iter_rows(min_row=2, values_only=True):

                nome_despesa = linha[colunas["Despesa"]]
                valor = linha[colunas["Valor"]]
                envolvidos = linha[colunas["Pessoas envolvidas"]]
                pagador = linha[colunas["Quem pagou"]]

                if not nome_despesa or valor is None or not pagador:
                    continue

                valor = float(valor)

                if valor <= 0:
                    continue

                # Criar ou localizar uma pessoa
                def obter_pessoa(nome):
                    nome = str(nome).strip()

                    conexao.execute("""
                        INSERT OR IGNORE INTO pessoas (nome)
                        VALUES (?)
                    """, (nome,))

                    pessoa = conexao.execute("""
                        SELECT id
                        FROM pessoas
                        WHERE nome = ? COLLATE NOCASE
                    """, (nome,)).fetchone()

                    return pessoa["id"]

                pagador_id = obter_pessoa(pagador)

                # Cadastrar a despesa
                cursor = conexao.execute("""
                    INSERT INTO despesas (nome, valor, pagador_id)
                    VALUES (?, ?, ?)
                """, (str(nome_despesa).strip(), valor, pagador_id))

                despesa_id = cursor.lastrowid

                # Cadastrar as pessoas envolvidas
                if envolvidos:
                    nomes = str(envolvidos).split(";")

                    for nome in nomes:
                        if nome.strip():
                            pessoa_id = obter_pessoa(nome)

                            conexao.execute("""
                                INSERT OR IGNORE INTO despesas_pessoas
                                (despesa_id, pessoa_id)
                                VALUES (?, ?)
                            """, (despesa_id, pessoa_id))

        return redirect(url_for("inicio"))

    except Exception as erro:
        return f"Erro ao importar a planilha: {erro}", 400
