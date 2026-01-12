import pygame
from pygame.locals import *
import sys
import glob
import random

pygame.init()

FPS = pygame.time.Clock()
FPS.tick(30)

PIXEL_RES = 8
scale_factor = 4
PIXEL_RES *= scale_factor
         
CELL_GAP = 2
CELL_SIZE = PIXEL_RES + CELL_GAP

GRID_WIDTH = 20
GRID_HEIGHT = 20

GRID_MARGIN_TOP = 2
GRID_MARGIN_BOTTOM = 1
GRID_MARGIN_LEFT = 1
GRID_MARGIN_RIGHT = 1



SCREEN_WIDTH = (GRID_WIDTH + GRID_MARGIN_LEFT + GRID_MARGIN_RIGHT) * CELL_SIZE
SCREEN_HEIGHT = (GRID_HEIGHT + GRID_MARGIN_TOP + GRID_MARGIN_BOTTOM) * CELL_SIZE

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Snake Game")




DELAY = 500


head = pygame.transform.scale(pygame.image.load("assets/snake-head.png").convert_alpha(), (PIXEL_RES, PIXEL_RES))
body_segments = [pygame.transform.scale(pygame.image.load(f).convert_alpha(), (PIXEL_RES, PIXEL_RES)) for f in glob.glob("assets/snake-body-*.png")]
tail = pygame.transform.scale(pygame.image.load("assets/snake-tail.png").convert_alpha(), (PIXEL_RES, PIXEL_RES))
cake = pygame.transform.scale(pygame.image.load("assets/cake-slice.png").convert_alpha(), (PIXEL_RES, PIXEL_RES))

# check cell before moving
# check after .5 seconds

game_area = pygame.Rect(
    GRID_MARGIN_LEFT * CELL_SIZE, 
    GRID_MARGIN_TOP * CELL_SIZE, 
    GRID_WIDTH * CELL_SIZE, 
    GRID_HEIGHT * CELL_SIZE
)
grid_color = (50, 50, 50)

score = 0

def get_cell_coords(row, col):
    x = (GRID_MARGIN_LEFT + col) * CELL_SIZE + CELL_GAP * (col + 1)
    y = (GRID_MARGIN_TOP + row) * CELL_SIZE + CELL_GAP * (row + 1)
    return (x, y)

start_coords = get_cell_coords(10, 3)

class SnakeNode:
    def __init__(self, row, col, direction, next=None):
        self.row = row
        self.col = col
        self.direction = direction
        self.next = None

    def read_data(self):
        return (self.row, self.col, self.direction)

class SnakePlayer:
    def __init__(self, start_row, start_col):
        self.head = SnakeNode(start_row, start_col, (0, 1))
        self.tail = SnakeNode(start_row, start_col - 1, (0, 1))
        self.head.next = self.tail

    
    def move(self, direction):
        new_pos = (self.head.row + direction[0], self.head.col + direction[1])
        return new_pos

class Cake:
    def __init__(self, row, col):
        self.row = row
        self.col = col

    def update_position(self, pos):
        self.row, self.col = pos


class GameState:
    def __init__(self):
        self.spawn_positions = {(row, col): True for row in range(GRID_HEIGHT) for col in range(GRID_WIDTH)}
        self.snake = SnakePlayer(2, 3)
        self.cake = Cake()

    def spawn_cake(self, pos=None):
        new_pos = random.randint()
        new_pos = (random.randint(0, GRID_HEIGHT - 1), random.randint(0, GRID_HEIGHT - 1))
        self.cake.update_position(new_pos)

    def hit_wall(self, position):
        row, col = position
        return row < 0 or row >= GRID_HEIGHT or col < 0 or col >= GRID_WIDTH
    
    def hit_cake(self, pos):
        pass

    def hit_self(self, pos):
        pass



while True:
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
    pygame.draw.rect(screen, grid_color, game_area)
    screen.blit(cake, get_cell_coords(2, 2))
    screen.blit(head, start_coords)
    screen.blit(head, get_cell_coords(0, 1))
    screen.blit(head, get_cell_coords(0, 2))
    screen.blit(body_segments[0], get_cell_coords(1, 3))
    screen.blit(head, get_cell_coords(2, 3))
    screen.blit(head, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
    
    # for i in range(len(body_segments)):
    #     segment = body_segments[i]
    #     screen.blit(segment, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - CELL_SIZE * (i + 1)))
    #screen.blit(tail, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - CELL_SIZE * (len(body_segments) + 1)))
    #screen.blit(cake, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + CELL_SIZE * 2 ))
    pygame.display.update()