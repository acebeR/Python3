
from flask import Blueprint, render_template
from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parents[2]
BANCO = BASE_DIR / "financeiro.db"

relatorio_bp = Blueprint(
    "relatorio",
    __name__,
    template_folder="."
)


def conectar():
    conexao = sqlite3.connect(BANCO)
    conexao.row_factory = sqlite3.Row
    return conexao


def gerar_relatorio():
    with conectar() as conexao:

        despesas = conexao.execute("""
            SELECT
                d.id,
                d.nome,
                d.valor,
                d.pagador_id,
                p.nome AS pagador
            FROM despesas d
            LEFT JOIN pessoas p ON p.id = d.pagador_id
        """).fetchall()

        relatorio = {}

        for despesa in despesas:

            # Despesas sem pagador não entram no acerto
            if despesa["pagador_id"] is None:
                continue

            pessoas = conexao.execute("""
                SELECT pe.id, pe.nome
                FROM despesas_pessoas dp
                JOIN pessoas pe ON pe.id = dp.pessoa_id
                WHERE dp.despesa_id = ?
            """, (despesa["id"],)).fetchall()

            # Evita divisão por zero
            if not pessoas:
                continue

            valor_por_pessoa = despesa["valor"] / len(pessoas)

            pagador_id = despesa["pagador_id"]

            for pessoa in pessoas:

                pessoa_id = pessoa["id"]

                # Quem pagou não deve a si mesmo
                if pessoa_id == pagador_id:
                    continue

                chave = (pessoa_id, pagador_id)

                if chave not in relatorio:
                    relatorio[chave] = {
                        "quem_deve": pessoa["nome"],
                        "quem_recebe": despesa["pagador"],
                        "valor": 0
                    }

                relatorio[chave]["valor"] += valor_por_pessoa

        return list(relatorio.values())


@relatorio_bp.route("/relatorio")
def relatorio():
    dados = gerar_relatorio()

    total = sum(item["valor"] for item in dados)

    return render_template(
        "relatorio.html",
        relatorio=dados,
        total=total
    )
