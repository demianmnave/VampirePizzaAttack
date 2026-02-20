"""Simple script for drawing a prepared vampire pizza sprite."""

import pygame

pygame.init()

# Create window
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 600
WINDOW_RES = (WINDOW_WIDTH, WINDOW_HEIGHT)

GAME_WINDOW = pygame.display.set_mode(WINDOW_RES)
pygame.display.set_caption("Attack of the Vampire Pizzas!")

# Setting up images
pizza_img = pygame.image.load("gameassets/vampire.png")
pizza_surf = pygame.Surface.convert_alpha(pizza_img)
VAMPIRE_PIZZA = pygame.transform.scale(pizza_surf, (100, 100))
GAME_WINDOW.blit(VAMPIRE_PIZZA, (900, 400))

# Pepperoni
pygame.draw.circle(GAME_WINDOW, (255, 0, 0), (925, 425), 25, 0)

# Brown rectangles
pygame.draw.rect(GAME_WINDOW, (160, 82, 45), (895, 395, 110, 110), 5)
pygame.draw.rect(GAME_WINDOW, (160, 82, 45), (895, 295, 110, 110), 0)

# Game loop
game_running = True

while game_running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game_running = False
    pygame.display.update()

pygame.quit()
