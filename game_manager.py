# game_manager.py

import pygame
import sys

from settings import *
from entities import Entity
from boat import Boat


class GameManager:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont("arial", 24)
        self.big_font = pygame.font.SysFont("arial", 44)
        pygame.mixer.init()

        pygame.mixer.music.load("assets/sounds/bg_music.mp3.mp3")
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1)

        self.level = 1
        self.game_state = "menu"
        self.message = ""
        self.total_score = 0


        self.menu_index = 0
        self.menu_options = ["START GAME", "INSTRUCTIONS", "EXIT"]

        self.start_level()
        self.game_state = "menu"

    def start_level(self):
        self.boat = Boat()
        self.entities = []
        self.game_state = "playing"
        self.message = ""
        self.moves = 0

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
        elapsed = (pygame.time.get_ticks() - self.start_ticks) // 1000
        return self.time_limit - elapsed

    def draw_menu(self):
        self.screen.fill(DARK)

        title1 = self.big_font.render("ZOMBIE EVACUATION", True, WHITE)
        title2 = self.font.render("River Crossing Puzzle Adventure", True, WHITE)

        self.screen.blit(title1, (WIDTH // 2 - title1.get_width() // 2, 100))
        self.screen.blit(title2, (WIDTH // 2 - title2.get_width() // 2, 160))

        for i, option in enumerate(self.menu_options):
            color = YELLOW if i == self.menu_index else WHITE
            text = self.font.render(option, True, color)
            self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 260 + i * 50))

        help_text = self.font.render("Use UP/DOWN and ENTER", True, WHITE)
        self.screen.blit(help_text, (WIDTH // 2 - help_text.get_width() // 2, 480))

    def draw_instructions(self):
        self.screen.fill(DARK)

        title = self.big_font.render("HOW TO PLAY", True, YELLOW)
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 60))

        lines = [
            "OBJECTIVE",
            "Transport all survivors and resources",
            "to the Safe Zone before the timer runs out.",
            "",

            "GAME RULES",
            "- The boat can carry a maximum of TWO passengers.",
            "- Zombie cannot stay with the Child",
            "  unless the Soldier is present.",
            "- Zombie cannot stay with the Medicine",
            "  unless the Doctor is present.",
            "- Complete all three levels to win the game.",
            "",

            "CONTROLS",
            "1 - Soldier",
            "2 - Doctor",
            "3 - Child",
            "4 - Medicine",
            "5 - Zombie",
            "",
            "SPACE - Move Boat",
            "P - Pause / Resume",
            "R - Restart Game",
            "ESC - Exit Game",
            "",
            "Press ENTER to return to the Main Menu."
        ]


        for i, line in enumerate(lines):
            text = self.font.render(line, True, WHITE)
            self.screen.blit(text, (120, 120 + i * 25))

    def draw_background(self):
        self.screen.fill(GREEN)

        pygame.draw.rect(self.screen, BLUE, (420, 0, 160, HEIGHT))

        river_text = self.big_font.render("RIVER", True, WHITE)
        self.screen.blit(river_text, (440, 250))

        left_text = self.font.render("LEFT SIDE", True, BLACK)
        right_text = self.font.render("SAFE ZONE", True, BLACK)

        self.screen.blit(left_text, (100, 30))
        self.screen.blit(right_text, (760, 30))

    def draw_ui(self):
        level_text = self.font.render(f"Level: {self.level}/3", True, BLACK)
        time_text = self.font.render(f"Time Left: {self.get_time_left()}s", True, BLACK)
        score_text = self.font.render(f"Score: {self.total_score}", True, BLACK)
        moves_text = self.font.render(f"Moves: {self.moves}", True, BLACK)
        control_text = self.font.render(
            "1-5 Select | SPACE Move Boat | P Pause | R Restart | ESC Exit",
            True,
            BLACK
        )

        self.screen.blit(level_text, (20, 500))
        self.screen.blit(time_text, (20, 530))
        self.screen.blit(score_text, (20, 560))
        self.screen.blit(moves_text, (220, 560))
        self.screen.blit(control_text, (300, 550))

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
            self.total_score += self.get_time_left() * 10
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
        self.boat.draw(self.screen, self.font)

        for entity in self.entities:
            entity.draw(self.screen, self.font)

        self.draw_ui()

        if self.game_state == "pause":
            self.draw_message("PAUSED", "Press P to Resume")

        elif self.game_state == "level_complete":
            self.draw_message(self.message, "Press ENTER to Continue")


        elif self.game_state == "win":

            self.draw_message(

                "MISSION COMPLETE!",

                f"Final Score: {self.total_score} | Moves: {self.moves} | Press R to Restart"

            )

        elif self.game_state == "lose":
            self.draw_message("GAME OVER", self.message + " Press R to Restart")

    def draw_message(self, title, subtitle):
        box = pygame.Rect(190, 210, 620, 180)
        pygame.draw.rect(self.screen, WHITE, box)
        pygame.draw.rect(self.screen, BLACK, box, 3)

        title_text = self.big_font.render(title, True, BLACK)
        subtitle_text = self.font.render(subtitle, True, BLACK)

        self.screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 245))
        self.screen.blit(subtitle_text, (WIDTH // 2 - subtitle_text.get_width() // 2, 320))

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
            if len(self.boat.passengers) > 0 and not self.boat.moving:
                self.moves += 1
            self.boat.move()

        if pygame.K_1 <= key <= pygame.K_5:
            index = key - pygame.K_1
            if index < len(self.entities):
                self.boat.toggle_passenger(self.entities[index])