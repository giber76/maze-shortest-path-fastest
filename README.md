# Fastest Python 3.13 Maze Shortest-Path Solver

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
