# entities.py

import pygame
import os
from settings import BLACK


class Entity:
    def __init__(self, name, color, left_pos, right_pos):
        self.name = name
        self.color = color
        self.side = "left"
        self.on_boat = False

        self.left_pos = left_pos
        self.right_pos = right_pos

        self.x, self.y = left_pos
        self.x, self.y = left_pos

        try:
            image_path = fr"D:\gamecros\assets\images\{self.name.lower()}.png"
            print("Loading:", image_path)

            self.image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (50, 50))

        except Exception as e:
                print("Image Error:", self.name, e)
                self.image = None

        except Exception as e:
            print("Image Error:", self.name, e)
            self.image = None

    def draw(self, screen, font):
        if self.image:
            screen.blit(self.image, (self.x - 25, self.y - 25))
        else:
            pygame.draw.circle(screen, self.color, (self.x, self.y), 25)

        text = font.render(self.name, True, BLACK)
        screen.blit(text, (self.x - text.get_width() // 2, self.y + 30))

    def update_position(self, boat):
        if self.on_boat:
            index = boat.passengers.index(self)
            self.x = boat.x + 50 + (index * 60)
            self.y = boat.y + 20
        else:
            if self.side == "left":
                self.x, self.y = self.left_pos
            else:
                self.x, self.y = self.right_pos