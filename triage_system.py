"""Lógica do Sistema de Triagem Hospitalar.

A fila de prioridade é um heap binário (`heapq`). Cada entrada é a tupla
(valor_da_prioridade, número_de_chegada, paciente):

  * valor_da_prioridade: menor número = mais urgente (Emergência = 1);
  * número_de_chegada: contador crescente, usado como desempate para que,
    dentro do mesmo nível, o paciente que chegou primeiro seja chamado primeiro.

O número de chegada é único, então o paciente nunca é comparado diretamente.
"""

import heapq
import itertools
from dataclasses import dataclass

# Mapeamento das prioridades (texto -> número). Menor número = maior urgência.
PRIORITY_LEVELS = {
    "Emergência": 1,
    "Urgente": 2,
    "Rotina": 3,
}


@dataclass(frozen=True)
class Patient:
    name: str
    priority: str
    arrival: int  # número de chegada (1, 2, 3, ...)

    @property
    def ticket(self) -> str:
        """Senha exibida ao usuário, derivada do número de chegada (ex.: '003')."""
        return f"{self.arrival:03d}"


class TriageSystem:
    """Gerencia a fila de pacientes em espera e o contador de chegada."""

    def __init__(self) -> None:
        self._heap: list[tuple[int, int, Patient]] = []
        self._arrivals = itertools.count(1)

    def add_patient(self, name: str, priority: str) -> Patient:
        """Coloca um paciente na fila e o devolve (já com o número de chegada).

        Levanta ValueError se o nome estiver vazio ou a prioridade for desconhecida.
        """
        name = name.strip()
        if not name:
            raise ValueError("O nome do paciente não pode ser vazio.")
        if priority not in PRIORITY_LEVELS:
            raise ValueError(
                f"Prioridade inválida: {priority!r}. Use: {', '.join(PRIORITY_LEVELS)}."
            )
        patient = Patient(name, priority, next(self._arrivals))
        heapq.heappush(self._heap, (PRIORITY_LEVELS[priority], patient.arrival, patient))
        return patient

    def call_next_patient(self) -> Patient | None:
        """Remove e devolve o paciente de maior prioridade; None se a fila está vazia."""
        if not self._heap:
            return None
        return heapq.heappop(self._heap)[2]

    def reset_system(self) -> None:
        """Esvazia a fila e reinicia a numeração para uma nova simulação."""
        self._heap.clear()
        self._arrivals = itertools.count(1)

    def __len__(self) -> int:
        """Quantidade de pacientes aguardando."""
        return len(self._heap)
