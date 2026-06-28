import pygame
import sys

from settings import WIDTH, HEIGHT, FPS
from game_manager import GameManager


def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Zombie Evacuation River Crossing")

    clock = pygame.time.Clock()
    game = GameManager(screen)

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
        clock.tick(FPS)


if __name__ == "__main__":
    main()