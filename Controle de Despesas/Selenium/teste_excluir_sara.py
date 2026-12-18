from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

URL_APLICACAO = "http://127.0.0.1:5000/"

# Localiza o cartão cujo nome é exatamente Sara.
XPATH_SARA = (
    "//div[contains(concat(' ', normalize-space(@class), ' '), ' pessoa-item ')]"
    "[.//span[contains(concat(' ', normalize-space(@class), ' '), "
    "' pessoa-nome ') and normalize-space(.)='Sara']]"
)

navegador = webdriver.Chrome()

try:
    navegador.get(URL_APLICACAO)
    espera = WebDriverWait(navegador, 10)

    # Aguarda a lista de pessoas carregar.
    espera.until(
        EC.presence_of_element_located((By.CLASS_NAME, "pessoas-lista"))
    )

    pessoas_encontradas = navegador.find_elements(By.XPATH, XPATH_SARA)

    if not pessoas_encontradas:
        raise Exception("Não foi encontrada uma pessoa com o nome Sara.")

    if len(pessoas_encontradas) > 1:
        raise Exception(
            "Existe mais de uma pessoa chamada Sara. "
            "O teste não pode identificar qual delas excluir."
        )

    # Clica no botão Excluir apenas do cartão da Sara.
    cartao_sara = pessoas_encontradas[0]
    botao_excluir = cartao_sara.find_element(By.CLASS_NAME, "btn-excluir")
    botao_excluir.click()

    # Confirma a exclusão na janela do navegador.
    confirmacao = espera.until(EC.alert_is_present())
    confirmacao.accept()

    # Aguarda até que o cartão da Sara desapareça da lista.
    espera.until(
        lambda driver: len(driver.find_elements(By.XPATH, XPATH_SARA)) == 0
    )

    print("Teste concluído: Sara não aparece mais na lista.")

    input("Pressione Enter para fechar o navegador...")

finally:
    navegador.quit()
