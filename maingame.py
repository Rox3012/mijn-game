import math
import sys
import pygame

pygame.init()
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Coin Collector")
clock = pygame.time.Clock()

FONT = pygame.font.SysFont(None, 36)
LARGE_FONT = pygame.font.SysFont(None, 72)

COIN_SCORE = 10
TOTAL_TIME = 30

PLAYER_SPEED = 300
JUMP_SPEED = 850
GRAVITY = 1600

LEVELS = [
    {
        "bg_top": (65, 170, 255),
        "bg_bottom": (15, 80, 160),
        "platform_color": (220, 210, 170),
        "obstacle_color": (190, 80, 90),
        "platforms": [
            pygame.Rect(0, HEIGHT - 50, WIDTH, 50),
            pygame.Rect(180, HEIGHT - 180, 220, 28),
            pygame.Rect(460, HEIGHT - 250, 200, 28),
            pygame.Rect(760, HEIGHT - 310, 180, 28),
        ],
        "coins": [
            (560, HEIGHT - 80), (720, HEIGHT - 80), (860, HEIGHT - 80),
            (200, HEIGHT - 200), (340, HEIGHT - 200),
            (520, HEIGHT - 270), (620, HEIGHT - 270),
            (780, HEIGHT - 330), (920, HEIGHT - 330),
        ],
        "obstacles": [
            pygame.Rect(360, HEIGHT - 70, 120, 22),
        ],
    },
    {
        "bg_top": (120, 90, 190),
        "bg_bottom": (25, 20, 90),
        "platform_color": (185, 155, 225),
        "obstacle_color": (170, 90, 100),
        "platforms": [
            pygame.Rect(0, HEIGHT - 50, WIDTH, 50),
            pygame.Rect(140, HEIGHT - 190, 160, 24),
            pygame.Rect(360, HEIGHT - 250, 160, 24),
            pygame.Rect(600, HEIGHT - 210, 200, 24),
            pygame.Rect(820, HEIGHT - 300, 150, 24),
        ],
        "coins": [
            (550, HEIGHT - 80), (850, HEIGHT - 80),
            (180, HEIGHT - 210), (250, HEIGHT - 210),
            (420, HEIGHT - 280), (500, HEIGHT - 280),
            (710, HEIGHT - 240), (760, HEIGHT - 240),
        ],
        "obstacles": [
            pygame.Rect(280, HEIGHT - 70, 120, 22),
            pygame.Rect(620, HEIGHT - 70, 120, 22),
            pygame.Rect(580, HEIGHT - 240, 100, 22),
        ],
    },
    {
        "bg_top": (35, 155, 90),
        "bg_bottom": (10, 60, 40),
        "platform_color": (170, 215, 170),
        "obstacle_color": (190, 125, 80),
        "platforms": [
            pygame.Rect(0, HEIGHT - 50, WIDTH, 50),
            pygame.Rect(120, HEIGHT - 180, 150, 24),
            pygame.Rect(340, HEIGHT - 260, 160, 24),
            pygame.Rect(560, HEIGHT - 330, 150, 24),
            pygame.Rect(760, HEIGHT - 250, 160, 24),
            pygame.Rect(920, HEIGHT - 200, 60, 24),
        ],
        "coins": [
            (150, HEIGHT - 80),
            (180, HEIGHT - 200), (210, HEIGHT - 200),
            (400, HEIGHT - 290), (500, HEIGHT - 290),
            (640, HEIGHT - 350), (730, HEIGHT - 350),
            (810, HEIGHT - 270), (890, HEIGHT - 270),
        ],
        "obstacles": [
            pygame.Rect(220, HEIGHT - 70, 90, 22),
            pygame.Rect(500, HEIGHT - 70, 100, 22),
            pygame.Rect(760, HEIGHT - 70, 90, 22),
            pygame.Rect(840, HEIGHT - 230, 80, 20),
        ],
    },
]


def draw_gradient_background(surface, top_color, bottom_color):
    for y in range(HEIGHT):
        blend = y / HEIGHT
        color = (
            int(top_color[0] * (1 - blend) + bottom_color[0] * blend),
            int(top_color[1] * (1 - blend) + bottom_color[1] * blend),
            int(top_color[2] * (1 - blend) + bottom_color[2] * blend),
        )
        pygame.draw.line(surface, color, (0, y), (WIDTH, y))


