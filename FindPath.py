# Alexander Chadzynski
# A* Pathfinding AI Script
# 10/12/2024
# This file will take in a JSON maze file that consists of 0's and 1's that will determine if it is an empty
# space or a wall, and determines the start and goal positions. The algorithm run through a search to find
# the best possible path. It will determine the best path using the f(n) = g(n) + h(n) where f(n) is the
# total determined cost of the path, g(n) is the actual path cost that being determined by adding 1 to every
# new calculated move, and h(n) being the heuristic value where the raw Manhattan distance will be determined
# but won't take into account walls or other obstacles. A* repeats itself until either the open set has no
# other positions, or the path is found. The user will first be prompted to select Euclidian or Manhattan heuristic
# calculation, then it will run the algorithm and show the path taken visually on the screen using pygame window.
# This was updated to also use the Agent from project1. Credit to Shawn Stone for original
# screen draw functions


import json
import heapq
import pygame
import math


# Constants
GRID_SIZE = 20
CELL_SIZE = 40
WINDOW_SIZE = GRID_SIZE * CELL_SIZE

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
GRAY = (200, 200, 200)
BLUE = (0, 0, 255)


def draw_grid(screen, grid, start, goal):
    for x in range(GRID_SIZE):
        for y in range(GRID_SIZE):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if grid[x][y] == 1:
                pygame.draw.rect(screen, BLACK, rect)
            elif (x, y) == start:
                pygame.draw.rect(screen, RED, rect)
            elif (x, y) == goal:
                pygame.draw.rect(screen, GREEN, rect)
            else:
                pygame.draw.rect(screen, WHITE, rect)
    # Draw grid lines
    for x in range(0, WINDOW_SIZE, CELL_SIZE):
        pygame.draw.line(screen, GRAY, (x, 0), (x, WINDOW_SIZE))
    for y in range(0, WINDOW_SIZE, CELL_SIZE):
        pygame.draw.line(screen, GRAY, (0, y), (WINDOW_SIZE, y))


# Load the JSON map
def load_map(filename):
    with open(filename, 'r') as file:
        data = json.load(file)
    return data['grid'], tuple(data['start']), tuple(data['finish'])




