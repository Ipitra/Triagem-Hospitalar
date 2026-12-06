"""Sistema de Triagem Hospitalar - interface CustomTkinter."""

import customtkinter as ctk

from triage_system import PRIORITY_LEVELS, Patient, TriageSystem

DEFAULT_PRIORITY = "Rotina"

PRIORITY_COLORS = {
    "Emergência": "#D32F2F",
    "Urgente": "#F57C00",
    "Rotina": "#2E7D32",
}
COLOR_OK = "#2E7D32"
COLOR_WARN = "#E65100"
COLOR_ERROR = "#C62828"
COLOR_MUTED = "gray45"

HISTORY_PLACEHOLDER = "Nenhum paciente chamado ainda."


class TriageApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Sistema de Triagem Hospitalar")
        self.geometry("940x640")
        self.minsize(820, 560)

        self.triage = TriageSystem()
        self.current: Patient | None = None  # paciente em "Atendendo Agora"
        self.history: list[Patient] = []  # pacientes já atendidos (mais antigo primeiro)

        self._build_layout()
        self._render_now_serving()
        self._render_history()
        self._render_waiting()

    # ------------------------------------------------------------------
    # Construção da interface
    # ------------------------------------------------------------------
    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_now_serving()
        self._build_control_panel()
        self._build_history()

    def _build_now_serving(self) -> None:
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=16, pady=(16, 8))

        ctk.CTkLabel(
            frame, text="ATENDENDO AGORA",
            font=ctk.CTkFont(size=14, weight="bold"), text_color=COLOR_MUTED,
        ).pack(pady=(14, 0))
        self.ticket_label = ctk.CTkLabel(frame, text="---", font=ctk.CTkFont(size=56, weight="bold"))
        self.ticket_label.pack()
        self.name_label = ctk.CTkLabel(frame, text="Nenhum paciente em atendimento",
                                       font=ctk.CTkFont(size=22))
        self.name_label.pack()
        self.priority_label = ctk.CTkLabel(frame, text="", font=ctk.CTkFont(size=16, weight="bold"))
        self.priority_label.pack()
        self.message_label = ctk.CTkLabel(frame, text="", font=ctk.CTkFont(size=14))
        self.message_label.pack(pady=(4, 14))

    def _build_control_panel(self) -> None:
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.grid(row=1, column=0, sticky="nsew", padx=(16, 8), pady=(8, 16))
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(frame, text="Painel de Controle",
                     font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=16, pady=(14, 8))

        ctk.CTkLabel(frame, text="Nome do paciente").grid(row=1, column=0, sticky="w", padx=16)
        self.name_entry = ctk.CTkEntry(frame, placeholder_text="Ex.: Maria Silva")
        self.name_entry.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 8))
        self.name_entry.bind("<Return>", lambda _event: self.on_add_patient())

        ctk.CTkLabel(frame, text="Prioridade").grid(row=3, column=0, sticky="w", padx=16)
        self.priority_menu = ctk.CTkOptionMenu(frame, values=list(PRIORITY_LEVELS))
        self.priority_menu.set(DEFAULT_PRIORITY)
        self.priority_menu.grid(row=4, column=0, sticky="ew", padx=16, pady=(0, 12))

        self.add_button = ctk.CTkButton(
            frame, text="Adicionar Novo Paciente", height=38, command=self.on_add_patient)
        self.add_button.grid(row=5, column=0, sticky="ew", padx=16, pady=4)

        self.call_button = ctk.CTkButton(
            frame, text="Chamar Próximo Paciente", height=38,
            fg_color="#2E7D32", hover_color="#1B5E20", command=self.on_call_next)
        self.call_button.grid(row=6, column=0, sticky="ew", padx=16, pady=4)

        self.reset_button = ctk.CTkButton(
            frame, text="Reset", height=38,
            fg_color="#C62828", hover_color="#8E0000", command=self.on_reset)
        self.reset_button.grid(row=7, column=0, sticky="ew", padx=16, pady=4)

        self.feedback_label = ctk.CTkLabel(frame, text="", wraplength=300, justify="left", anchor="w")
        self.feedback_label.grid(row=8, column=0, sticky="ew", padx=16, pady=(10, 0))

        self.waiting_label = ctk.CTkLabel(frame, text="", font=ctk.CTkFont(weight="bold"),
                                          text_color=COLOR_MUTED)
        self.waiting_label.grid(row=9, column=0, sticky="w", padx=16, pady=(6, 14))

    def _build_history(self) -> None:
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.grid(row=1, column=1, sticky="nsew", padx=(8, 16), pady=(8, 16))
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(frame, text="Histórico de Chamadas",
                     font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=16, pady=(14, 8))
        self.history_box = ctk.CTkTextbox(frame, font=ctk.CTkFont(size=14), wrap="word",
                                          state="disabled")
        self.history_box.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))

    # ------------------------------------------------------------------
    # Atualização da interface
    # ------------------------------------------------------------------
    def _render_now_serving(self, message: str = "", message_color: str = COLOR_WARN) -> None:
        patient = self.current
        if patient is None:
            self.ticket_label.configure(text="---", text_color=COLOR_MUTED)
            self.name_label.configure(text="Nenhum paciente em atendimento")
            self.priority_label.configure(text="")
        else:
            color = PRIORITY_COLORS[patient.priority]
            self.ticket_label.configure(text=f"Senha {patient.ticket}", text_color=color)
            self.name_label.configure(text=patient.name)
            self.priority_label.configure(text=patient.priority, text_color=color)
        self.message_label.configure(text=message, text_color=message_color)

    def _render_history(self) -> None:
        self.history_box.configure(state="normal")
        self.history_box.delete("1.0", "end")
        if not self.history:
            self.history_box.insert("end", HISTORY_PLACEHOLDER)
        else:
            lines = [
                f"Senha {p.ticket}  •  {p.name}  ({p.priority})"
                for p in reversed(self.history)  # mais recente primeiro
            ]
            self.history_box.insert("end", "\n".join(lines))
        self.history_box.configure(state="disabled")

    def _render_waiting(self) -> None:
        self.waiting_label.configure(text=f"Pacientes aguardando: {len(self.triage)}")

    def _feedback(self, text: str, color: str = COLOR_OK) -> None:
        self.feedback_label.configure(text=text, text_color=color)

    # ------------------------------------------------------------------
    # Eventos dos botões
    # ------------------------------------------------------------------
    def on_add_patient(self) -> None:
        name = self.name_entry.get().strip()
        if not name:
            self._feedback("Informe o nome do paciente.", COLOR_ERROR)
            self.name_entry.focus()
            return

        patient = self.triage.add_patient(name, self.priority_menu.get())

        # limpa os campos para a próxima inserção
        self.name_entry.delete(0, "end")
        self.priority_menu.set(DEFAULT_PRIORITY)
        self.name_entry.focus()

        self._feedback(f"Paciente adicionado: {patient.name} ({patient.priority}), "
                       f"senha {patient.ticket}.")
        self._render_now_serving_message("")
        self._render_waiting()

    def on_call_next(self) -> None:
        patient = self.triage.call_next_patient()

        if patient is None:
            # fila vazia: mantém o paciente atual (se houver) e avisa
            if self.current is None:
                self.name_label.configure(text="Nenhum paciente aguardando")
            self._render_now_serving_message("Não há pacientes aguardando.", COLOR_WARN)
            self._render_waiting()
            return

        if self.current is not None:
            self.history.append(self.current)  # o atendido anteriormente vai ao histórico
        self.current = patient

        self._render_now_serving()
        self._render_history()
        self._render_waiting()
        self._feedback(f"Chamando: {patient.name} (senha {patient.ticket}).")

    def on_reset(self) -> None:
        self.triage.reset_system()
        self.current = None
        self.history.clear()
        self.name_entry.delete(0, "end")
        self.priority_menu.set(DEFAULT_PRIORITY)

        self._render_now_serving()
        self._render_history()
        self._render_waiting()
        self._feedback("Sistema reiniciado. Todos os pacientes foram removidos.")

    def _render_now_serving_message(self, text: str, color: str = COLOR_WARN) -> None:
        self.message_label.configure(text=text, text_color=color)


def main() -> None:
    app = TriageApp()
    app.mainloop()


if __name__ == "__main__":
    main()
