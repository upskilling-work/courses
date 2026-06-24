"""Interface de linha de comando — parsing e exibição."""

import sys
from datetime import date

from models import GerenciadorDeTarefas, Prioridade, Status

# ── Cores ANSI ─────────────────────────────────────────────────────────────
VERMELHO = "\033[91m"
VERDE = "\033[92m"
AMARELO = "\033[93m"
AZUL = "\033[94m"
CINZA = "\033[90m"
RESET = "\033[0m"
NEGRITO = "\033[1m"

CORES_PRIORIDADE = {
    "alta": VERMELHO,
    "media": AMARELO,
    "baixa": AZUL,
}


def _cor_tarefa(tarefa) -> str:
    if tarefa.status == Status.CONCLUIDA:
        return CINZA
    if tarefa.esta_atrasada():
        return VERMELHO
    return CORES_PRIORIDADE.get(tarefa.prioridade.value, RESET)


def _print_tarefa(tarefa) -> None:
    cor = _cor_tarefa(tarefa)
    atraso = f" {VERMELHO}[ATRASADA]{RESET}" if tarefa.esta_atrasada() else ""
    icone = "✓" if tarefa.status == Status.CONCLUIDA else "○"
    prioridade_fmt = f"[{tarefa.prioridade}]".upper().ljust(8)
    print(
        f"  {cor}{icone}{RESET} "
        f"#{tarefa.id:03d} "
        f"{cor}{prioridade_fmt}{RESET} "
        f"{tarefa.titulo:<40} "
        f"venc: {tarefa.vencimento}"
        f"{atraso}"
    )


def _erro(msg: str) -> None:
    print(f"{VERMELHO}Erro: {msg}{RESET}", file=sys.stderr)


def _sucesso(msg: str) -> None:
    print(f"{VERDE}✓ {msg}{RESET}")


def _parse_data(valor: str) -> date:
    try:
        return date.fromisoformat(valor)
    except ValueError:
        raise ValueError(f"Data inválida '{valor}'. Use o formato AAAA-MM-DD.")


def _parse_prioridade(valor: str) -> Prioridade:
    try:
        return Prioridade(valor.lower())
    except ValueError:
        raise ValueError(f"Prioridade inválida '{valor}'. Use: baixa, media ou alta.")


def _parse_status(valor: str) -> Status:
    try:
        return Status(valor.lower())
    except ValueError:
        raise ValueError(f"Status inválido '{valor}'. Use: pendente ou concluida.")


# ── Comandos ───────────────────────────────────────────────────────────────

def cmd_adicionar(args: list[str], gerenciador: GerenciadorDeTarefas) -> bool:
    """adicionar <titulo> --prioridade <p> --vencimento <AAAA-MM-DD>"""
    if not args:
        _erro("Informe o título da tarefa.\nUso: adicionar <titulo> --prioridade <p> --vencimento <data>")
        return False

    titulo = args[0]
    params = _parse_flags(args[1:])

    try:
        prioridade = _parse_prioridade(params.get("prioridade", "media"))
        vencimento = _parse_data(params.get("vencimento") or _solicitar("Data de vencimento (AAAA-MM-DD): "))
    except ValueError as e:
        _erro(str(e))
        return False

    tarefa = gerenciador.adicionar(titulo, prioridade, vencimento)
    _sucesso(f"Tarefa #{tarefa.id:03d} adicionada: '{tarefa.titulo}'")
    return True


def cmd_listar(args: list[str], gerenciador: GerenciadorDeTarefas) -> bool:
    """listar [--status <s>] [--prioridade <p>]"""
    params = _parse_flags(args)
    status = prioridade = None

    try:
        if "status" in params:
            status = _parse_status(params["status"])
        if "prioridade" in params:
            prioridade = _parse_prioridade(params["prioridade"])
    except ValueError as e:
        _erro(str(e))
        return False

    tarefas = gerenciador.listar(status=status, prioridade=prioridade)

    if not tarefas:
        print(f"{CINZA}Nenhuma tarefa encontrada.{RESET}")
        return True

    filtros = []
    if status:
        filtros.append(f"status={status}")
    if prioridade:
        filtros.append(f"prioridade={prioridade}")
    titulo_filtro = f" ({', '.join(filtros)})" if filtros else ""

    print(f"\n{NEGRITO}Tarefas{titulo_filtro} — {len(tarefas)} encontrada(s){RESET}")
    print("  " + "─" * 75)
    for tarefa in tarefas:
        _print_tarefa(tarefa)
    print("  " + "─" * 75)
    return True