class Agent:
    def __init__(self, start_pos):
        self.pos = start_pos
        self.color = (0, 0, 255)
        self.open_set = []  # The array used to keep track of the queue of positions
        self.path = {}      # Postions to append to once we find the correct path and need to backtrack
        self.lowest_path = []   # This will be used when moving the agent


    # This runs everytime for a heuristic check
    def heuristic(self, position, goal_position, type):
        if type == 0:
            return self.manhattan(position, goal_position)
        elif type == 1:
            return self.euclidian(position, goal_position)


    # Heuristic function (Manhattan distance)
    def manhattan(self, positon, goal_position):
        # Essentially return the absolute value of the goal_positon - position to see total amount of moves needed
        return abs(goal_position[0] - positon[0]) + abs(goal_position[1] - positon[1])
                # (      x1        -     x2     ) +    (      y1         -     y2    )

    # Heuristic function 2 (Euclidian)
    def euclidian(self, position, goal_position):
        # This is basically the same exact thing as Manhattan but instead uses sqrt of the subtraction between the 2 distances
        # But each of them are also to the power of 2. Calculating the correct distance accounting for diagonal movement
        return math.sqrt((goal_position[0] - position[0]) ** 2 + (goal_position[1] - position[1]) ** 2)


    # A* algorithm implementation
    def a_star_search(self, grid, start, goal, heuristic_type):
        
        heapq.heappush(self.open_set, (self.heuristic(start, goal, heuristic_type), start))       # Pushes the start value with the h distance

        g = {start: 0}  # Dictionary that stores the cost of reaching the position and its cost
                        # Will not search paths if another cheaper path is found  


        visited_set = set() # This set will keep track of all positions already visited so that no duplicates can occur


        # f(n) = g(n) + h(n)
        # f(n) = Total cost
        # g(n) = Actual calculated path (However many spaces from the start we are)
        # h(n) = Heuristic - calculated as the start path of heuristic to goal assuming no obstacles

        while (self.open_set):

            # Steps that need to occur
            # 1. Pop lowest f(n) position
            # 2. Check if it is the goal
            # 3. Get adjacent positions and check if they have not been visited
            # 4. Continue searching through adjacent positions


            # Grabs and unpacks the position with the lowest h(n)
            heurstic_score, self.pos = heapq.heappop(self.open_set)
            visited_set.add(self.pos);  # Adds the current position to visited

            # Basic check to see if we have reached the destination
            if self.pos == goal:
                # Create the correct path and return it back to the user
                ret_path = self.create_lowest_path(goal)

                return ret_path
            
            for adjacent_position in self.get_adjacent_positions(grid, self.pos):

                # First check if the position we are checking is in visited. We don't want dupes
                if adjacent_position in visited_set:
                    continue

                # Calculate g(n) which is simply adding 1 from the current position
                new_g = g[self.pos] + 1  # New g will always be + 1 of the adjacent tile
                
                # We must check if the neighbor is newly visited or if the actual path is shorter than the old path g(n)
                if adjacent_position not in g or new_g < g[adjacent_position]:
                    # Update the path to include ((position to go): (where we came from))
                    # It will help when we unpack the positions when returning a correct path
                    self.path[adjacent_position] = self.pos
                    # The g value at the new positon is equal to the old g + 1 due to taking a step forward
                    g[adjacent_position] = new_g
                    # f(n) is then calculated using the equation f(n) = g(n) + h(n)
                    # And finally, this new adjacent positon is added to the priority queue with the new f(n)
                    heapq.heappush(self.open_set, (new_g + self.heuristic(adjacent_position, goal, heuristic_type), adjacent_position))

        return None    

    # Will get all adjacent positions from the current position
    def get_adjacent_positions(self, grid, positon):

        # Unpack the position passed in with X and Y values
        posX, posY = positon

        # Final array to be returned to display
        positions_to_return = []

        # This is the list of all the possible positions the cube can move
        directions_to_check = [
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1)
        ]

        # For each X and Y value that is in the possible moves, we must add (and negatives) the old position
        # to the new position to check
        for x, y in directions_to_check:
            newX, newY = posX + x, posY + y

            # It then goes through and sees if we are either at the far left hand side of the screen or at the far right
            # Then does the same and checks if we are either at the top of the screen or at the very bottom
            # Lastly, it needs to check if the adjacent space is empty and not a wall
            if 0 <= newX < len(grid) and 0 <= newY < len(grid[0]) and grid[newX][newY] == 0:
                positions_to_return.append((newX, newY))


        return positions_to_return

    
    def create_lowest_path(self, goal):
        # This path constructor works from a end -> start order
        # The current position at the start will be the goal since we have reached it
        current_position = goal
        end_path = [current_position]   # The end path is what we will return to the user

        # Now we must work our way backwards to traverse through each step taken

        # While there are any positions and paths that we traversed
        while current_position in self.path:
            # Update the current position to the previously taken position and then append it to the end_path
            current_position = self.path[current_position]
            end_path.append(current_position)

        # This path is from finish to start so we need to reverse the order 
        end_path.reverse()
        self.lowest_path = end_path

        return end_path
    

    # Moves the agent
    def move(self, step):
        # This uses the calculated lowest path after it has been generated from
        # A* path. Step is passed into the main function. It then moves it pos
        # by pos
        self.pos = self.lowest_path[step]

        return 
    

    # Draw onto screen
    def draw(self, screen):
        rect = pygame.Rect(self.pos[0] * CELL_SIZE, self.pos[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, self.color, rect)





# Main function to load map and run the A* search
def main():
    
    # Prompts the user to select a heuristic type
    heuristic_chosen = input("Please select a search method (0 [Manhattan] 1 [Euclidian]): ")
    
    # Type cast attempt
    try:
        heuristic_chosen = int(heuristic_chosen.strip())
    except:
        print(f"You must pass in the number 0 or 1. Exiting now...")
        quit(0)

    # Makes sure user passed in 0 or 1
    if heuristic_chosen != 0 and heuristic_chosen != 1:
        print("Please pass in 0 or 1. Exiting now...")
        quit(0)

    print("Running simulation... Please check for a new pygame window")


    grid, start, goal = load_map('mapA.json')

    # Once succesfully chosen we can initialize the screen
    # FOR SOME REASON PYGAME DOES NOT LOAD UP WITH AUTOMATIC FOCUS
    # THE A* AGENT WILL RUN ON THE PYGAME WINDOW
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
    pygame.display.set_caption("Maze Navigator")


    # Draw grid and create agent
    draw_grid(screen, grid, start, goal)
    agent = Agent(start)
    

    # Run A* algorithm
    path = agent.a_star_search(grid, start, goal, heuristic_chosen)

    # This is the index that will keep track of the current step order
    # when moving the agent
    step = 0

    if not path:
        print("No Path found")
        return

    running = True
    clock = pygame.time.Clock()
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False


        # Populates the screen
        screen.fill(WHITE)
        draw_grid(screen, grid, start, goal)
        # Moves the agent step by step from lowest_path
        agent.move(step)
        # Draws the agent on screen once moved
        agent.draw(screen)
        pygame.display.flip()

        # Adds one to step after moving
        step += 1
        clock.tick(4)  # Control the speed of the agent
        

        # Checks to see if we have succesfully moved all the way
        if step >= len(agent.lowest_path):
            print(f"Succesfully traversed through path with {step} moves")
            print(f"Lowest path callback:  {agent.lowest_path}")
            running = False


    pygame.quit()

    

if __name__ == '__main__':
    main()
