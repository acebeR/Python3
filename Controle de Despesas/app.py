
from flask import Flask, render_template

# Criando nossa aplicação
app = Flask(__name__)

# Rota principal do site
@app.route("/")
def inicio():
    return render_template("index.html")


# Inicializando o servidor
if __name__ == "__main__":
    app.run(debug=True)
