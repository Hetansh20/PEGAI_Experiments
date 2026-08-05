import pygame
import random
import sys

# --- Constants ---
# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Grid properties (for snake and food placement)
GRID_SIZE = 20  # Size of each square in pixels
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Colors (RGB tuples)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
DARK_GREEN = (0, 150, 0) # For snake head, slightly different

# Game speed
INITIAL_SPEED = 10  # Frames per second
SPEED_INCREMENT = 1 # How much speed increases
SPEED_INCREASE_INTERVAL = 5 # Increase speed every X points

# --- Pygame Initialization ---
pygame.init()
pygame.display.set_caption("PySnake!") # Window title

# Set up the screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

# Clock to control game speed
clock = pygame.time.Clock()

# Fonts for text display
font = pygame.font.Font(None, 36) # Default font, size 36 for score/instructions
large_font = pygame.font.Font(None, 72) # Larger font for "Game Over"

# --- Game State Variables (Global for simplicity in this example) ---
snake_segments = []  # List of (x, y) tuples representing snake body parts
snake_direction = (0, 0)  # (dx, dy) - initial direction, (0,0) means not moving
food_pos = (0, 0)    # (x, y) tuple for food position
score = 0
game_over = False
current_speed = INITIAL_SPEED

# --- Helper Functions ---

def draw_object(surface, color, pos):
    """Draws a square object on the grid."""
    # Convert grid coordinates to pixel coordinates
    rect = pygame.Rect(pos[0] * GRID_SIZE, pos[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
    pygame.draw.rect(surface, color, rect)

def draw_text(surface, text, color, x, y, font_obj):
    """Draws text on the screen."""
    text_surface = font_obj.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.center = (x, y)
    surface.blit(text_surface, text_rect)

def generate_food(snake_body):
    """Generates a random position for food, ensuring it doesn't spawn on the snake."""
    while True:
        x = random.randint(0, GRID_WIDTH - 1)
        y = random.randint(0, GRID_HEIGHT - 1)
        # Check if the potential food position collides with any part of the snake
        if (x, y) not in snake_body:
            return (x, y)

def reset_game():
    """Resets all game variables to their initial state for a new game."""
    global snake_segments, snake_direction, food_pos, score, game_over, current_speed

    # Initial snake position (middle of the screen)
    snake_segments = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
    # Initial direction (up)
    snake_direction = (0, -1)
    score = 0
    game_over = False
    current_speed = INITIAL_SPEED
    food_pos = generate_food(snake_segments) # Generate first food item

# --- Main Game Loop ---

def main_game_loop():
    global snake_segments, snake_direction, food_pos, score, game_over, current_speed

    running = True
    reset_game() # Initialize game state at the start

    while running:
        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False # User closed the window
            elif event.type == pygame.KEYDOWN:
                if game_over:
                    # If game is over, only 'R' key matters for restart
                    if event.key == pygame.K_r:
                        reset_game()
                else:
                    # Handle snake direction changes
                    # Prevent 180-degree turns (e.g., going down when currently going up)
                    if event.key == pygame.K_UP and snake_direction != (0, 1):
                        snake_direction = (0, -1)
                    elif event.key == pygame.K_DOWN and snake_direction != (0, -1):
                        snake_direction = (0, 1)
                    elif event.key == pygame.K_LEFT and snake_direction != (1, 0):
                        snake_direction = (-1, 0)
                    elif event.key == pygame.K_RIGHT and snake_direction != (-1, 0):
                        snake_direction = (1, 0)

        # --- Game Logic (only if game is not over) ---
        if not game_over:
            # Calculate new head position
            head_x, head_y = snake_segments[0]
            new_head = (head_x + snake_direction[0], head_y + snake_direction[1])

            # --- Collision Detection ---
            # 1. Wall collision
            if not (0 <= new_head[0] < GRID_WIDTH and 0 <= new_head[1] < GRID_HEIGHT):
                game_over = True
            # 2. Self-collision (if new head is part of the body, excluding the current head)
            # We check against snake_segments[1:] because snake_segments[0] is the current head,
            # and the new_head will become the new snake_segments[0].
            elif new_head in snake_segments:
                game_over = True

            if not game_over: # If no collision, proceed with snake movement
                snake_segments.insert(0, new_head) # Add new head

                # 3. Food collision
                if new_head == food_pos:
                    score += 1
                    food_pos = generate_food(snake_segments) # Generate new food

                    # Increase speed based on score
                    if score % SPEED_INCREASE_INTERVAL == 0:
                        # Cap the speed to prevent it from becoming unplayable
                        if current_speed < 60: # Max speed of 60 FPS
                            current_speed += SPEED_INCREMENT
                else:
                    snake_segments.pop() # Remove tail if no food eaten (snake moves)

        # --- Drawing ---
        screen.fill(BLACK) # Clear screen with black background

        # Draw food
        draw_object(screen, RED, food_pos)

        # Draw snake body
        for i, segment in enumerate(snake_segments):
            # Draw head with a slightly different color for distinction
            color = DARK_GREEN if i == 0 else GREEN
            draw_object(screen, color, segment)

        # Draw score
        draw_text(screen, f"Score: {score}", WHITE, SCREEN_WIDTH // 2, 30, font)

        # --- Game Over Screen ---
        if game_over:
            screen.fill(BLACK) # Clear screen again for game over message
            draw_text(screen, "GAME OVER!", RED, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50, large_font)
            draw_text(screen, f"Final Score: {score}", WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, font)
            draw_text(screen, "Press 'R' to Restart", WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50, font)

        # --- Update Display ---
        pygame.display.flip() # Update the full display Surface to the screen

        # --- Control Frame Rate ---
        # Limits the game to current_speed frames per second (FPS)
        clock.tick(current_speed)

    pygame.quit() # Uninitialize Pygame modules
    sys.exit() # Exit the program

# --- Run the game ---
if __name__ == "__main__":
    main_game_loop()