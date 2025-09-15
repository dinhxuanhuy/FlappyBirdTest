import pygame
import components
win_height = 720
win_width = 550
ground_level = 500
window = pygame.display.set_mode((win_width, win_height))
ground = components.Ground(win_width)
pipes = []