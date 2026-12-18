import subprocess
import sys
from pathlib import Path


def main():
    pasta_atual = Path(__file__).resolve().parent

    testes = [
        "teste_adicionar_pessoa.py",
        "teste_excluir_sara.py",
        "teste_adicionar_despesa.py"
    ]

    for nome_teste in testes:
        arquivo_teste = pasta_atual / nome_teste

        if not arquivo_teste.is_file():
            print(f"Arquivo não encontrado: {arquivo_teste}", flush=True)
            return 1

        print(f"\n--- Executando: {nome_teste} ---", flush=True)

        try:
            subprocess.run(
                [sys.executable, str(arquivo_teste)],
                check=True,
            )
        except subprocess.CalledProcessError:
            print(f"\nO teste {nome_teste} falhou. Execução interrompida.")
            return 1

        print(f"--- Finalizado: {nome_teste} ---", flush=True)

    print("\nTodos os testes foram executados com sucesso.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
