"""Ponto de entrada da aplicação."""

import sys

import cli
import storage


def main() -> int:
    try:
        gerenciador = storage.carregar()
    except RuntimeError as e:
        print(f"Erro ao carregar dados: {e}", file=sys.stderr)
        return 1

    sucesso = cli.executar(sys.argv[1:], gerenciador)

    try:
        storage.salvar(gerenciador)
    except RuntimeError as e:
        print(f"Erro ao salvar dados: {e}", file=sys.stderr)
        return 1

    return 0 if sucesso else 1


if __name__ == "__main__":
    sys.exit(main())
