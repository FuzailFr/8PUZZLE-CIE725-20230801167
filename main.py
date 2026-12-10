from __future__ import annotations

from nicegui import events, ui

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

SKY_CSS = """
<style>
  body {
    margin: 0;
    min-height: 100vh;
    background: linear-gradient(180deg, #38bdf8 0%, #7dd3fc 42%, #e0f2fe 100%);
    overflow-x: hidden;
  }
  .sky-scene {
    position: fixed;
    inset: 0;
    pointer-events: none;
    overflow: hidden;
    z-index: 0;
  }
  .sun {
    position: absolute;
    top: 36px;
    right: 64px;
    width: 88px;
    height: 88px;
    border-radius: 9999px;
    background: radial-gradient(circle, #fef08a 25%, #facc15 70%, #f59e0b 100%);
    box-shadow: 0 0 48px 14px rgba(250, 204, 21, 0.55);
    animation: sunPulse 5s ease-in-out infinite;
  }
  .cloud {
    position: absolute;
    background: rgba(255, 255, 255, 0.88);
    border-radius: 9999px;
    filter: drop-shadow(0 8px 16px rgba(14, 116, 144, 0.10));
  }
  .cloud::before, .cloud::after {
    content: "";
    position: absolute;
    background: inherit;
    border-radius: 9999px;
  }
  .cloud-1 {
    top: 58px; left: 6%; width: 150px; height: 46px;
    animation: drift 32s linear infinite;
  }
  .cloud-1::before { width: 68px; height: 68px; top: -32px; left: 24px; }
  .cloud-1::after { width: 50px; height: 50px; top: -20px; right: 24px; }

  .cloud-2 {
    top: 145px; left: 55%; width: 185px; height: 52px;
    opacity: 0.78;
    animation: drift 44s linear infinite reverse;
  }
  .cloud-2::before { width: 80px; height: 80px; top: -36px; left: 32px; }
  .cloud-2::after { width: 58px; height: 58px; top: -24px; right: 28px; }

  .cloud-3 {
    bottom: 64px; left: 18%; width: 130px; height: 40px;
    opacity: 0.72;
    animation: drift 38s linear infinite;
  }
  .cloud-3::before { width: 56px; height: 56px; top: -26px; left: 22px; }
  .cloud-3::after { width: 42px; height: 42px; top: -16px; right: 20px; }

  @keyframes sunPulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.06); }
  }
  @keyframes drift {
    0% { transform: translateX(-30px); }
    50% { transform: translateX(45px); }
    100% { transform: translateX(-30px); }
  }
</style>
"""


