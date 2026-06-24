"""Modelos de dados da aplicação."""

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum


class Prioridade(str, Enum):
    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"

    def __str__(self) -> str:
        return self.value

    @classmethod
    def valores(cls) -> list[str]:
        return [p.value for p in cls]


class Status(str, Enum):
    PENDENTE = "pendente"
    CONCLUIDA = "concluida"

    def __str__(self) -> str:
        return self.value


@dataclass
class Tarefa:
    titulo: str
    prioridade: Prioridade
    vencimento: date
    id: int = 0
    status: Status = Status.PENDENTE
    criado_em: datetime = field(default_factory=datetime.now)

    # Ordem de exibição das prioridades para ordenação
    _ORDEM_PRIORIDADE: dict = field(
        default_factory=lambda: {"alta": 0, "media": 1, "baixa": 2},
        init=False,
        repr=False,
        compare=False,
    )

    def concluir(self) -> None:
        self.status = Status.CONCLUIDA

    def esta_atrasada(self) -> bool:
        return self.status == Status.PENDENTE and self.vencimento < date.today()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "titulo": self.titulo,
            "prioridade": self.prioridade.value,
            "vencimento": self.vencimento.isoformat(),
            "status": self.status.value,
            "criado_em": self.criado_em.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Tarefa":
        return cls(
            id=data["id"],
            titulo=data["titulo"],
            prioridade=Prioridade(data["prioridade"]),
            vencimento=date.fromisoformat(data["vencimento"]),
            status=Status(data["status"]),
            criado_em=datetime.fromisoformat(data["criado_em"]),
        )

    def __str__(self) -> str:
        icone_status = "✓" if self.status == Status.CONCLUIDA else "○"
        icone_prioridade = {"alta": "!!!", "media": "!! ", "baixa": "!  "}[self.prioridade.value]
        atraso = " [ATRASADA]" if self.esta_atrasada() else ""
        return (
            f"[{icone_status}] #{self.id:03d} {icone_prioridade} "
            f"{self.titulo:<40} venc: {self.vencimento}{atraso}"
        )


class GerenciadorDeTarefas:
    def __init__(self, tarefas: list[Tarefa] | None = None) -> None:
        self._tarefas: list[Tarefa] = tarefas or []

    # ── Propriedades ───────────────────────────────────────────────────────

    @property
    def tarefas(self) -> list[Tarefa]:
        return self._tarefas

    def _proximo_id(self) -> int:
        ids = [t.id for t in self._tarefas]
        return max(ids, default=0) + 1

    # ── CRUD ───────────────────────────────────────────────────────────────

    def adicionar(self, titulo: str, prioridade: Prioridade, vencimento: date) -> Tarefa:
        tarefa = Tarefa(
            titulo=titulo,
            prioridade=prioridade,
            vencimento=vencimento,
            id=self._proximo_id(),
        )
        self._tarefas.append(tarefa)
        return tarefa

    def buscar_por_id(self, id_: int) -> Tarefa:
        resultado = [t for t in self._tarefas if t.id == id_]
        if not resultado:
            raise ValueError(f"Tarefa #{id_:03d} não encontrada.")
        return resultado[0]

    def concluir(self, id_: int) -> Tarefa:
        tarefa = self.buscar_por_id(id_)
        if tarefa.status == Status.CONCLUIDA:
            raise ValueError(f"Tarefa #{id_:03d} já está concluída.")
        tarefa.concluir()
        return tarefa

    def remover(self, id_: int) -> Tarefa:
        tarefa = self.buscar_por_id(id_)
        self._tarefas = [t for t in self._tarefas if t.id != id_]
        return tarefa

    def listar(
        self,
        status: Status | None = None,
        prioridade: Prioridade | None = None,
    ) -> list[Tarefa]:
        ordem = {"alta": 0, "media": 1, "baixa": 2}
        resultado = [
            t for t in self._tarefas
            if (status is None or t.status == status)
            and (prioridade is None or t.prioridade == prioridade)
        ]
        return sorted(resultado, key=lambda t: (ordem[t.prioridade.value], t.vencimento))
