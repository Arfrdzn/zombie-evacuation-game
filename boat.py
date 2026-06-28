# boat.py

import pygame
from settings import BROWN, WHITE, BLACK, BOAT_LEFT_X, BOAT_RIGHT_X, BOAT_Y


class Boat:
    def __init__(self):
        self.side = "left"
        self.x = BOAT_LEFT_X
        self.y = BOAT_Y
        self.passengers = []
        self.moving = False
        self.target_x = BOAT_LEFT_X

    def draw(self, screen, font):
        pygame.draw.rect(screen, BROWN, (self.x, self.y, 160, 60), border_radius=15)
        pygame.draw.rect(screen, BLACK, (self.x, self.y, 160, 60), 2, border_radius=15)

        text = font.render("BOAT", True, WHITE)
        screen.blit(text, (self.x + 50, self.y + 65))

        counter = font.render(f"{len(self.passengers)}/2", True, BLACK)
        screen.blit(counter, (self.x + 60, self.y - 30))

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