class PuzzleApp:
    def __init__(self) -> None:
        self.state = generate_solvable_state(DIFFICULTIES["Medium"])
        self.moves = 0
        self.solved_count = 0
        self.won = False
        self.difficulty = "Medium"
        self.algorithm = "astar_manhattan"
        self.speed = 0.25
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

    def _move_tile(self, idx: int) -> None:
        z = self.state.index(0)
        nxt = list(self.state)
        nxt[z], nxt[idx] = nxt[idx], nxt[z]
        self.state = tuple(nxt)
        self.moves += 1
        self.path, self.step_idx = [], 0
        self._check_win()
        self.refresh()

    def click_tile(self, idx: int) -> None:
        if not self.animating and self._movable(idx):
            self._move_tile(idx)

    def on_key(self, e: events.KeyEventArguments) -> None:
        if not e.action.keydown or self.animating:
            return
        z = self.state.index(0)
        r, c = z // 3, z % 3
        # Direction moves the adjacent tile into the empty slot
        delta = {
            "ArrowUp": (1, 0), "w": (1, 0),
            "ArrowDown": (-1, 0), "s": (-1, 0),
            "ArrowLeft": (0, 1), "a": (0, 1),
            "ArrowRight": (0, -1), "d": (0, -1),
        }.get(e.key.name)
        if not delta:
            return
        nr, nc = r + delta[0], c + delta[1]
        if 0 <= nr < 3 and 0 <= nc < 3:
            self._move_tile(nr * 3 + nc)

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
            self.timer.interval = self.speed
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
                btn.style("background-color: #e0f2fe !important; color: transparent !important;")
                btn.classes(
                    replace="w-28 h-28 rounded-2xl border-2 border-dashed border-sky-300 cursor-default"
                )
                continue

            btn.text = str(val)
            correct = val == GOAL_STATE[i]
            movable = self._movable(i) and not self.animating
            bg = "#059669" if correct else ("#0284c7" if movable else "#475569")
            btn.props("unelevated")
            btn.style(f"background-color: {bg} !important; color: #ffffff !important;")
            state_cls = (
                "cursor-pointer hover:-translate-y-0.5 hover:brightness-110 shadow-md ring-2 ring-sky-200"
                if movable
                else "cursor-default shadow-sm"
            )
            btn.classes(
                replace=f"w-28 h-28 text-4xl font-extrabold rounded-2xl transition-all duration-150 {state_cls}"
            )

        if self.moves_lbl:
            self.moves_lbl.text = str(self.moves)
        if self.solved_lbl:
            self.solved_lbl.text = str(self.solved_count)
        if self.status_lbl:
            if self.state == GOAL_STATE:
                self.status_lbl.text = "Selesai"
                self.status_lbl.classes(
                    replace="text-xs font-semibold px-3 py-1 rounded-full bg-emerald-100 text-emerald-700 border border-emerald-200"
                )
            elif is_solvable(self.state):
                self.status_lbl.text = "Solvable"
                self.status_lbl.classes(
                    replace="text-xs font-semibold px-3 py-1 rounded-full bg-sky-100 text-sky-700 border border-sky-200"
                )
            else:
                self.status_lbl.text = "Unsolvable"
                self.status_lbl.classes(
                    replace="text-xs font-semibold px-3 py-1 rounded-full bg-rose-100 text-rose-700 border border-rose-200"
                )
        if self.ai_lbl:
            if not self.last_result:
                self.ai_lbl.text = "Klik ubin atau gunakan tombol panah / WASD untuk bermain."
            elif self.last_result.solved:
                opt = max(0, len(self.last_result.path) - 1)
                progress = f" ({self.step_idx}/{opt})" if self.animating else ""
                self.ai_lbl.text = (
                    f"{self.last_result.algorithm}{progress} | "
                    f"Optimal: {opt} langkah | "
                    f"{self.last_result.nodes_explored} node | "
                    f"{self.last_result.elapsed_ms:.2f} ms"
                )
            else:
                self.ai_lbl.text = "Solusi tidak ditemukan."

    def build(self) -> None:
        ui.add_head_html(SKY_CSS)
        ui.keyboard(on_key=self.on_key)
        self.timer = ui.timer(self.speed, self._tick, active=False)

        ui.html(
            '<div class="sky-scene">'
            '<div class="sun"></div>'
            '<div class="cloud cloud-1"></div>'
            '<div class="cloud cloud-2"></div>'
            '<div class="cloud cloud-3"></div>'
            "</div>"
        )

        with ui.column().classes("relative z-10 w-full min-h-screen items-center justify-center p-6 gap-6"):
            with ui.column().classes("items-center gap-1"):
                ui.label("8-Puzzle AI Solver").classes("text-3xl font-extrabold tracking-tight text-slate-900")
                ui.label("CIE725 Game Development — A* Search & Breadth-First Search").classes(
                    "text-sm font-medium text-sky-900/80"
                )

            with ui.row().classes("w-full max-w-4xl gap-6 items-stretch justify-center flex-wrap"):
                # Papan 3x3
                with ui.card().classes(
                    "p-6 bg-white/85 backdrop-blur-md border border-white rounded-3xl gap-4 items-center justify-between shadow-xl"
                ):
                    with ui.row().classes("w-full items-center justify-between"):
                        ui.label("Papan 3×3").classes("text-sm font-bold text-slate-700")
                        self.status_lbl = ui.label("Solvable")

                    with ui.grid(columns=3).classes("gap-3 p-3.5 bg-sky-50/90 rounded-2xl border border-sky-200"):
                        for i in range(9):
                            self.tiles.append(
                                ui.button("", on_click=lambda _, idx=i: self.click_tile(idx))
                            )

                    ui.label("Hijau: posisi benar  •  Biru: bisa digeser (Klik / Arrow / WASD)").classes(
                        "text-xs font-medium text-slate-500"
                    )

                # Menu & Statistik
                with ui.card().classes(
                    "p-6 bg-white/85 backdrop-blur-md border border-white rounded-3xl w-96 gap-4 justify-between shadow-xl"
                ):
                    with ui.column().classes("w-full gap-3"):
                        ui.select(
                            options=list(DIFFICULTIES.keys()),
                            value=self.difficulty,
                            label="Tingkat Kesulitan",
                            on_change=lambda e: setattr(self, "difficulty", e.value),
                        ).props("outlined dense").classes("w-full bg-white rounded-lg")

                        ui.select(
                            options=ALGORITHMS,
                            value=self.algorithm,
                            label="Algoritma Pencarian",
                            on_change=lambda e: setattr(self, "algorithm", e.value),
                        ).props("outlined dense").classes("w-full bg-white rounded-lg")

                        with ui.row().classes("w-full items-center gap-3"):
                            ui.label("Kecepatan AI").classes("text-xs font-medium text-slate-600 whitespace-nowrap")
                            ui.slider(
                                min=0.1, max=0.6, step=0.05, value=self.speed,
                                on_change=lambda e: setattr(self, "speed", e.value),
                            ).props("color=sky-7 label").classes("flex-1")

                        ui.button("Solve dengan AI", on_click=self.solve_ai, icon="smart_toy").props(
                            "color=positive unelevated no-caps"
                        ).classes("w-full h-11 font-bold rounded-xl text-base shadow-sm")

                        with ui.grid(columns=2).classes("w-full gap-2.5"):
                            ui.button("Shuffle", on_click=self.shuffle, icon="shuffle").props(
                                "color=primary unelevated no-caps"
                            ).classes("rounded-xl h-10 font-semibold")
                            ui.button("Step", on_click=self.step_ai, icon="skip_next").props(
                                "color=blue-grey-7 unelevated no-caps"
                            ).classes("rounded-xl h-10 font-semibold")
                            ui.button("Stop", on_click=self.stop, icon="stop").props(
                                "color=negative outline no-caps"
                            ).classes("rounded-xl h-10 font-semibold")
                            ui.button("Reset", on_click=self.reset, icon="restart_alt").props(
                                "color=grey-7 outline no-caps"
                            ).classes("rounded-xl h-10 font-semibold")

                    ui.separator().classes("bg-sky-100")

                    with ui.column().classes("w-full gap-2.5"):
                        with ui.grid(columns=2).classes("w-full gap-2.5"):
                            with ui.column().classes("p-3 bg-sky-50 border border-sky-200 rounded-xl gap-0.5"):
                                ui.label("Problem Solved").classes("text-xs font-medium text-slate-500")
                                self.solved_lbl = ui.label("0").classes("text-2xl font-extrabold text-emerald-600")
                            with ui.column().classes("p-3 bg-sky-50 border border-sky-200 rounded-xl gap-0.5"):
                                ui.label("Langkah").classes("text-xs font-medium text-slate-500")
                                self.moves_lbl = ui.label("0").classes("text-2xl font-extrabold text-sky-600")

                        self.ai_lbl = ui.label().classes(
                            "text-xs font-medium text-slate-700 bg-sky-50 border border-sky-200 p-3 rounded-xl w-full leading-relaxed"
                        )
                        ui.label("Ruang state solvable: 181.440 kombinasi (9! / 2)").classes(
                            "text-[11px] text-slate-500 text-center w-full"
                        )

        self.refresh()


@ui.page("/")
def index() -> None:
    PuzzleApp().build()


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(title="8-Puzzle AI Solver", port=8080, reload=False)
