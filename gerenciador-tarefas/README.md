# Gerenciador de Tarefas (CLI)

> Exercício de certificação — Python Fundamentos

Aplicação de linha de comando em **Python puro** (sem frameworks) para gerenciar tarefas com persistência em JSON.

## Estrutura do projeto

```
gerenciador-tarefas/
├── main.py       # Ponto de entrada
├── models.py     # Classes Tarefa, GerenciadorDeTarefas, enums Prioridade e Status
├── storage.py    # Persistência JSON (carregar / salvar)
├── cli.py        # Parsing de argumentos, comandos e exibição colorida
├── tarefas.json  # Criado automaticamente na primeira execução
└── README.md
```

## Como executar

Requer **Python 3.10+** (sem dependências externas).

```bash
python main.py <comando> [argumentos]
```

## Comandos

| Comando | Descrição |
|---------|-----------|
| `adicionar <titulo> [--prioridade p] [--vencimento data]` | Adiciona nova tarefa |
| `listar [--status s] [--prioridade p]` | Lista tarefas com filtros opcionais |
| `concluir <id>` | Marca tarefa como concluída |
| `remover <id>` | Remove tarefa (pede confirmação) |
| `ajuda` | Exibe todos os comandos |

**Prioridades:** `baixa` · `media` · `alta`  
**Status:** `pendente` · `concluida`  
**Formato de data:** `AAAA-MM-DD`

## Exemplos

```bash
# Adicionar tarefas
python main.py adicionar "Estudar Python" --prioridade alta --vencimento 2025-12-31
python main.py adicionar "Ler livro" --prioridade baixa --vencimento 2025-06-30

# Listar todas
python main.py listar

# Filtrar por status e prioridade
python main.py listar --status pendente
python main.py listar --prioridade alta

# Concluir e remover
python main.py concluir 1
python main.py remover 2
```

## Conceitos aplicados

- **Classes e encapsulamento:** `Tarefa`, `GerenciadorDeTarefas`, `Prioridade` (Enum), `Status` (Enum)
- **Dataclasses:** `@dataclass` com `field(default_factory=...)`
- **Compreensões de lista:** filtros em `listar()` e `remover()`
- **Tratamento de erros:** `try/except` em I/O, parsing de datas, IDs inválidos
- **Módulos separados:** `models`, `storage`, `cli`, `main`
- **Persistência:** JSON com `json.load` / `json.dump`
- **Type hints:** em todas as funções e métodos
