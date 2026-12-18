from uuid import uuid4

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

URL_APLICACAO = "http://127.0.0.1:5000/"

# O identificador evita confundir a nova despesa com uma já cadastrada.
nome_despesa = f"Despesa teste {uuid4().hex[:6]}"
valor_despesa = "100.00"
pessoas_envolvidas = ["Leandro", "Debora"]
pagador = "Leandro"

navegador = webdriver.Chrome()

try:
    navegador.get(URL_APLICACAO)
    espera = WebDriverWait(navegador, 10)

    # Abre o formulário de cadastro.
    botao_nova_despesa = espera.until(
        EC.element_to_be_clickable((By.ID, "botaoaAdicionarDespesa"))
    )
    botao_nova_despesa.click()

    # Aguarda a linha do formulário ficar visível.
    linha_cadastro = espera.until(
        EC.visibility_of_element_located((By.ID, "linha-cadastro"))
    )

    # Preenche o nome e o valor.
    campo_nome = linha_cadastro.find_element(By.NAME, "nome")
    campo_nome.send_keys(nome_despesa)

    campo_valor = linha_cadastro.find_element(By.NAME, "valor")
    campo_valor.send_keys(valor_despesa)

    # Seleciona as pessoas envolvidas.
    select_pessoas = Select(
        linha_cadastro.find_element(By.NAME, "pessoa_ids")
    )
    for pessoa in pessoas_envolvidas:
        select_pessoas.select_by_visible_text(pessoa)

    # Seleciona quem pagou.
    select_pagador = Select(
        linha_cadastro.find_element(By.NAME, "pagador_id")
    )
    select_pagador.select_by_visible_text(pagador)

    # Salva a despesa.
    linha_cadastro.find_element(By.CLASS_NAME, "btn-salvar").click()

    # Verifica se a despesa aparece na tabela.
    espera.until(
        lambda driver: any(
            elemento.text.strip() == nome_despesa
            for elemento in driver.find_elements(
                By.CSS_SELECTOR, ".tabela-despesas .nome-despesa"
            )
        )
    )

    print(f"Despesa cadastrada e exibida na tabela: {nome_despesa}")

finally:
    navegador.quit()
