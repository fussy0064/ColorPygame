import pygame
import sys
import random

# Initialize Pygame
pygame.init()

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors (RGB)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 50, 255)
GRAY = (200, 200, 200)

COLORS = [RED, GREEN, BLUE]
COLOR_NAMES = {RED: "RED", GREEN: "GREEN", BLUE: "BLUE"}

# Set up the screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Color Phase")
clock = pygame.time.Clock()

# --- Classes ---
class Player:
    def __init__(self):
        self.size = 40
        self.x = SCREEN_WIDTH // 2 - self.size // 2
        self.y = SCREEN_HEIGHT - 100
        self.speed = 7
        self.color_index = 0
        self.color = COLORS[self.color_index]
        self.rect = pygame.Rect(self.x, self.y, self.size, self.size)

    def move(self, dx, dy):
        self.x += dx * self.speed
        self.y += dy * self.speed

        # Keep player on screen
        self.x = max(0, min(SCREEN_WIDTH - self.size, self.x))
        self.y = max(0, min(SCREEN_HEIGHT - self.size, self.y))
        self.rect.topleft = (self.x, self.y)

    def switch_color(self):
        self.color_index = (self.color_index + 1) % len(COLORS)
        self.color = COLORS[self.color_index]

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, WHITE, self.rect, 2) # outline

class Barrier:
    def __init__(self, speed):
        self.width = random.randint(150, 300)
        self.height = 30
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.color = random.choice(COLORS)
        self.speed = speed
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.passed = False

    def update(self):
        self.y += self.speed
        self.rect.y = self.y

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, WHITE, self.rect, 2)

# --- Main Game Loop ---
def main():
    player = Player()
    barriers = []
    
    score = 0
    font = pygame.font.SysFont(None, 36)
    large_font = pygame.font.SysFont(None, 72)
    
    barrier_spawn_timer = 0
    barrier_spawn_delay = 90 # frames
    base_speed = 4
    
    game_over = False
    
    running = True
    while running:
        # 1. Handle Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not game_over:
                    player.switch_color()
                if event.key == pygame.K_r and game_over:
                    # Restart game
                    main()
                    return
        
        keys = pygame.key.get_pressed()
        
        # 2. Update Logic
        if not game_over:
            # Player Movement
            dx = 0
            dy = 0
            if keys[pygame.K_LEFT]:
                dx = -1
            if keys[pygame.K_RIGHT]:
                dx = 1
            if keys[pygame.K_UP]:
                dy = -1
            if keys[pygame.K_DOWN]:
                dy = 1
            player.move(dx, dy)
            
            # Difficulty progression
            current_speed = base_speed + (score // 5)
            current_delay = max(30, barrier_spawn_delay - (score // 5) * 5)
            
            # Spawn Barriers
            barrier_spawn_timer += 1
            if barrier_spawn_timer >= current_delay:
                barriers.append(Barrier(current_speed))
                barrier_spawn_timer = 0
                
            # Update Barriers & Collision
            for barrier in barriers[:]:
                barrier.update()
                
                # Check collision
                if player.rect.colliderect(barrier.rect):
                    if player.color != barrier.color:
                        game_over = True
                
                # Update score if passed
                if barrier.y > player.y + player.size and not barrier.passed:
                    barrier.passed = True
                    score += 1
                    
                # Remove off-screen barriers
                if barrier.y > SCREEN_HEIGHT:
                    barriers.remove(barrier)
        
        # 3. Draw
        screen.fill(BLACK)
        
        # Draw game elements
        for barrier in barriers:
            barrier.draw(screen)
        player.draw(screen)
        
        # UI Elements
        score_text = font.render(f"Score: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        color_text = font.render(f"Color: {COLOR_NAMES[player.color]}", True, player.color)
        screen.blit(color_text, (10, 50))
        
        if game_over:
            game_over_text = large_font.render("GAME OVER", True, RED)
            restart_text = font.render("Press 'R' to Restart", True, WHITE)
            screen.blit(game_over_text, (SCREEN_WIDTH//2 - game_over_text.get_width()//2, SCREEN_HEIGHT//2 - 50))
            screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, SCREEN_HEIGHT//2 + 50))
            
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
