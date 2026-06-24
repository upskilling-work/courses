"""Persistência dos dados em JSON."""

import json
from pathlib import Path

from models import GerenciadorDeTarefas, Tarefa

ARQUIVO_PADRAO = Path(__file__).parent / "tarefas.json"


def carregar(caminho: Path = ARQUIVO_PADRAO) -> GerenciadorDeTarefas:
    """Carrega tarefas do arquivo JSON. Retorna gerenciador vazio se o arquivo não existir."""
    try:
        with caminho.open(encoding="utf-8") as f:
            dados = json.load(f)
        tarefas = [Tarefa.from_dict(d) for d in dados]
        return GerenciadorDeTarefas(tarefas)
    except FileNotFoundError:
        return GerenciadorDeTarefas()
    except (json.JSONDecodeError, KeyError, ValueError) as e:
        raise RuntimeError(f"Erro ao ler '{caminho}': {e}") from e


def salvar(gerenciador: GerenciadorDeTarefas, caminho: Path = ARQUIVO_PADRAO) -> None:
    """Salva todas as tarefas no arquivo JSON."""
    try:
        with caminho.open("w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in gerenciador.tarefas], f, ensure_ascii=False, indent=2)
    except OSError as e:
        raise RuntimeError(f"Erro ao salvar '{caminho}': {e}") from e
