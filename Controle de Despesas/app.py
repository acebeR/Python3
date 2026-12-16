from flask import Flask, render_template
from CRUD.Cadastro.cadastro import cadastro_bp

app = Flask(__name__)

app.register_blueprint(cadastro_bp)

@app.route("/")
def inicio():

    receitas = 5000
    despesas = 1850
    saldo = receitas - despesas

    return render_template("index.html",
                           receitas=receitas,
                           despesas=despesas,
                           saldo=saldo)

if __name__ == "__main__":
    app.run(debug=True)