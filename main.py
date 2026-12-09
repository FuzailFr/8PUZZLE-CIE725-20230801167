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
            ui.notify("Puzzle selesai.", type="positive")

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
                btn.props("color=grey-10 unelevated")
                btn.classes(
                    replace="w-24 h-24 rounded-xl bg-slate-950 border border-slate-800 cursor-default"
                )
                continue

            btn.text = str(val)
            correct = val == GOAL_STATE[i]
            movable = self._movable(i) and not self.animating
            color = "emerald-7" if correct else ("blue-7" if movable else "blue-grey-8")
            btn.props(f"color={color} unelevated")
            state_cls = (
                "cursor-pointer hover:brightness-110 ring-1 ring-white/25"
                if movable
                else "cursor-default"
            )
            btn.classes(
                replace=f"w-24 h-24 text-2xl font-bold rounded-xl transition-all duration-150 {state_cls}"
            )

        if self.moves_lbl:
            self.moves_lbl.text = str(self.moves)
        if self.solved_lbl:
            self.solved_lbl.text = str(self.solved_count)
        if self.status_lbl:
            if self.state == GOAL_STATE:
                self.status_lbl.text = "Selesai"
                self.status_lbl.classes(
                    replace="text-xs font-medium px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300"
                )
            elif is_solvable(self.state):
                self.status_lbl.text = "Solvable"
                self.status_lbl.classes(
                    replace="text-xs font-medium px-2.5 py-0.5 rounded-full bg-sky-500/15 text-sky-300"
                )
            else:
                self.status_lbl.text = "Unsolvable"
                self.status_lbl.classes(
                    replace="text-xs font-medium px-2.5 py-0.5 rounded-full bg-rose-500/15 text-rose-300"
                )
        if self.ai_lbl:
            if not self.last_result:
                self.ai_lbl.text = "Belum ada eksekusi AI."
            elif self.last_result.solved:
                opt = max(0, len(self.last_result.path) - 1)
                self.ai_lbl.text = (
                    f"{self.last_result.algorithm} | {opt} langkah | "
                    f"{self.last_result.nodes_explored} node | {self.last_result.elapsed_ms:.2f} ms"
                )
            else:
                self.ai_lbl.text = "Solusi tidak ditemukan."

    def build(self) -> None:
        ui.dark_mode().enable()
        ui.query("body").classes("bg-slate-950 text-slate-100")
        self.timer = ui.timer(0.25, self._tick, active=False)

        with ui.column().classes("w-full min-h-screen items-center justify-center p-6 gap-6"):
            with ui.column().classes("items-center gap-1"):
                ui.label("8-Puzzle AI Solver").classes("text-2xl font-bold tracking-tight text-white")
                ui.label("A* Search & Breadth-First Search").classes("text-xs text-slate-400")

            with ui.row().classes("gap-6 items-start flex-wrap justify-center"):
                with ui.card().classes("p-5 bg-slate-900 border border-slate-800 rounded-2xl gap-3 items-center"):
                    with ui.row().classes("w-full items-center justify-between"):
                        ui.label("Papan 3×3").classes("text-xs font-semibold uppercase tracking-wider text-slate-400")
                        self.status_lbl = ui.label("Solvable")

                    with ui.grid(columns=3).classes("gap-2 p-2.5 bg-slate-950 rounded-xl border border-slate-800"):
                        for i in range(9):
                            self.tiles.append(
                                ui.button("", on_click=lambda _, idx=i: self.click_tile(idx))
                            )

                with ui.card().classes("p-5 bg-slate-900 border border-slate-800 rounded-2xl w-80 gap-4"):
                    ui.select(
                        options=list(DIFFICULTIES.keys()),
                        value=self.difficulty,
                        label="Kesulitan",
                        on_change=lambda e: setattr(self, "difficulty", e.value),
                    ).props("outlined dense").classes("w-full")

                    ui.select(
                        options=ALGORITHMS,
                        value=self.algorithm,
                        label="Algoritma",
                        on_change=lambda e: setattr(self, "algorithm", e.value),
                    ).props("outlined dense").classes("w-full")

                    ui.button("Solve (AI)", on_click=self.solve_ai, icon="smart_toy").props(
                        "color=emerald-7 unelevated"
                    ).classes("w-full font-semibold rounded-xl")

                    with ui.grid(columns=2).classes("w-full gap-2"):
                        ui.button("Shuffle", on_click=self.shuffle, icon="shuffle").props(
                            "color=blue-7 unelevated"
                        ).classes("rounded-xl")
                        ui.button("Step", on_click=self.step_ai, icon="skip_next").props(
                            "color=blue-grey-8 unelevated"
                        ).classes("rounded-xl")
                        ui.button("Stop", on_click=self.stop, icon="stop").props(
                            "color=rose-7 outline"
                        ).classes("rounded-xl")
                        ui.button("Reset", on_click=self.reset, icon="restart_alt").props(
                            "color=grey-5 outline"
                        ).classes("rounded-xl")

                    with ui.grid(columns=2).classes("w-full gap-2"):
                        with ui.column().classes("p-3 bg-slate-950 border border-slate-800 rounded-xl gap-0"):
                            ui.label("Solved").classes("text-xs text-slate-400")
                            self.solved_lbl = ui.label("0").classes("text-lg font-bold text-emerald-400")
                        with ui.column().classes("p-3 bg-slate-950 border border-slate-800 rounded-xl gap-0"):
                            ui.label("Langkah").classes("text-xs text-slate-400")
                            self.moves_lbl = ui.label("0").classes("text-lg font-bold text-blue-400")

                    self.ai_lbl = ui.label().classes(
                        "text-xs text-slate-300 bg-slate-950 border border-slate-800 p-2.5 rounded-xl w-full"
                    )
                    ui.label("Ruang state solvable: 181.440 (9! / 2)").classes(
                        "text-[11px] text-slate-500 text-center w-full"
                    )

        self.refresh()


@ui.page("/")
def index() -> None:
    PuzzleApp().build()


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(title="8-Puzzle AI Solver", port=8080, reload=False)
