import pygame
import sys

pygame.init()

WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Zombie Evacuation River Crossing")

clock = pygame.time.Clock()
FONT = pygame.font.SysFont("arial", 24)
BIG_FONT = pygame.font.SysFont("arial", 44)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (80, 180, 80)
BLUE = (50, 150, 220)
BROWN = (130, 80, 40)
RED = (220, 60, 60)
YELLOW = (240, 220, 80)
PURPLE = (180, 120, 220)
ORANGE = (255, 160, 60)

LEFT_X = 180
RIGHT_X = 820
BOAT_LEFT_X = 360
BOAT_RIGHT_X = 560
BOAT_Y = 390


class Entity:
    def __init__(self, name, color, left_pos, right_pos):
        self.name = name
        self.color = color
        self.side = "left"
        self.on_boat = False
        self.left_pos = left_pos
        self.right_pos = right_pos
        self.x, self.y = left_pos

    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x, self.y), 25)
        pygame.draw.circle(screen, BLACK, (self.x, self.y), 25, 2)

        text = FONT.render(self.name, True, BLACK)
        screen.blit(text, (self.x - text.get_width() // 2, self.y + 30))

    def update_position(self, boat):
        if self.on_boat:
            index = boat.passengers.index(self)
            self.x = boat.x + 50 + (index * 60)
            self.y = boat.y + 20
        else:
            self.x, self.y = self.left_pos if self.side == "left" else self.right_pos


class Boat:
    def __init__(self):
        self.side = "left"
        self.x = BOAT_LEFT_X
        self.y = BOAT_Y
        self.passengers = []
        self.moving = False
        self.target_x = BOAT_LEFT_X

    def draw(self):
        pygame.draw.rect(screen, BROWN, (self.x, self.y, 160, 60), border_radius=15)
        pygame.draw.rect(screen, BLACK, (self.x, self.y, 160, 60), 2, border_radius=15)

        text = FONT.render("BOAT", True, WHITE)
        screen.blit(text, (self.x + 50, self.y + 65))

    def move(self):
        if len(self.passengers) == 0 or self.moving:
            return

        self.moving = True
        self.target_x = BOAT_RIGHT_X if self.side == "left" else BOAT_LEFT_X

    def update(self):
        if self.moving:
            speed = 4

            if self.x < self.target_x:
                self.x += speed
            elif self.x > self.target_x:
                self.x -= speed

            if abs(self.x - self.target_x) <= speed:
                self.x = self.target_x
                self.moving = False
                self.side = "right" if self.side == "left" else "left"

                for entity in self.passengers:
                    entity.side = self.side

    def toggle_passenger(self, entity):
        if self.moving:
            return

        if entity.on_boat:
            entity.on_boat = False
            self.passengers.remove(entity)
        else:
            if entity.side == self.side and len(self.passengers) < 2:
                entity.on_boat = True
                self.passengers.append(entity)


class GameManager:
    def __init__(self):
        self.level = 1
        self.game_state = "menu"
        self.message = ""
        self.menu_index = 0
        self.menu_options = ["START GAME", "INSTRUCTIONS", "EXIT"]
        self.start_level()
        self.game_state = "menu"

    def start_level(self):
        self.boat = Boat()
        self.entities = []
        self.game_state = "playing"
        self.message = ""

        if self.level == 1:
            names = [
                ("Soldier", GREEN),
                ("Child", YELLOW),
                ("Zombie", RED),
            ]
            self.time_limit = 60

        elif self.level == 2:
            names = [
                ("Soldier", GREEN),
                ("Doctor", WHITE),
                ("Child", YELLOW),
                ("Zombie", RED),
            ]
            self.time_limit = 75

        else:
            names = [
                ("Soldier", GREEN),
                ("Doctor", WHITE),
                ("Child", YELLOW),
                ("Medicine", BLUE),
                ("Zombie", RED),
            ]
            self.time_limit = 90

        for i, (name, color) in enumerate(names):
            left_pos = (LEFT_X, 140 + i * 80)
            right_pos = (RIGHT_X, 140 + i * 80)
            self.entities.append(Entity(name, color, left_pos, right_pos))

        self.start_ticks = pygame.time.get_ticks()

    def get_time_left(self):
        if self.game_state != "playing":
            return self.time_limit - ((pygame.time.get_ticks() - self.start_ticks) // 1000)

        elapsed = (pygame.time.get_ticks() - self.start_ticks) // 1000
        return self.time_limit - elapsed

    def draw_background(self):
        screen.fill(GREEN)

        pygame.draw.rect(screen, BLUE, (420, 0, 160, HEIGHT))
        river_text = BIG_FONT.render("RIVER", True, WHITE)
        screen.blit(river_text, (440, 250))

        left_text = FONT.render("LEFT SIDE", True, BLACK)
        right_text = FONT.render("SAFE ZONE", True, BLACK)
        screen.blit(left_text, (100, 30))
        screen.blit(right_text, (760, 30))

    def draw_ui(self):
        level_text = FONT.render(f"Level: {self.level}/3", True, BLACK)
        time_text = FONT.render(f"Time Left: {self.get_time_left()}s", True, BLACK)
        control_text = FONT.render("1-5 Select | SPACE Move Boat | P Pause | R Restart | ESC Exit", True, BLACK)

        screen.blit(level_text, (20, 520))
        screen.blit(time_text, (20, 550))
        screen.blit(control_text, (300, 550))

    def check_rules(self):
        for side in ["left", "right"]:
            names_on_side = [
                e.name for e in self.entities
                if e.side == side and not e.on_boat
            ]

            if "Zombie" in names_on_side and "Child" in names_on_side and "Soldier" not in names_on_side:
                self.game_state = "lose"
                self.message = "Zombie attacked the Child!"

            if "Zombie" in names_on_side and "Medicine" in names_on_side and "Doctor" not in names_on_side:
                self.game_state = "lose"
                self.message = "Zombie destroyed the Medicine!"

    def check_win(self):
        if all(e.side == "right" for e in self.entities):
            if self.level < 3:
                self.game_state = "level_complete"
                self.message = f"Level {self.level} Complete!"
            else:
                self.game_state = "win"
                self.message = "You Win! All levels completed."

    def update(self):
        if self.game_state == "playing":
            self.boat.update()

            for entity in self.entities:
                entity.update_position(self.boat)

            if self.get_time_left() <= 0:
                self.game_state = "lose"
                self.message = "Time is up!"

            if not self.boat.moving:
                self.check_rules()
                self.check_win()

    def draw(self):

        if self.game_state == "menu":
            self.draw_menu()
            return

        if self.game_state == "instructions":
            self.draw_instructions()
            return

        self.draw_background()
        self.boat.draw()

        for entity in self.entities:
            entity.draw()

        self.draw_ui()

        if self.game_state == "pause":
            self.draw_message("PAUSED", "Press P to Resume")

        elif self.game_state == "level_complete":
            self.draw_message(self.message, "Press ENTER to Continue")

        elif self.game_state == "win":
            self.draw_message(self.message, "Press R to Restart or ESC to Exit")

        elif self.game_state == "lose":
            self.draw_message("GAME OVER", self.message + " Press R to Restart")

    def draw_message(self, title, subtitle):
        box = pygame.Rect(190, 210, 620, 180)
        pygame.draw.rect(screen, WHITE, box)
        pygame.draw.rect(screen, BLACK, box, 3)

        title_text = BIG_FONT.render(title, True, BLACK)
        subtitle_text = FONT.render(subtitle, True, BLACK)

        screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 245))
        screen.blit(subtitle_text, (WIDTH // 2 - subtitle_text.get_width() // 2, 320))

    def handle_key(self, key):

        if self.game_state == "menu":
            if key == pygame.K_UP:
                self.menu_index = (self.menu_index - 1) % len(self.menu_options)

            elif key == pygame.K_DOWN:
                self.menu_index = (self.menu_index + 1) % len(self.menu_options)

            elif key == pygame.K_RETURN:
                selected = self.menu_options[self.menu_index]

                if selected == "START GAME":
                    self.level = 1
                    self.start_level()

                elif selected == "INSTRUCTIONS":
                    self.game_state = "instructions"

                elif selected == "EXIT":
                    pygame.quit()
                    sys.exit()

            return

        if self.game_state == "instructions":
            if key == pygame.K_RETURN:
                self.game_state = "menu"
            return

        if key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()

        if key == pygame.K_r:
            self.level = 1
            self.start_level()
            return

        if self.game_state == "level_complete" and key == pygame.K_RETURN:
            self.level += 1
            self.start_level()
            return

        if key == pygame.K_p:
            if self.game_state == "playing":
                self.game_state = "pause"
            elif self.game_state == "pause":
                self.game_state = "playing"
            return

        if self.game_state != "playing":
            return

        if key == pygame.K_SPACE:
            self.boat.move()

        if pygame.K_1 <= key <= pygame.K_5:
            index = key - pygame.K_1
            if index < len(self.entities):
                self.boat.toggle_passenger(self.entities[index])


    def draw_menu(self):
        screen.fill((30, 30, 30))

        title1 = BIG_FONT.render("ZOMBIE EVACUATION", True, WHITE)
        title2 = FONT.render("River Crossing Puzzle Adventure", True, WHITE)

        screen.blit(title1, (WIDTH // 2 - title1.get_width() // 2, 100))
        screen.blit(title2, (WIDTH // 2 - title2.get_width() // 2, 160))

        for i, option in enumerate(self.menu_options):
            color = YELLOW if i == self.menu_index else WHITE
            text = FONT.render(option, True, color)
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 260 + i * 50))

        help_text = FONT.render("Use UP/DOWN and ENTER", True, WHITE)
        screen.blit(help_text, (WIDTH // 2 - help_text.get_width() // 2, 480))

    def draw_instructions(self):
        screen.fill((30, 30, 30))

        title = BIG_FONT.render("HOW TO PLAY", True, YELLOW)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 60))

        lines = [
            "Move all survivors and items to the Safe Zone.",
            "",
            "Rules:",
            "- Zombie cannot stay with Child without Soldier.",
            "- Zombie cannot stay with Medicine without Doctor.",
            "- Boat can carry only 2 passengers.",
            "",
            "Controls:",
            "1-5 : Select character",
            "SPACE : Move boat",
            "P : Pause",
            "R : Restart",
            "ESC : Exit",
            "",
            "Press ENTER to go back."
        ]

        for i, line in enumerate(lines):
            text = FONT.render(line, True, WHITE)
            screen.blit(text, (220, 130 + i * 28))


game = GameManager()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            game.handle_key(event.key)

    game.update()
    game.draw()

    pygame.display.update()
    clock.tick(60)