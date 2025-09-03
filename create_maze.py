# PROVIDED CODE BY DR.SHAWN STONE

import pygame
import json

# Initialize Pygame
pygame.init()

# Constants
GRID_SIZE = 20
CELL_SIZE = 40  # Increased size for better visibility
WINDOW_SIZE = GRID_SIZE * CELL_SIZE

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
GRAY = (200, 200, 200)

# Create the display window
screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("Maze Editor")

# Grid and state variables
grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
start = None
finish = None

def draw_grid():
    for x in range(GRID_SIZE):
        for y in range(GRID_SIZE):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if grid[x][y] == 1:
                pygame.draw.rect(screen, BLACK, rect)
            elif (x, y) == start:
                pygame.draw.rect(screen, RED, rect)
            elif (x, y) == finish:
                pygame.draw.rect(screen, GREEN, rect)
            else:
                pygame.draw.rect(screen, WHITE, rect)
    
    # Draw grid lines
    for x in range(0, WINDOW_SIZE, CELL_SIZE):
        pygame.draw.line(screen, GRAY, (x, 0), (x, WINDOW_SIZE))
    for y in range(0, WINDOW_SIZE, CELL_SIZE):
        pygame.draw.line(screen, GRAY, (0, y), (WINDOW_SIZE, y))

def save_maze(filename):
    maze_data = {
        "grid": grid,
        "start": start,
        "finish": finish
    }
    with open(filename, 'w') as f:
        json.dump(maze_data, f)

def load_maze(filename):
    global grid, start, finish
    with open(filename, 'r') as f:
        maze_data = json.load(f)
    grid = maze_data["grid"]
    start = tuple(maze_data["start"])
    finish = tuple(maze_data["finish"])

# Main loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            x, y = event.pos
            grid_x, grid_y = x // CELL_SIZE, y // CELL_SIZE
            if event.button == 1:  # Left click
                if grid[grid_x][grid_y] == 0:
                    grid[grid_x][grid_y] = 1
                else:
                    grid[grid_x][grid_y] = 0
            elif event.button == 3:  # Right click
                if start is None:
                    start = (grid_x, grid_y)
                elif finish is None:
                    finish = (grid_x, grid_y)
                else:
                    start = (grid_x, grid_y)
                    finish = None
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_s:
                save_maze("maze.json")
            elif event.key == pygame.K_l:
                load_maze("maze.json")

    screen.fill(WHITE)
    draw_grid()
    pygame.display.flip()

pygame.quit()
