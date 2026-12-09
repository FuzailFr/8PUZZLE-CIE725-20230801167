from __future__ import annotations

from nicegui import ui

from solver import (
    GOAL_STATE,
    SolveResult,
    generate_solvable_state,
    is_solvable,
    solve_astar,
    solve_bfs,
)

DIFFICULTY_STEPS = {
    "Easy": 15,
    "Medium": 30,
    "Hard": 50,
}

ALGORITHMS = {
    "astar_manhattan": "A* (Manhattan Distance)",
    "astar_misplaced": "A* (Misplaced Tiles)",
    "bfs": "BFS (Breadth-First Search)",
}


class PuzzleApp:
    def __init__(self) -> None:
        self.state: tuple[int, ...] = generate_solvable_state(
            DIFFICULTY_STEPS["Medium"]
        )
        self.moves: int = 0
        self.puzzles_solved: int = 0
        self.already_counted_win: bool = False
        self.difficulty: str = "Medium"
        self.algorithm: str = "astar_manhattan"

        self.solution_path: list[tuple[int, ...]] = []
        self.solution_index: int = 0
        self.is_animating: bool = False
        self.last_result: SolveResult | None = None

        self.tile_buttons: list[ui.button] = []
        self.status_badge: ui.label | None = None
        self.moves_value: ui.label | None = None
        self.solved_value: ui.label | None = None
        self.ai_stats_label: ui.label | None = None
        self.timer: ui.timer | None = None

    def _can_move(self, index: int) -> bool:
        zero_idx = self.state.index(0)
        r1, c1 = index // 3, index % 3
        r2, c2 = zero_idx // 3, zero_idx % 3
        return abs(r1 - r2) + abs(c1 - c2) == 1

    def on_tile_click(self, index: int) -> None:
        if self.is_animating or not self._can_move(index):
            return
        zero_idx = self.state.index(0)
        new_state = list(self.state)
        new_state[zero_idx], new_state[index] = new_state[index], new_state[zero_idx]
        self.state = tuple(new_state)
        self.moves += 1
        self.solution_path = []
        self.solution_index = 0
        self._check_win()
        self.refresh_ui()

    def _check_win(self) -> None:
        if self.state == GOAL_STATE and not self.already_counted_win:
            self.puzzles_solved += 1
            self.already_counted_win = True
            ui.notify("Puzzle selesai! 🎉", type="positive")

    def shuffle(self) -> None:
        self.stop_animation()
        steps = DIFFICULTY_STEPS.get(self.difficulty, 30)
        self.state = generate_solvable_state(steps)
        self.moves = 0
        self.already_counted_win = False
        self.solution_path = []
        self.solution_index = 0
        self.last_result = None
        self.refresh_ui()

    def reset_goal(self) -> None:
        self.stop_animation()
        self.state = GOAL_STATE
        self.moves = 0
        self.already_counted_win = True
        self.solution_path = []
        self.solution_index = 0
        self.refresh_ui()

    def _compute_solution(self) -> SolveResult:
        if self.algorithm == "astar_manhattan":
            return solve_astar(self.state, "manhattan")
        if self.algorithm == "astar_misplaced":
            return solve_astar(self.state, "misplaced")
        return solve_bfs(self.state)

    def solve_with_ai(self) -> None:
        if self.is_animating:
            return
        if self.state == GOAL_STATE:
            ui.notify("Puzzle sudah dalam kondisi selesai!", type="info")
            return

        result = self._compute_solution()
        self.last_result = result
        if not result.solved:
            ui.notify("State tidak dapat diselesaikan!", type="negative")
            self.refresh_ui()
            return

        self.solution_path = result.path
        self.solution_index = 0
        self.is_animating = True
        self.refresh_ui()

        if self.timer is not None:
            self.timer.active = True

    def step_ai(self) -> None:
        if self.is_animating:
            return
        if self.state == GOAL_STATE:
            ui.notify("Puzzle sudah selesai!", type="info")
            return

        if not self.solution_path or self.solution_path[self.solution_index] != self.state:
            result = self._compute_solution()
            self.last_result = result
            if not result.solved:
                ui.notify("State tidak dapat diselesaikan!", type="negative")
                return
            self.solution_path = result.path
            self.solution_index = 0

        if self.solution_index + 1 < len(self.solution_path):
            self.solution_index += 1
            self.state = self.solution_path[self.solution_index]
            self.moves += 1
            self._check_win()
            self.refresh_ui()

    def stop_animation(self) -> None:
        self.is_animating = False
        if self.timer is not None:
            self.timer.active = False
        self.refresh_ui()

    def _tick_animation(self) -> None:
        if not self.is_animating:
            return
        if self.solution_index + 1 < len(self.solution_path):
            self.solution_index += 1
            self.state = self.solution_path[self.solution_index]
            self.moves += 1
            self._check_win()
            self.refresh_ui()
        else:
            self.stop_animation()

    def refresh_ui(self) -> None:
        for idx, btn in enumerate(self.tile_buttons):
            val = self.state[idx]
            if val == 0:
                btn.text = ""
                btn.props("color=grey-10 unelevated")
                btn.classes(
                    replace="w-24 h-24 text-2xl font-bold rounded-xl bg-slate-900/70 border border-slate-800 cursor-default"
                )
            else:
                btn.text = str(val)
                is_correct = val == GOAL_STATE[idx]
                movable = self._can_move(idx) and not self.is_animating
                color = "teal-7" if is_correct else "indigo-6"
                btn.props(f"color={color} unelevated")
                hover = (
                    "cursor-pointer hover:scale-[1.03] hover:brightness-110 ring-1 ring-white/20"
                    if movable
                    else "cursor-default opacity-95"
                )
                btn.classes(
                    replace=f"w-24 h-24 text-3xl font-bold rounded-xl shadow-md transition-all duration-150 {hover}"
                )

        if self.moves_value is not None:
            self.moves_value.text = str(self.moves)

        if self.solved_value is not None:
            self.solved_value.text = str(self.puzzles_solved)

        if self.status_badge is not None:
            if self.state == GOAL_STATE:
                self.status_badge.text = "Selesai"
                self.status_badge.classes(
                    replace="text-xs font-semibold px-2.5 py-1 rounded-full bg-emerald-500/20 text-emerald-300"
                )
            elif is_solvable(self.state):
                self.status_badge.text = "Solvable"
                self.status_badge.classes(
                    replace="text-xs font-semibold px-2.5 py-1 rounded-full bg-sky-500/20 text-sky-300"
                )
            else:
                self.status_badge.text = "Unsolvable"
                self.status_badge.classes(
                    replace="text-xs font-semibold px-2.5 py-1 rounded-full bg-rose-500/20 text-rose-300"
                )

        if self.ai_stats_label is not None:
            if self.last_result is None:
                self.ai_stats_label.text = "Tekan Solve (AI) untuk melihat analisis pencarian."
            elif self.last_result.solved:
                optimal_steps = max(0, len(self.last_result.path) - 1)
                self.ai_stats_label.text = (
                    f"{self.last_result.algorithm}  •  "
                    f"Optimal: {optimal_steps} langkah  •  "
                    f"Node: {self.last_result.nodes_explored}  •  "
                    f"{self.last_result.elapsed_ms:.2f} ms"
                )
            else:
                self.ai_stats_label.text = "Tidak ditemukan solusi."

    def build(self) -> None:
        ui.dark_mode().enable()
        ui.query("body").classes("bg-slate-950 text-slate-100")
        self.timer = ui.timer(0.25, self._tick_animation, active=False)

        with ui.column().classes("w-full min-h-screen items-center justify-center p-6 gap-6"):
            # Header
            with ui.column().classes("items-center gap-1 text-center"):
                with ui.row().classes("items-center gap-2"):
                    ui.icon("extension", size="md").classes("text-indigo-400")
                    ui.label("8-Puzzle AI Solver").classes(
                        "text-3xl font-bold tracking-tight text-white"
                    )
                ui.label(
                    "Permainan 8-Puzzle dengan Algoritma A* & BFS"
                ).classes("text-sm text-slate-400")

            # Main Content
            with ui.row().classes("gap-6 items-start flex-wrap justify-center"):
                # Left: Puzzle Board
                with ui.card().classes(
                    "p-5 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-2xl gap-3 items-center"
                ):
                    with ui.row().classes("w-full items-center justify-between px-1"):
                        ui.label("Papan 3×3").classes("text-sm font-semibold text-slate-300")
                        self.status_badge = ui.label("Solvable")

                    with ui.grid(columns=3).classes(
                        "gap-2.5 p-3 bg-slate-950/60 rounded-xl border border-slate-800/80"
                    ):
                        for idx in range(9):
                            btn = ui.button(
                                "",
                                on_click=lambda _, i=idx: self.on_tile_click(i),
                            )
                            self.tile_buttons.append(btn)

                    ui.label("Klik ubin di sebelah ruang kosong untuk menggeser").classes(
                        "text-xs text-slate-500"
                    )

                # Right: Menu & Statistics
                with ui.card().classes(
                    "p-5 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-2xl w-96 gap-4"
                ):
                    ui.label("Pengaturan").classes("text-sm font-semibold text-slate-300 uppercase tracking-wider")

                    with ui.column().classes("w-full gap-3"):
                        ui.select(
                            options=list(DIFFICULTY_STEPS.keys()),
                            value=self.difficulty,
                            label="Tingkat Kesulitan",
                            on_change=lambda e: setattr(self, "difficulty", e.value),
                        ).props("outlined dense").classes("w-full")

                        ui.select(
                            options=ALGORITHMS,
                            value=self.algorithm,
                            label="Algoritma Pencarian",
                            on_change=lambda e: setattr(self, "algorithm", e.value),
                        ).props("outlined dense").classes("w-full")

                    ui.separator().classes("bg-slate-800")

                    ui.label("Menu Aksi").classes("text-sm font-semibold text-slate-300 uppercase tracking-wider")

                    ui.button(
                        "Solve dengan AI",
                        on_click=self.solve_with_ai,
                        icon="smart_toy",
                    ).props("color=teal-6 unelevated").classes("w-full font-semibold rounded-xl")

                    with ui.grid(columns=2).classes("w-full gap-2"):
                        ui.button(
                            "Shuffle", on_click=self.shuffle, icon="shuffle"
                        ).props("color=indigo-6 unelevated").classes("rounded-xl")
                        ui.button(
                            "Step", on_click=self.step_ai, icon="skip_next"
                        ).props("color=slate-7 unelevated").classes("rounded-xl")
                        ui.button(
                            "Stop", on_click=self.stop_animation, icon="stop"
                        ).props("color=rose-7 outline").classes("rounded-xl")
                        ui.button(
                            "Reset", on_click=self.reset_goal, icon="restart_alt"
                        ).props("color=slate-5 outline").classes("rounded-xl")

                    ui.separator().classes("bg-slate-800")

                    ui.label("Statistik Problem Solving").classes(
                        "text-sm font-semibold text-slate-300 uppercase tracking-wider"
                    )

                    with ui.grid(columns=2).classes("w-full gap-2"):
                        with ui.column().classes(
                            "p-3 bg-slate-950/70 border border-slate-800 rounded-xl gap-0"
                        ):
                            ui.label("Problem Solved").classes("text-xs text-slate-400")
                            self.solved_value = ui.label("0").classes(
                                "text-xl font-bold text-emerald-400"
                            )
                        with ui.column().classes(
                            "p-3 bg-slate-950/70 border border-slate-800 rounded-xl gap-0"
                        ):
                            ui.label("Langkah").classes("text-xs text-slate-400")
                            self.moves_value = ui.label("0").classes(
                                "text-xl font-bold text-indigo-400"
                            )

                    self.ai_stats_label = ui.label().classes(
                        "text-xs text-sky-300 bg-slate-950/70 border border-slate-800 p-3 rounded-xl w-full leading-relaxed"
                    )

                    ui.label("Total state solvable: 181.440 kombinasi (9! / 2)").classes(
                        "text-[11px] text-slate-500 text-center w-full"
                    )

        self.refresh_ui()


@ui.page("/")
def index() -> None:
    app = PuzzleApp()
    app.build()


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(title="8-Puzzle AI Solver (NiceGUI)", port=8080, reload=False)
