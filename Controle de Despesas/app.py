
from flask import Flask, render_template
from pathlib import Path
from jinja2 import ChoiceLoader, FileSystemLoader

from CRUD.Cadastro import (
    cadastro_bp,
    criar_tabela,
    listar_despesas,
    listar_pessoas,
)

from CRUD.Relatorio.relatorio import relatorio_bp


# Criar aplicação Flask
app = Flask(__name__)


# Localizar os templates
app.jinja_loader = ChoiceLoader([
    app.jinja_loader,
    FileSystemLoader(
        str(Path(__file__).parent / "CRUD" / "Cadastro")
    ),
    FileSystemLoader(
        str(Path(__file__).parent / "CRUD" / "Relatorio")
    )
])


# Registrar módulos
app.register_blueprint(cadastro_bp)
app.register_blueprint(relatorio_bp)


# Inicializar banco de dados
criar_tabela()


@app.route("/")
def inicio():

    lista_despesas = listar_despesas()

    pessoas = listar_pessoas()

    total_despesas = sum(
        despesa["valor"] for despesa in lista_despesas
    )

    receitas = 5000.00
    saldo = receitas - total_despesas

    return render_template(
        "index.html",
        receitas=receitas,
        despesas=lista_despesas,
        pessoas=pessoas,
        total_despesas=total_despesas,
        saldo=saldo
    )


if __name__ == "__main__":
    app.run(debug=True)
