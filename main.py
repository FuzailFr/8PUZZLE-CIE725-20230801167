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

DIFFICULTIES = {"Easy": 15, "Medium": 30, "Hard": 50}
ALGORITHMS = {
    "astar_manhattan": "A* (Manhattan Distance)",
    "astar_misplaced": "A* (Misplaced Tiles)",
    "bfs": "BFS (Breadth-First Search)",
}


class PuzzleApp:
    def __init__(self) -> None:
        self.state = generate_solvable_state(DIFFICULTIES["Medium"])
        self.moves = 0
        self.solved_count = 0
        self.won = False
        self.difficulty = "Medium"
        self.algorithm = "astar_manhattan"
        self.path: list[tuple[int, ...]] = []
        self.step_idx = 0
        self.animating = False
        self.last_result: SolveResult | None = None

        self.tiles: list[ui.button] = []
        self.status_lbl: ui.label | None = None
        self.moves_lbl: ui.label | None = None
        self.solved_lbl: ui.label | None = None
        self.ai_lbl: ui.label | None = None
        self.timer: ui.timer | None = None

    def _movable(self, idx: int) -> bool:
        z = self.state.index(0)
        return abs(idx // 3 - z // 3) + abs(idx % 3 - z % 3) == 1

    def click_tile(self, idx: int) -> None:
        if self.animating or not self._movable(idx):
            return
        z = self.state.index(0)
        nxt = list(self.state)
        nxt[z], nxt[idx] = nxt[idx], nxt[z]
        self.state = tuple(nxt)
        self.moves += 1
        self.path, self.step_idx = [], 0
        self._check_win()
        self.refresh()

    def _check_win(self) -> None:
        if self.state == GOAL_STATE and not self.won:
            self.solved_count += 1
            self.won = True
            ui.notify("Puzzle selesai!", type="positive")

    def shuffle(self) -> None:
        self.stop()
        self.state = generate_solvable_state(DIFFICULTIES[self.difficulty])
        self.moves = 0
        self.won = False
        self.path, self.step_idx, self.last_result = [], 0, None
        self.refresh()

    def reset(self) -> None:
        self.stop()
        self.state = GOAL_STATE
        self.moves = 0
        self.won = True
        self.path, self.step_idx = [], 0
        self.refresh()

    def _solve(self) -> SolveResult:
        if self.algorithm == "astar_manhattan":
            return solve_astar(self.state, "manhattan")
        if self.algorithm == "astar_misplaced":
            return solve_astar(self.state, "misplaced")
        return solve_bfs(self.state)

    def solve_ai(self) -> None:
        if self.animating or self.state == GOAL_STATE:
            return
        res = self._solve()
        self.last_result = res
        if not res.solved:
            ui.notify("State tidak dapat diselesaikan.", type="negative")
            return self.refresh()
        self.path, self.step_idx, self.animating = res.path, 0, True
        self.refresh()
        if self.timer:
            self.timer.active = True

    def step_ai(self) -> None:
        if self.animating or self.state == GOAL_STATE:
            return
        if not self.path or self.path[self.step_idx] != self.state:
            res = self._solve()
            self.last_result = res
            if not res.solved:
                return ui.notify("State tidak dapat diselesaikan.", type="negative")
            self.path, self.step_idx = res.path, 0
        if self.step_idx + 1 < len(self.path):
            self.step_idx += 1
            self.state = self.path[self.step_idx]
            self.moves += 1
            self._check_win()
            self.refresh()

    def stop(self) -> None:
        self.animating = False
        if self.timer:
            self.timer.active = False
        self.refresh()

    def _tick(self) -> None:
        if self.animating and self.step_idx + 1 < len(self.path):
            self.step_idx += 1
            self.state = self.path[self.step_idx]
            self.moves += 1
            self._check_win()
            self.refresh()
        else:
            self.stop()

    def refresh(self) -> None:
        for i, btn in enumerate(self.tiles):
            val = self.state[i]
            if val == 0:
                btn.text = ""
                btn.props("unelevated")
                btn.style("background-color: #020617 !important; color: transparent !important;")
                btn.classes(
                    replace="w-28 h-28 rounded-xl border-2 border-dashed border-slate-700 cursor-default"
                )
                continue

            btn.text = str(val)
            correct = val == GOAL_STATE[i]
            movable = self._movable(i) and not self.animating
            bg = "#0f766e" if correct else ("#2563eb" if movable else "#334155")
            btn.props("unelevated")
            btn.style(f"background-color: {bg} !important; color: #ffffff !important;")
            state_cls = (
                "cursor-pointer hover:brightness-110 ring-2 ring-white/40"
                if movable
                else "cursor-default border border-white/10"
            )
            btn.classes(
                replace=f"w-28 h-28 text-4xl font-extrabold rounded-xl shadow-lg transition-all duration-150 {state_cls}"
            )

        if self.moves_lbl:
            self.moves_lbl.text = str(self.moves)
        if self.solved_lbl:
            self.solved_lbl.text = str(self.solved_count)
        if self.status_lbl:
            if self.state == GOAL_STATE:
                self.status_lbl.text = "Selesai"
                self.status_lbl.classes(
                    replace="text-xs font-semibold px-3 py-1 rounded-full bg-teal-600/25 text-teal-300 border border-teal-500/40"
                )
            elif is_solvable(self.state):
                self.status_lbl.text = "Solvable"
                self.status_lbl.classes(
                    replace="text-xs font-semibold px-3 py-1 rounded-full bg-blue-600/25 text-blue-300 border border-blue-500/40"
                )
            else:
                self.status_lbl.text = "Unsolvable"
                self.status_lbl.classes(
                    replace="text-xs font-semibold px-3 py-1 rounded-full bg-red-600/25 text-red-300 border border-red-500/40"
                )
        if self.ai_lbl:
            if not self.last_result:
                self.ai_lbl.text = "Tekan Solve (AI) untuk melihat jalur optimal & jumlah node."
            elif self.last_result.solved:
                opt = max(0, len(self.last_result.path) - 1)
                self.ai_lbl.text = (
                    f"{self.last_result.algorithm}  |  "
                    f"Optimal: {opt} langkah  |  "
                    f"Node: {self.last_result.nodes_explored}  |  "
                    f"{self.last_result.elapsed_ms:.2f} ms"
                )
            else:
                self.ai_lbl.text = "Solusi tidak ditemukan."

    def build(self) -> None:
        ui.dark_mode().enable()
        ui.query("body").classes("bg-slate-950 text-slate-100")
        self.timer = ui.timer(0.25, self._tick, active=False)

        with ui.column().classes("w-full min-h-screen items-center justify-center p-8 gap-8"):
            with ui.column().classes("items-center gap-1"):
                ui.label("8-Puzzle AI Solver").classes("text-3xl font-bold tracking-tight text-white")
                ui.label("CIE725 Game Development — A* Search & Breadth-First Search").classes(
                    "text-sm text-slate-400"
                )

            with ui.row().classes("w-full max-w-4xl gap-8 items-stretch justify-center flex-wrap"):
                # Left: Puzzle Board
                with ui.card().classes(
                    "p-6 bg-slate-900 border border-slate-800 rounded-2xl gap-4 items-center justify-between shadow-2xl"
                ):
                    with ui.row().classes("w-full items-center justify-between"):
                        ui.label("Papan 3×3").classes("text-sm font-semibold text-slate-300")
                        self.status_lbl = ui.label("Solvable")

                    with ui.grid(columns=3).classes("gap-3 p-4 bg-slate-950 rounded-2xl border border-slate-800"):
                        for i in range(9):
                            self.tiles.append(
                                ui.button("", on_click=lambda _, idx=i: self.click_tile(idx))
                            )

                    ui.label("Hijau: posisi benar  •  Biru: bisa digeser").classes(
                        "text-xs text-slate-400"
                    )

                # Right: Controls & Stats
                with ui.card().classes(
                    "p-6 bg-slate-900 border border-slate-800 rounded-2xl w-96 gap-4 justify-between shadow-2xl"
                ):
                    with ui.column().classes("w-full gap-3"):
                        ui.select(
                            options=list(DIFFICULTIES.keys()),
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

                        ui.button("Solve dengan AI", on_click=self.solve_ai, icon="smart_toy").props(
                            "color=positive unelevated no-caps"
                        ).classes("w-full h-11 font-semibold rounded-xl text-base")

                        with ui.grid(columns=2).classes("w-full gap-2.5"):
                            ui.button("Shuffle", on_click=self.shuffle, icon="shuffle").props(
                                "color=primary unelevated no-caps"
                            ).classes("rounded-xl h-10")
                            ui.button("Step", on_click=self.step_ai, icon="skip_next").props(
                                "color=blue-grey-8 unelevated no-caps"
                            ).classes("rounded-xl h-10")
                            ui.button("Stop", on_click=self.stop, icon="stop").props(
                                "color=negative outline no-caps"
                            ).classes("rounded-xl h-10")
                            ui.button("Reset", on_click=self.reset, icon="restart_alt").props(
                                "color=grey-5 outline no-caps"
                            ).classes("rounded-xl h-10")

                    ui.separator().classes("bg-slate-800")

                    with ui.column().classes("w-full gap-3"):
                        with ui.grid(columns=2).classes("w-full gap-3"):
                            with ui.column().classes("p-3.5 bg-slate-950 border border-slate-800 rounded-xl gap-0.5"):
                                ui.label("Problem Solved").classes("text-xs text-slate-400")
                                self.solved_lbl = ui.label("0").classes("text-2xl font-bold text-teal-400")
                            with ui.column().classes("p-3.5 bg-slate-950 border border-slate-800 rounded-xl gap-0.5"):
                                ui.label("Langkah").classes("text-xs text-slate-400")
                                self.moves_lbl = ui.label("0").classes("text-2xl font-bold text-blue-400")

                        self.ai_lbl = ui.label().classes(
                            "text-xs text-slate-300 bg-slate-950 border border-slate-800 p-3 rounded-xl w-full leading-relaxed"
                        )
                        ui.label("Ruang state solvable: 181.440 kombinasi (9! / 2)").classes(
                            "text-xs text-slate-500 text-center w-full"
                        )

        self.refresh()


@ui.page("/")
def index() -> None:
    PuzzleApp().build()


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(title="8-Puzzle AI Solver", port=8080, reload=False)
