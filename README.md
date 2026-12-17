# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/giber76/maze-shortest-path-fastest/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/giber76/maze-shortest-path-fastest/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Hybrid solver, chosen per maze by size, wall density and Manhattan distance:

- A short budgeted bidirectional BFS first, expanding the smaller frontier:
  settles mazes where one side is shut in a small region, and close S/E pairs.
- Bitset ball dilation over one big integer (one bit per cell, the newline
  column acting as a wall column) for open grids, where the path is short
  relative to the grid; it aborts to BFS if the path runs past a cost cap.
- Bidirectional BFS for dense/perfect/looped mazes, falling back to plain
  list-grid BFS when the frontiers stay tiny (serpentines, long corridors).

Reads the mazes from the single file in the input directory and writes one
answer line per maze to the output directory.
