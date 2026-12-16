from flask import Blueprint, render_template, request, redirect, url_for

cadastro_bp = Blueprint(
    "cadastro",
    __name__,
    template_folder=".",
    static_folder=".",
    static_url_path="/cadastro/static"
)

@cadastro_bp.route("/cadastrar", methods=["POST"])
def cadastrar():
    descricao = request.form.get("descricao")
    tipo = request.form.get("tipo")
    valor = request.form.get("valor")

    print(descricao, tipo, valor)

    return redirect(url_for("inicio"))