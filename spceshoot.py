import pygame
import random
import sys

pygame.init()

# ---------------- НАЛАШТУВАННЯ ----------------

SCREEN_WIDTH = 480
SCREEN_HEIGHT = 640
FPS = 60

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 50, 50)
LIGHT_BLUE = (100, 180, 255)
DARK_BLUE = (10, 10, 40)
ORANGE = (255, 140, 0)
GRAY = (160, 160, 160)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Space Shooter")

clock = pygame.time.Clock()

font_big = pygame.font.SysFont("Arial", 48, bold=True)
font_small = pygame.font.SysFont("Arial", 24)

# ---------------- ГРАВЕЦЬ ----------------

class Player:

    def __init__(self):
        self.width = 40
        self.height = 60

        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - self.height - 20

        self.speed = 5
        self.cooldown = 0

    def move(self, keys):

        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed

        if keys[pygame.K_RIGHT] and self.x < SCREEN_WIDTH - self.width:
            self.x += self.speed

    def get_rect(self):
        return pygame.Rect(
            self.x,
            self.y,
            self.width,
            self.height
        )

    def draw(self, surface):

        cx = self.x + self.width // 2

        pygame.draw.polygon(surface, LIGHT_BLUE, [
            (cx, self.y),
            (self.x, self.y + self.height),
            (self.x + self.width, self.y + self.height)
        ])

        pygame.draw.polygon(surface, YELLOW, [
            (cx, self.y + 8),
            (cx - 8, self.y + 22),
            (cx + 8, self.y + 22)
        ])

        pygame.draw.rect(
            surface,
            ORANGE,
            (cx - 4, self.y + self.height - 4, 8, 12)
        )

# ---------------- КУЛЯ ----------------

class Bullet:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.width = 4
        self.height = 12

        self.speed = 9

    def update(self):
        self.y -= self.speed

    def off_screen(self):
        return self.y < -self.height

    def get_rect(self):
        return pygame.Rect(
            self.x,
            self.y,
            self.width,
            self.height
        )

    def draw(self, surface):

        pygame.draw.rect(
            surface,
            YELLOW,
            (self.x, self.y, self.width, self.height)
        )

# ---------------- АСТЕРОЇД ----------------

class Asteroid:

    def __init__(self, speed_bonus=0):

        self.r = random.randint(20, 44)

        self.x = random.randint(
            self.r,
            SCREEN_WIDTH - self.r
        )

        self.y = -self.r

        self.speed = random.uniform(2.0, 4.0) + speed_bonus

        shade = random.randint(110, 180)

        self.color = (
            shade,
            shade - 10,
            shade - 20
        )

    def update(self):
        self.y += self.speed

    def off_screen(self):
        return self.y - self.r > SCREEN_HEIGHT

    def get_rect(self):

        return pygame.Rect(
            self.x - self.r,
            self.y - self.r,
            self.r * 2,
            self.r * 2
        )

    def draw(self, surface):

        pygame.draw.circle(
            surface,
            self.color,
            (int(self.x), int(self.y)),
            self.r
        )

        crater_color = (
            self.color[0] - 40,
            self.color[1] - 40,
            self.color[2] - 40
        )

        pygame.draw.circle(
            surface,
            crater_color,
            (
                int(self.x) - self.r // 4,
                int(self.y) - self.r // 5
            ),
            self.r // 3
        )

# ---------------- ЗІРКИ ----------------

def make_stars(n=80):

    return [
        (
            random.randint(0, SCREEN_WIDTH),
            random.randint(0, SCREEN_HEIGHT),
            random.randint(80, 220)
        )
        for _ in range(n)
    ]

def draw_stars(surface, stars):

    for sx, sy, b in stars:

        pygame.draw.circle(
            surface,
            (b, b, b),
            (sx, sy),
            1
        )

# ---------------- ТЕКСТ ПО ЦЕНТРУ ----------------

def draw_centered(surface, text, font, color, cy):

    img = font.render(text, True, color)

    surface.blit(
        img,
        (
            SCREEN_WIDTH // 2 - img.get_width() // 2,
            cy
        )
    )

# ---------------- MAIN ----------------

def main():

    stars = make_stars()

    player = Player()

    bullets = []
    asteroids = []

    score = 0
    lives = 3

    spawn_timer = 0
    spawn_interval = 60

    game_over = False

    while True:

        clock.tick(FPS)

        # ---------- ПОДІЇ ----------

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:

                if event.key in (pygame.K_SPACE, pygame.K_UP):

                    if not game_over and player.cooldown <= 0:

                        bx = player.x + player.width // 2 - 2

                        bullets.append(
                            Bullet(bx, player.y)
                        )

                        player.cooldown = 18

                if event.key == pygame.K_r and game_over:
                    main()
                    return

        # ---------- ОНОВЛЕННЯ ----------

        if not game_over:

            keys = pygame.key.get_pressed()

            player.move(keys)

            if player.cooldown > 0:
                player.cooldown -= 1

            # кулі
            for b in bullets:
                b.update()

            bullets = [
                b for b in bullets
                if not b.off_screen()
            ]

            # астероїди
            spawn_timer += 1

            if spawn_timer >= spawn_interval:

                asteroids.append(
                    Asteroid(score * 0.003)
                )

                spawn_timer = 0

                spawn_interval = max(
                    25,
                    60 - score // 2
                )

            for a in asteroids:
                a.update()

            # колізії
            alive = []

            for a in asteroids:

                hit = False

                for b in bullets[:]:

                    if b.get_rect().colliderect(a.get_rect()):

                        bullets.remove(b)

                        score += 1

                        hit = True
                        break

                if not hit:
                    alive.append(a)

            asteroids = alive

            # зіткнення з кораблем
            for a in asteroids[:]:

                if a.get_rect().colliderect(
                    player.get_rect()
                ):

                    asteroids.remove(a)

                    lives -= 1

                    if lives <= 0:
                        game_over = True

            asteroids = [
                a for a in asteroids
                if not a.off_screen()
            ]

        # ---------- МАЛЮВАННЯ ----------

        screen.fill(DARK_BLUE)

        draw_stars(screen, stars)

        for b in bullets:
            b.draw(screen)

        for a in asteroids:
            a.draw(screen)

        if not game_over:
            player.draw(screen)

        # UI
        screen.blit(
            font_small.render(
                f"Рахунок: {score}",
                True,
                WHITE
            ),
            (10, 10)
        )

        screen.blit(
            font_small.render(
                f"Життя: {lives}",
                True,
                RED
            ),
            (10, 40)
        )

        screen.blit(
            font_small.render(
                "← → рух | ПРОБІЛ постріл",
                True,
                GRAY
            ),
            (10, SCREEN_HEIGHT - 30)
        )

        # GAME OVER
        if game_over:

            draw_centered(
                screen,
                "ГРА ЗАВЕРШЕНА",
                font_big,
                RED,
                220
            )

            draw_centered(
                screen,
                f"Рахунок: {score}",
                font_small,
                WHITE,
                290
            )

            draw_centered(
                screen,
                "Натисни R для рестарту",
                font_small,
                GRAY,
                330
            )

        pygame.display.flip()

# ---------------- ЗАПУСК ----------------

if __name__ == "__main__":
    main()