def cmd_concluir(args: list[str], gerenciador: GerenciadorDeTarefas) -> bool:
    """concluir <id>"""
    if not args:
        _erro("Informe o ID da tarefa.\nUso: concluir <id>")
        return False
    try:
        id_ = int(args[0])
        tarefa = gerenciador.concluir(id_)
        _sucesso(f"Tarefa #{tarefa.id:03d} concluída: '{tarefa.titulo}'")
        return True
    except ValueError as e:
        _erro(str(e))
        return False


def cmd_remover(args: list[str], gerenciador: GerenciadorDeTarefas) -> bool:
    """remover <id>"""
    if not args:
        _erro("Informe o ID da tarefa.\nUso: remover <id>")
        return False
    try:
        id_ = int(args[0])
        tarefa = gerenciador.buscar_por_id(id_)
        confirmacao = input(f"Remover '{tarefa.titulo}'? (s/N): ").strip().lower()
        if confirmacao != "s":
            print("Operação cancelada.")
            return True
        gerenciador.remover(id_)
        _sucesso(f"Tarefa #{id_:03d} removida.")
        return True
    except ValueError as e:
        _erro(str(e))
        return False


def cmd_ajuda(_args: list[str], _gerenciador: GerenciadorDeTarefas) -> bool:
    print(f"""
{NEGRITO}Gerenciador de Tarefas — Comandos disponíveis:{RESET}

  {VERDE}adicionar{RESET} <titulo> [--prioridade baixa|media|alta] [--vencimento AAAA-MM-DD]
      Adiciona uma nova tarefa.

  {VERDE}listar{RESET} [--status pendente|concluida] [--prioridade baixa|media|alta]
      Lista tarefas com filtros opcionais.

  {VERDE}concluir{RESET} <id>
      Marca uma tarefa como concluída.

  {VERDE}remover{RESET} <id>
      Remove uma tarefa permanentemente.

  {VERDE}ajuda{RESET}
      Exibe esta mensagem.

{NEGRITO}Exemplos:{RESET}
  python main.py adicionar "Estudar Python" --prioridade alta --vencimento 2025-12-31
  python main.py listar --status pendente
  python main.py listar --prioridade alta
  python main.py concluir 1
  python main.py remover 2
""")
    return True


# ── Utilitários internos ───────────────────────────────────────────────────

def _parse_flags(args: list[str]) -> dict[str, str]:
    """Converte ['--chave', 'valor', ...] em {'chave': 'valor'}."""
    result: dict[str, str] = {}
    i = 0
    while i < len(args):
        if args[i].startswith("--") and i + 1 < len(args):
            result[args[i][2:]] = args[i + 1]
            i += 2
        else:
            i += 1
    return result


def _solicitar(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        sys.exit(0)


# ── Dispatcher ─────────────────────────────────────────────────────────────

COMANDOS = {
    "adicionar": cmd_adicionar,
    "listar": cmd_listar,
    "concluir": cmd_concluir,
    "remover": cmd_remover,
    "ajuda": cmd_ajuda,
}


def executar(argv: list[str], gerenciador: GerenciadorDeTarefas) -> bool:
    if not argv:
        cmd_ajuda([], gerenciador)
        return True

    comando = argv[0].lower()
    args_restantes = argv[1:]

    if comando not in COMANDOS:
        _erro(f"Comando desconhecido: '{comando}'. Execute 'ajuda' para ver os comandos.")
        return False

    return COMANDOS[comando](args_restantes, gerenciador)
