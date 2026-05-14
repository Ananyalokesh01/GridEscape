import pygame
import random
import heapq

pygame.init()


# SCREEN SETTINGS


WIDTH = 600
HEIGHT = 600

CELL_SIZE = 30

ROWS = HEIGHT // CELL_SIZE
COLS = WIDTH // CELL_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption(
    "GridEscape"
)


# COLORS


BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

GREEN = (0, 255, 0)      # Player
RED = (255, 0, 0)        # Food
BLUE = (0, 0, 255)       # Enemy

GRAY = (100, 100, 100)   # Obstacles

YELLOW = (255, 255, 0)   # Path to food
PURPLE = (255, 0, 255)   # Enemy path


# PLAYER SETTINGS


agent_x = 2
agent_y = 2

health = 3
score = 0


# ENEMY SETTINGS


enemy_x = 17
enemy_y = 17


# FOOD SETTINGS


food_x = 15
food_y = 5


# OBSTACLES


obstacles = []

for i in range(45):

    obstacle_x = random.randint(
        0,
        COLS - 1
    )

    obstacle_y = random.randint(
        0,
        ROWS - 1
    )

    if (

        (obstacle_x, obstacle_y)
        != (agent_x, agent_y)

        and

        (obstacle_x, obstacle_y)
        != (food_x, food_y)

        and

        (obstacle_x, obstacle_y)
        != (enemy_x, enemy_y)

    ):

        obstacles.append(
            (obstacle_x, obstacle_y)
        )


# CLOCK


clock = pygame.time.Clock()


# FONT

font = pygame.font.SysFont(
    None,
    36
)


# ENEMY SPEED


enemy_move_delay = 2
enemy_move_counter = 0


# HEURISTIC FUNCTION

def heuristic(a, b):

    return (

        abs(a[0] - b[0])

        +

        abs(a[1] - b[1])

    )


# A* PATHFINDING

def a_star(start, goal):

    open_list = []

    heapq.heappush(
        open_list,
        (0, start)
    )

    came_from = {}

    g_score = {}
    g_score[start] = 0

    f_score = {}
    f_score[start] = heuristic(
        start,
        goal
    )

    while open_list:

        current = heapq.heappop(
            open_list
        )[1]

        # Goal reached
        if current == goal:

            path = []

            while current in came_from:

                path.append(current)

                current = came_from[current]

            path.reverse()

            return path

        x, y = current

        neighbors = [

            (x + 1, y),
            (x - 1, y),

            (x, y + 1),
            (x, y - 1)

        ]

        for neighbor in neighbors:

            nx, ny = neighbor

            # Boundary check
            if nx < 0 or nx >= COLS:
                continue

            if ny < 0 or ny >= ROWS:
                continue

            # Obstacle check
            if neighbor in obstacles:
                continue

            tentative_g = (
                g_score[current] + 1
            )

            if (

                neighbor not in g_score

                or

                tentative_g
                <
                g_score[neighbor]

            ):

                came_from[neighbor] = current

                g_score[neighbor] = tentative_g

                f_score[neighbor] = (

                    tentative_g

                    +

                    heuristic(
                        neighbor,
                        goal
                    )

                )

                heapq.heappush(

                    open_list,

                    (
                        f_score[neighbor],
                        neighbor
                    )

                )

    return []


# GAME LOOP


running = True