def draw_background_glow(surface, level):
    glow1 = pygame.Surface((220, 220), pygame.SRCALPHA)
    pygame.draw.circle(glow1, (*level["bg_top"], 80), (110, 110), 110)
    surface.blit(glow1, (80, 40), special_flags=pygame.BLEND_RGBA_ADD)

    glow2 = pygame.Surface((180, 180), pygame.SRCALPHA)
    pygame.draw.circle(glow2, (*level["bg_bottom"], 70), (90, 90), 90)
    surface.blit(glow2, (700, 60), special_flags=pygame.BLEND_RGBA_ADD)


def render_text(text, size, color=(255, 255, 255)):
    font = LARGE_FONT if size == "large" else FONT
    return font.render(text, True, color)


def draw_centered_text(surface, text, size, y, color=(255, 255, 255)):
    rendered = render_text(text, size, color)
    rect = rendered.get_rect(center=(WIDTH // 2, y))
    surface.blit(rendered, rect)


class Player:
    def __init__(self):
        self.rect = pygame.Rect(80, HEIGHT - 120, 40, 60)
        self.velocity = pygame.Vector2(0, 0)
        self.on_ground = False

    def update(self, dt, platforms):
        keys = pygame.key.get_pressed()
        self.velocity.x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.velocity.x = -PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.velocity.x = PLAYER_SPEED
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
            self.velocity.y = -JUMP_SPEED
            self.on_ground = False

        self.velocity.y += GRAVITY * dt
        self.rect.x += round(self.velocity.x * dt)
        self.collide(platforms, dx=True)
        self.rect.y += round(self.velocity.y * dt)
        self.collide(platforms, dy=True)

        if self.rect.top > HEIGHT:
            self.rect.bottom = HEIGHT - 50
            self.velocity = pygame.Vector2(0, 0)
            self.on_ground = True

    def collide(self, platforms, dx=False, dy=False):
        for platform in platforms:
            if self.rect.colliderect(platform):
                if dx:
                    if self.velocity.x > 0:
                        self.rect.right = platform.left
                    elif self.velocity.x < 0:
                        self.rect.left = platform.right
                    self.velocity.x = 0
                if dy:
                    if self.velocity.y > 0:
                        self.rect.bottom = platform.top
                        self.on_ground = True
                    elif self.velocity.y < 0:
                        self.rect.top = platform.bottom
                    self.velocity.y = 0

    def draw(self, surface):
        body = pygame.Rect(self.rect.x, self.rect.y + 12, self.rect.width, self.rect.height - 12)
        pygame.draw.ellipse(surface, (255, 255, 255), body)

        left_ear = pygame.Rect(self.rect.x + 6, self.rect.y - 18, 18, 40)
        right_ear = pygame.Rect(self.rect.x + self.rect.width - 24, self.rect.y - 18, 18, 40)
        pygame.draw.ellipse(surface, (255, 255, 255), left_ear)
        pygame.draw.ellipse(surface, (255, 255, 255), right_ear)
        pygame.draw.ellipse(surface, (255, 190, 190), left_ear.inflate(-12, -8))
        pygame.draw.ellipse(surface, (255, 190, 190), right_ear.inflate(-12, -8))

        face = pygame.Rect(self.rect.x + 6, self.rect.y + 18, self.rect.width - 12, self.rect.height - 24)
        pygame.draw.ellipse(surface, (255, 255, 255), face)

        left_eye = pygame.Rect(self.rect.x + 14, self.rect.y + 32, 8, 10)
        right_eye = pygame.Rect(self.rect.x + self.rect.width - 22, self.rect.y + 32, 8, 10)
        pygame.draw.ellipse(surface, (50, 50, 50), left_eye)
        pygame.draw.ellipse(surface, (50, 50, 50), right_eye)

        nose = pygame.Rect(self.rect.x + self.rect.width // 2 - 6, self.rect.y + 46, 12, 10)
        pygame.draw.ellipse(surface, (255, 150, 180), nose)

        mouth_start = (self.rect.x + self.rect.width // 2, self.rect.y + 56)
        pygame.draw.line(surface, (180, 80, 120), mouth_start, (mouth_start[0] - 8, mouth_start[1] + 8), 2)
        pygame.draw.line(surface, (180, 80, 120), mouth_start, (mouth_start[0] + 8, mouth_start[1] + 8), 2)


class Game:
    def __init__(self):
        self.state = "start"
        self.level_index = 0
        self.selected_level = 0
        self.unlocked_level = 0
        self.score = 0
        self.time_left = TOTAL_TIME
        self.player = Player()
        self.coins = []
        self.obstacles = []
        self.level = None
        self.load_level()
        self.coin_sound = None
        self.init_sound()

    def init_sound(self):
        try:
            pygame.mixer.init()
            self.coin_sound = pygame.mixer.Sound(self.create_beep())
        except pygame.error:
            self.coin_sound = None

    def create_beep(self):
        sample_rate = 44100
        duration = 0.1
        frequency = 880
        n_samples = int(sample_rate * duration)
        sound_buffer = bytearray()
        for i in range(n_samples):
            value = int(32767 * 0.2 * math.sin(2 * math.pi * frequency * i / sample_rate))
            sound_buffer += value.to_bytes(2, byteorder="little", signed=True)
        return bytes(sound_buffer)

    def load_level(self):
        self.level = LEVELS[self.level_index]
        self.coins = [pygame.Rect(x - 12, y - 12, 24, 24) for x, y in self.level["coins"]]
        self.obstacles = self.level["obstacles"]
        self.player = Player()

    def levels_coins(self, index):
        return LEVELS[index]["coins"]

    def reset(self):
        self.state = "start"
        self.level_index = 0
        self.selected_level = 0
        self.unlocked_level = 0
        self.score = 0
        self.time_left = TOTAL_TIME
        self.load_level()

    def start_selected_level(self):
        self.level_index = self.selected_level
        self.time_left = TOTAL_TIME
        self.load_level()
        self.state = "playing"

    def prepare_next_level(self):
        if self.level_index + 1 >= len(LEVELS):
            self.state = "level_complete"
        else:
            self.unlocked_level = max(self.unlocked_level, self.level_index + 1)
            self.selected_level = self.level_index + 1
            self.state = "level_complete"

    def update(self, dt):
        if self.state != "playing":
            return
        self.time_left -= dt
        if self.time_left <= 0:
            self.time_left = 0
            self.state = "level_failed"
            return
        self.player.update(dt, self.level["platforms"])
        self.check_coin_collection()
        self.check_obstacle_collision()
        if not self.coins:
            self.prepare_next_level()

    def check_coin_collection(self):
        collected = []
        for coin in self.coins:
            if self.player.rect.colliderect(coin):
                collected.append(coin)
        for coin in collected:
            self.coins.remove(coin)
            self.score += COIN_SCORE
            if self.coin_sound:
                self.coin_sound.play()

    def check_obstacle_collision(self):
        for obstacle in self.obstacles:
            if self.player.rect.colliderect(obstacle):
                self.state = "level_failed"
                break

    def draw(self):
        if self.state == "playing":
            draw_gradient_background(screen, self.level["bg_top"], self.level["bg_bottom"])
            draw_background_glow(screen, self.level)
        else:
            draw_gradient_background(screen, (20, 20, 40), (5, 5, 15))

        if self.state == "start":
            self.draw_start_screen()
        elif self.state == "level_complete":
            self.draw_level_complete_screen()
        elif self.state == "all_complete":
            self.draw_all_complete_screen()
        elif self.state == "level_failed":
            self.draw_level_failed_screen()
        elif self.state == "level_select":
            self.draw_level_select_screen()
        elif self.state == "playing":
            self.draw_level()
        elif self.state == "game_over":
            self.draw_game_over_screen()

    def draw_start_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 15, 30, 220))
        screen.blit(overlay, (0, 0))
        title = render_text("Coin Collector", "large", (255, 235, 180))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 3)))

        draw_centered_text(screen, "3 uitdagende levels", "small", HEIGHT // 3 + 80, (220, 220, 255))
        draw_centered_text(screen, "Verzamel munten in 60 seconden per level", "small", HEIGHT // 3 + 120)
        draw_centered_text(screen, "WASD of pijltjestoetsen = bewegen", "small", HEIGHT // 3 + 170)
        draw_centered_text(screen, "Spatie = springen", "small", HEIGHT // 3 + 205)
        draw_centered_text(screen, "ENTER = starten", "small", HEIGHT // 3 + 255, (255, 210, 140))

    def draw_level_select_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 10, 20, 220))
        screen.blit(overlay, (0, 0))
        draw_centered_text(screen, "Kies een level", "large", HEIGHT // 8, (255, 235, 180))
        draw_centered_text(screen, "Gebruik ← / → en ENTER om te selecteren", "small", HEIGHT // 8 + 50)

        cols = min(3, len(LEVELS))
        rows = (len(LEVELS) + cols - 1) // cols
        cell_w = 170
        cell_h = 120
        gap_x = 30
        gap_y = 30
        grid_width = cols * cell_w + (cols - 1) * gap_x
        grid_height = rows * cell_h + (rows - 1) * gap_y
        start_x = (WIDTH - grid_width) // 2
        start_y = HEIGHT // 2 - grid_height // 2 + 20

        for index in range(len(LEVELS)):
            col = index % cols
            row = index // cols
            x = start_x + col * (cell_w + gap_x)
            y = start_y + row * (cell_h + gap_y)
            rect = pygame.Rect(x, y, cell_w, cell_h)
            unlocked = index <= self.unlocked_level
            selected = index == self.selected_level
            bg = (90, 115, 165) if unlocked else (40, 40, 60)
            border_color = (255, 235, 180) if selected else (220, 220, 255)
            inner = pygame.Rect(x + 6, y + 6, cell_w - 12, cell_h - 12)
            pygame.draw.rect(screen, bg, rect, border_radius=18)
            pygame.draw.rect(screen, (50, 65, 95), inner, border_radius=16)
            pygame.draw.rect(screen, border_color, rect, 4, border_radius=18)

            label = render_text(f"Level {index + 1}", "small", (255, 255, 255))
            screen.blit(label, label.get_rect(center=(x + cell_w // 2, y + 32)))

            status = "Open" if unlocked else "Locked"
            status_color = (170, 255, 185) if unlocked else (180, 180, 180)
            status_text = render_text(status, "small", status_color)
            screen.blit(status_text, status_text.get_rect(center=(x + cell_w // 2, y + 62)))

            info = f"Munten: {len(self.levels_coins(index))}"
            info_text = render_text(info, "small", (205, 205, 225))
            screen.blit(info_text, info_text.get_rect(center=(x + cell_w // 2, y + 92)))

            if selected:
                pygame.draw.rect(screen, (255, 255, 255, 80), rect, 2, border_radius=18)

        unlocked_text = (
            f"Vrijgespeeld tot niveau {self.unlocked_level + 1}"
            if self.unlocked_level < len(LEVELS) - 1
            else "Alle levels vrijgespeeld"
        )
        draw_centered_text(screen, unlocked_text, "small", HEIGHT - 80, (220, 255, 220))

        if self.selected_level > self.unlocked_level:
            draw_centered_text(screen, "Dit level is nog niet vrijgespeeld", "small", HEIGHT - 40, (240, 160, 160))
        else:
            draw_centered_text(screen, "ENTER = spelen | ESC = afsluiten", "small", HEIGHT - 40, (200, 255, 200))

    def draw_level(self):
        for platform in self.level["platforms"]:
            shadow = platform.move(6, 6)
            pygame.draw.rect(screen, (0, 0, 0, 90), shadow, border_radius=12)
            pygame.draw.rect(screen, self.level["platform_color"], platform, border_radius=10)
            pygame.draw.rect(screen, (255, 255, 255), platform, 2, border_radius=10)
        for obstacle in self.obstacles:
            pygame.draw.rect(screen, self.level["obstacle_color"], obstacle, border_radius=8)
            pygame.draw.rect(screen, (255, 255, 255), obstacle, 2, border_radius=8)
        for coin in self.coins:
            pygame.draw.ellipse(screen, (255, 215, 0), coin)
            pygame.draw.ellipse(screen, (255, 255, 160), coin.inflate(-10, -10))
            shine = pygame.Rect(coin.x + 4, coin.y + 4, 8, 8)
            pygame.draw.ellipse(screen, (255, 255, 255), shine)
        self.player.draw(screen)

        draw_centered_text(screen, f"Level {self.level_index + 1} / {len(LEVELS)}", "small", 40)
        draw_centered_text(screen, f"Score: {self.score}", "small", 72)
        draw_centered_text(screen, f"Tijd: {int(self.time_left)}", "small", 104)

    def draw_level_complete_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))
        draw_centered_text(screen, "Level behaald!", "large", HEIGHT // 3, (255, 235, 180))
        draw_centered_text(screen, f"Jouw score: {self.score}", "small", HEIGHT // 3 + 80)
        if self.level_index + 1 < len(LEVELS):
            draw_centered_text(screen, "ENTER = kies volgend level", "small", HEIGHT // 3 + 140)
        else:
            draw_centered_text(screen, "Laatste level voltooid!", "small", HEIGHT // 3 + 140)
            draw_centered_text(screen, "ENTER = eindscherm", "small", HEIGHT // 3 + 180)

    def draw_all_complete_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 20, 35, 220))
        screen.blit(overlay, (0, 0))

        banner = pygame.Surface((700, 300), pygame.SRCALPHA)
        pygame.draw.rect(banner, (25, 40, 70, 230), banner.get_rect(), border_radius=30)
        pygame.draw.rect(banner, (255, 255, 255, 100), banner.get_rect(), 4, border_radius=30)
        screen.blit(banner, ((WIDTH - 700) // 2, HEIGHT // 3 - 30))

        draw_centered_text(screen, "Alle levels behaald!", "large", HEIGHT // 3 + 20, (220, 255, 200))
        draw_centered_text(screen, "Gefeliciteerd, je hebt het spel voltooid!", "small", HEIGHT // 3 + 90)
        draw_centered_text(screen, f"Eindscore: {self.score}", "small", HEIGHT // 3 + 130)
        draw_centered_text(screen, "R = opnieuw spelen  |  ESC = afsluiten", "small", HEIGHT // 3 + 190, (200, 255, 200))

    def draw_level_failed_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((30, 0, 0, 210))
        screen.blit(overlay, (0, 0))
        draw_centered_text(screen, "Level gefaald", "large", HEIGHT // 3, (255, 160, 160))
        draw_centered_text(screen, "Probeer het nogmaals", "small", HEIGHT // 3 + 80)
        draw_centered_text(screen, "ENTER = opnieuw proberen", "small", HEIGHT // 3 + 140)
        draw_centered_text(screen, "ESC = terug naar levels", "small", HEIGHT // 3 + 180)

    def draw_game_over_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 5, 10, 230))
        screen.blit(overlay, (0, 0))
        result_panel = pygame.Surface((560, 260), pygame.SRCALPHA)
        pygame.draw.rect(result_panel, (20, 20, 35, 220), result_panel.get_rect(), border_radius=24)
        pygame.draw.rect(result_panel, (255, 255, 255, 80), result_panel.get_rect(), 3, border_radius=24)
        screen.blit(result_panel, ((WIDTH - 560) // 2, HEIGHT // 3 - 40))

        draw_centered_text(screen, "Game Over", "large", HEIGHT // 3, (255, 220, 180))
        draw_centered_text(screen, f"Jouw score: {self.score}", "small", HEIGHT // 3 + 90)
        draw_centered_text(screen, "R = opnieuw spelen  |  ESC = afsluiten", "small", HEIGHT // 3 + 160)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if self.state == "start" and event.key == pygame.K_RETURN:
            self.state = "level_select"
            self.selected_level = 0
            self.unlocked_level = 0
        elif self.state == "level_select":
            if event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                self.selected_level = min(self.selected_level + 1, len(LEVELS) - 1)
            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                self.selected_level = max(self.selected_level - 1, 0)
            elif event.key == pygame.K_RETURN:
                if self.selected_level <= self.unlocked_level:
                    self.start_selected_level()
            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
        elif self.state == "level_complete":
            if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                if self.level_index + 1 >= len(LEVELS):
                    self.state = "all_complete"
                else:
                    self.state = "level_select"
        elif self.state == "all_complete":
            if event.key == pygame.K_r or event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.reset()
            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
        elif self.state == "level_failed":
            if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.start_selected_level()
            elif event.key == pygame.K_ESCAPE:
                self.state = "level_select"
                self.selected_level = self.level_index
        elif self.state == "playing":
            pass
        elif self.state == "game_over":
            if event.key == pygame.K_r:
                self.reset()
            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()


def main():
    game = Game()
    while True:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            game.handle_event(event)

        game.update(dt)
        game.draw()
        pygame.display.flip()


if __name__ == '__main__':
    main()
