from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

URL_APLICACAO = "http://127.0.0.1:5000/"

nomes_pessoas = ["Leandro", "Sara", "Debora"]

navegador = webdriver.Chrome()

try:
    navegador.get(URL_APLICACAO)
    espera = WebDriverWait(navegador, 10)

    for nome in nomes_pessoas:
        campo_nome = espera.until(
            EC.visibility_of_element_located((By.ID, "textoPessoa"))
        )
        campo_nome.clear()
        campo_nome.send_keys(nome)

        botao_adicionar = espera.until(
            EC.element_to_be_clickable((By.ID, "botaoPessoa"))
        )
        botao_adicionar.click()

        espera.until(
            EC.text_to_be_present_in_element((By.TAG_NAME, "body"), nome)
        )

        print(f"Nome encontrado na página: {nome}")

    input("Pressione Enter para fechar o navegador...")

finally:
    navegador.quit()