while running:

    clock.tick(10)


    # EVENTS

    for event in pygame.event.get():

        # Close window
        if event.type == pygame.QUIT:
            running = False

        # PLAYER MOVEMENT
        if event.type == pygame.KEYDOWN:

            new_x = agent_x
            new_y = agent_y

            # LEFT
            if event.key == pygame.K_LEFT:
                new_x -= 1

            # RIGHT
            if event.key == pygame.K_RIGHT:
                new_x += 1

            # UP
            if event.key == pygame.K_UP:
                new_y -= 1

            # DOWN
            if event.key == pygame.K_DOWN:
                new_y += 1

            # Boundary check
            if new_x < 0 or new_x >= COLS:
                continue

            if new_y < 0 or new_y >= ROWS:
                continue

            # Obstacle collision
            if (
                new_x,
                new_y
            ) not in obstacles:

                agent_x = new_x
                agent_y = new_y

    
    # PLAYER PATH TO FOOD
   

    food_path = a_star(

        (agent_x, agent_y),

        (food_x, food_y)

    )

    # ======================================
    # ENEMY PATH TO PLAYER
    # ======================================

    enemy_path = a_star(

        (enemy_x, enemy_y),

        (agent_x, agent_y)

    )

    # ======================================
    # ENEMY MOVEMENT
    # ======================================

    enemy_move_counter += 1

    if enemy_move_counter >= enemy_move_delay:

        if len(enemy_path) > 0:

            enemy_x, enemy_y = enemy_path[0]

        enemy_move_counter = 0

    # ======================================
    # FOOD COLLISION
    # ======================================

    if (
        agent_x == food_x
        and
        agent_y == food_y
    ):

        score += 1

        while True:

            food_x = random.randint(
                0,
                COLS - 1
            )

            food_y = random.randint(
                0,
                ROWS - 1
            )

            if (
                (food_x, food_y)
                not in obstacles
            ):
                break

    
    # ENEMY COLLISION
   

    if (
        agent_x == enemy_x
        and
        agent_y == enemy_y
    ):

        health -= 1

        print("Health:", health)

        # Reset enemy position
        enemy_x = 17
        enemy_y = 17

        if health <= 0:

            print("GAME OVER")
            print("Final Score:", score)

            running = False

    # ======================================
    # DRAW BACKGROUND
    # ======================================

    screen.fill(BLACK)

    # ======================================
    # DRAW GRID
    # ======================================

    for row in range(ROWS):

        for col in range(COLS):

            rect = pygame.Rect(

                col * CELL_SIZE,

                row * CELL_SIZE,

                CELL_SIZE,

                CELL_SIZE

            )

            pygame.draw.rect(
                screen,
                WHITE,
                rect,
                1
            )

    # ======================================
    # DRAW OBSTACLES
    # ======================================

    for obstacle in obstacles:

        obstacle_rect = pygame.Rect(

            obstacle[0] * CELL_SIZE,

            obstacle[1] * CELL_SIZE,

            CELL_SIZE,

            CELL_SIZE

        )

        pygame.draw.rect(
            screen,
            GRAY,
            obstacle_rect
        )

    # ======================================
    # DRAW FOOD PATH
    # ======================================

    for step in food_path:

        center_x = (
            step[0] * CELL_SIZE
            +
            CELL_SIZE // 2
        )

        center_y = (
            step[1] * CELL_SIZE
            +
            CELL_SIZE // 2
        )

        pygame.draw.circle(
            screen,
            YELLOW,
            (center_x, center_y),
            4
        )

    # ======================================
    # DRAW ENEMY PATH
    # ======================================

    for step in enemy_path:

        center_x = (
            step[0] * CELL_SIZE
            +
            CELL_SIZE // 2
        )

        center_y = (
            step[1] * CELL_SIZE
            +
            CELL_SIZE // 2
        )

        pygame.draw.circle(
            screen,
            PURPLE,
            (center_x, center_y),
            3
        )

    # ======================================
    # DRAW FOOD
    # ======================================

    food_rect = pygame.Rect(

        food_x * CELL_SIZE,

        food_y * CELL_SIZE,

        CELL_SIZE,

        CELL_SIZE

    )

    pygame.draw.rect(
        screen,
        RED,
        food_rect
    )

    # ======================================
    # DRAW PLAYER
    # ======================================

    agent_rect = pygame.Rect(

        agent_x * CELL_SIZE,

        agent_y * CELL_SIZE,

        CELL_SIZE,

        CELL_SIZE

    )

    pygame.draw.rect(
        screen,
        GREEN,
        agent_rect
    )

    # ======================================
    # DRAW ENEMY
    # ======================================

    enemy_rect = pygame.Rect(

        enemy_x * CELL_SIZE,

        enemy_y * CELL_SIZE,

        CELL_SIZE,

        CELL_SIZE

    )

    pygame.draw.rect(
        screen,
        BLUE,
        enemy_rect
    )

    # ======================================
    # SCORE TEXT
    # ======================================

    score_text = font.render(

        "Score: " + str(score),

        True,

        WHITE

    )

    screen.blit(
        score_text,
        (10, 10)
    )

    # ======================================
    # HEALTH TEXT
    # ======================================

    health_text = font.render(

        "Health: " + str(health),

        True,

        WHITE

    )

    screen.blit(
        health_text,
        (10, 45)
    )

    # ======================================
    # UPDATE DISPLAY
    # ======================================

    pygame.display.update()

pygame.quit()