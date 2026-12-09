from __future__ import annotations

import heapq
import random
import time
from collections import deque
from dataclasses import dataclass
from typing import Callable

GOAL_STATE: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7, 8, 0)
GOAL_POSITIONS: dict[int, tuple[int, int]] = {
    val: (idx // 3, idx % 3) for idx, val in enumerate(GOAL_STATE) if val != 0
}


@dataclass
class SolveResult:
    solved: bool
    path: list[tuple[int, ...]]
    nodes_explored: int
    elapsed_ms: float
    algorithm: str


def is_solvable(state: tuple[int, ...]) -> bool:
    """Return True if the 8-puzzle state is solvable (even number of inversions)."""
    tiles = [t for t in state if t != 0]
    inversions = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inversions += 1
    return inversions % 2 == 0


def get_neighbors(state: tuple[int, ...]) -> list[tuple[int, ...]]:
    """Return all valid next states by sliding a tile into the blank (0) space."""
    zero_idx = state.index(0)
    row, col = zero_idx // 3, zero_idx % 3
    neighbors: list[tuple[int, ...]] = []

    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = row + dr, col + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            swap_idx = nr * 3 + nc
            new_state = list(state)
            new_state[zero_idx], new_state[swap_idx] = (
                new_state[swap_idx],
                new_state[zero_idx],
            )
            neighbors.append(tuple(new_state))
    return neighbors


def generate_solvable_state(steps: int = 30) -> tuple[int, ...]:
    """Generate a guaranteed solvable state by walking randomly from the goal state."""
    state = GOAL_STATE
    prev_state: tuple[int, ...] | None = None
    for _ in range(steps):
        neighbors = get_neighbors(state)
        if prev_state in neighbors and len(neighbors) > 1:
            neighbors.remove(prev_state)
        prev_state = state
        state = random.choice(neighbors)
    if state == GOAL_STATE:
        return generate_solvable_state(steps)
    return state


def manhattan_distance(state: tuple[int, ...]) -> int:
    """Sum of Manhattan distances of each numbered tile from its goal position."""
    distance = 0
    for idx, val in enumerate(state):
        if val != 0:
            r, c = idx // 3, idx % 3
            gr, gc = GOAL_POSITIONS[val]
            distance += abs(r - gr) + abs(c - gc)
    return distance


def misplaced_tiles(state: tuple[int, ...]) -> int:
    """Count of numbered tiles not in their goal position."""
    return sum(
        1 for idx, val in enumerate(state) if val != 0 and val != GOAL_STATE[idx]
    )


def _reconstruct_path(
    came_from: dict[tuple[int, ...], tuple[int, ...] | None],
    current: tuple[int, ...],
) -> list[tuple[int, ...]]:
    path: list[tuple[int, ...]] = []
    node: tuple[int, ...] | None = current
    while node is not None:
        path.append(node)
        node = came_from[node]
    path.reverse()
    return path


def solve_astar(
    start: tuple[int, ...],
    heuristic_name: str = "manhattan",
) -> SolveResult:
    """Solve 8-puzzle using A* Search with the selected heuristic."""
    start_time = time.perf_counter()
    if start == GOAL_STATE:
        return SolveResult(
            solved=True,
            path=[start],
            nodes_explored=1,
            elapsed_ms=0.0,
            algorithm=f"A* ({heuristic_name.title()})",
        )

    if not is_solvable(start):
        return SolveResult(
            solved=False,
            path=[],
            nodes_explored=0,
            elapsed_ms=(time.perf_counter() - start_time) * 1000,
            algorithm=f"A* ({heuristic_name.title()})",
        )

    heuristic_fn: Callable[[tuple[int, ...]], int] = (
        manhattan_distance if heuristic_name == "manhattan" else misplaced_tiles
    )

    open_heap: list[tuple[int, int, tuple[int, ...]]] = []
    heapq.heappush(open_heap, (heuristic_fn(start), 0, start))
    came_from: dict[tuple[int, ...], tuple[int, ...] | None] = {start: None}
    g_score: dict[tuple[int, ...], int] = {start: 0}
    closed: set[tuple[int, ...]] = set()
    nodes_explored = 0

    while open_heap:
        _, current_g, current = heapq.heappop(open_heap)
        if current in closed:
            continue
        closed.add(current)
        nodes_explored += 1

        if current == GOAL_STATE:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            return SolveResult(
                solved=True,
                path=_reconstruct_path(came_from, current),
                nodes_explored=nodes_explored,
                elapsed_ms=elapsed_ms,
                algorithm=f"A* ({heuristic_name.title()})",
            )

        for neighbor in get_neighbors(current):
            if neighbor in closed:
                continue
            tentative_g = current_g + 1
            if tentative_g < g_score.get(neighbor, 10**9):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score = tentative_g + heuristic_fn(neighbor)
                heapq.heappush(open_heap, (f_score, tentative_g, neighbor))

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    return SolveResult(
        solved=False,
        path=[],
        nodes_explored=nodes_explored,
        elapsed_ms=elapsed_ms,
        algorithm=f"A* ({heuristic_name.title()})",
    )


def solve_bfs(start: tuple[int, ...]) -> SolveResult:
    """Solve 8-puzzle using Breadth-First Search (uninformed)."""
    start_time = time.perf_counter()
    if start == GOAL_STATE:
        return SolveResult(
            solved=True,
            path=[start],
            nodes_explored=1,
            elapsed_ms=0.0,
            algorithm="BFS",
        )

    if not is_solvable(start):
        return SolveResult(
            solved=False,
            path=[],
            nodes_explored=0,
            elapsed_ms=(time.perf_counter() - start_time) * 1000,
            algorithm="BFS",
        )

    queue: deque[tuple[int, ...]] = deque([start])
    came_from: dict[tuple[int, ...], tuple[int, ...] | None] = {start: None}
    nodes_explored = 0

    while queue:
        current = queue.popleft()
        nodes_explored += 1
        if current == GOAL_STATE:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            return SolveResult(
                solved=True,
                path=_reconstruct_path(came_from, current),
                nodes_explored=nodes_explored,
                elapsed_ms=elapsed_ms,
                algorithm="BFS",
            )

        for neighbor in get_neighbors(current):
            if neighbor not in came_from:
                came_from[neighbor] = current
                queue.append(neighbor)

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    return SolveResult(
        solved=False,
        path=[],
        nodes_explored=nodes_explored,
        elapsed_ms=elapsed_ms,
        algorithm="BFS",
    )
