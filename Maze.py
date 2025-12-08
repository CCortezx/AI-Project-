#maze generator + BFS, DFS, A*, timing
import pygame
import random
import sys
import time
from collections import deque
import heapq

# -----------------------------
# CONFIG
# -----------------------------
CELL = 10
MAZE_W = 71
MAZE_H = 41
FPS = 120

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED   = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE  = (50, 50, 255)
YELLOW = (255, 255, 0)

SCREEN_W = MAZE_W * CELL
SCREEN_H = MAZE_H * CELL


# ---------------------------------------------------
# MAZE GENERATION (DFS BACKTRACKER)
# ---------------------------------------------------
def generate_maze():
    maze = [[1 for _ in range(MAZE_W)] for _ in range(MAZE_H)]

    def neighbors(x, y):
        dirs = [(x+2,y),(x-2,y),(x,y+2),(x,y-2)]
        return [(nx, ny) for nx, ny in dirs
                if 1 <= nx < MAZE_W-1 and 1 <= ny < MAZE_H-1]

    stack = [(1,1)]
    maze[1][1] = 0

    start_time = time.time()

    while stack:
        x, y = stack[-1]
        unvisited = [(nx, ny) for (nx, ny) in neighbors(x,y) if maze[ny][nx] == 1]

        if unvisited:
            nx, ny = random.choice(unvisited)

            maze[(y+ny)//2][(x+nx)//2] = 0
            maze[ny][nx] = 0
            stack.append((nx, ny))

            yield maze, (nx, ny)
        else:
            stack.pop()

    maze[1][0] = 0
    maze[MAZE_H-2][MAZE_W-1] = 0

    end_time = time.time()
    print(f"MAZE GENERATED in {end_time - start_time:.4f} sec")

    yield maze, None


# ---------------------------------------------------
# SOLVERS
# ---------------------------------------------------
START = (0, 1)
END = (MAZE_W-1, MAZE_H-2)

# -----------------------
# BFS
# -----------------------
def solveBFS(maze):
    t0 = time.time()

    queue = deque([START])
    visited = {START: None}

    while queue:
        x, y = queue.popleft()
        if (x, y) == END: break

        for nx, ny in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
            if 0 <= nx < MAZE_W and 0 <= ny < MAZE_H:
                if maze[ny][nx] == 0 and (nx, ny) not in visited:
                    visited[(nx, ny)] = (x, y)
                    queue.append((nx, ny))
                    yield (nx, ny), None

    # Reconstruct path
    path = []
    cur = END
    while cur:
        path.append(cur)
        cur = visited.get(cur)
    path.reverse()

    t1 = time.time()
    print(f"BFS solve time: {t1 - t0:.4f} sec")

    for step in path:
        yield None, step


# -----------------------
# DFS
# -----------------------
def solveDFS(maze):
    t0 = time.time()

    stack = [START]
    visited = {START: None}

    while stack:
        x, y = stack.pop()
        if (x, y) == END: break

        for nx, ny in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
            if 0 <= nx < MAZE_W and 0 <= ny < MAZE_H:
                if maze[ny][nx] == 0 and (nx, ny) not in visited:
                    visited[(nx, ny)] = (x, y)
                    stack.append((nx, ny))
                    yield (nx, ny), None

    # Path backtracking
    path = []
    cur = END
    while cur:
        path.append(cur)
        cur = visited.get(cur)
    path.reverse()

    t1 = time.time()
    print(f"DFS solve time: {t1 - t0:.4f} sec")

    for step in path:
        yield None, step


# -----------------------
# A* Search
# -----------------------
def solveAStar(maze):
    def h(x, y):
        return abs(x - END[0]) + abs(y - END[1])

    t0 = time.time()

    pq = [(0 + h(*START), 0, START)]
    visited = {START: None}
    g_cost = {START: 0}

    while pq:
        f, g, (x, y) = heapq.heappop(pq)

        if (x, y) == END: break

        for nx, ny in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
            if 0 <= nx < MAZE_W and 0 <= ny < MAZE_H and maze[ny][nx] == 0:
                new_cost = g + 1
                if (nx, ny) not in g_cost or new_cost < g_cost[(nx,ny)]:
                    g_cost[(nx,ny)] = new_cost
                    visited[(nx,ny)] = (x, y)
                    f_new = new_cost + h(nx, ny)
                    heapq.heappush(pq, (f_new, new_cost, (nx,ny)))
                    yield (nx, ny), None

    # Build final path
    path = []
    cur = END
    while cur:
        path.append(cur)
        cur = visited.get(cur)
    path.reverse()

    t1 = time.time()
    print(f"A* solve time: {t1 - t0:.4f} sec")

    for step in path:
        yield None, step


# ---------------------------------------------------
# DRAWING
# ---------------------------------------------------
def draw(screen, maze, current, solver_cell, final_path):
    screen.fill(BLACK)

    for y in range(MAZE_H):
        for x in range(MAZE_W):
            if maze[y][x] == 1:
                pygame.draw.rect(screen, WHITE, (x*CELL, y*CELL, CELL, CELL))

    if current:
        pygame.draw.rect(screen, RED, (current[0]*CELL, current[1]*CELL, CELL, CELL))

    if solver_cell:
        pygame.draw.rect(screen, YELLOW, (solver_cell[0]*CELL, solver_cell[1]*CELL, CELL, CELL))

    if final_path:
        pygame.draw.rect(screen, GREEN, (final_path[0]*CELL, final_path[1]*CELL, CELL, CELL))

    pygame.draw.rect(screen, BLUE, (0, CELL, CELL, CELL))
    pygame.draw.rect(screen, GREEN, ((MAZE_W-1)*CELL, (MAZE_H-2)*CELL, CELL, CELL))


# ---------------------------------------------------
# MAIN
# ---------------------------------------------------
def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption("Maze Generator + BFS/DFS/A*")
    clock = pygame.time.Clock()

    gen = generate_maze()
    solving = False
    solver = None

    maze = None
    gen_cell = None
    solver_cell = None
    final_path = None

    print("Press 1 = BFS, 2 = DFS, 3 = A*")

    while True:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if maze is not None:
                    if event.key == pygame.K_1:
                        solver = solveBFS(maze)
                        solving = True
                    elif event.key == pygame.K_2:
                        solver = solveDFS(maze)
                        solving = True
                    elif event.key == pygame.K_3:
                        solver = solveAStar(maze)
                        solving = True

        if not solving:
            try:
                maze, gen_cell = next(gen)
            except StopIteration:
                pass
        else:
            try:
                solver_cell, final_path = next(solver)
            except StopIteration:
                solver_cell = None
                final_path = None

        if maze:
            draw(screen, maze, gen_cell, solver_cell, final_path)
        pygame.display.flip()


if __name__ == "__main__":
    main()
