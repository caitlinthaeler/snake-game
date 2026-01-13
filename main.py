import pygame
from pygame.locals import *
from pygame.math import Vector2
import sys
import glob
import random
from enum import Enum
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

BIG_FONT = pygame.font.SysFont("Arial", 36)
SMALL_FONT = pygame.font.SysFont("Arial", 24)

SCREEN_WIDTH = (GRID_WIDTH + GRID_MARGIN_LEFT + GRID_MARGIN_RIGHT) * CELL_SIZE
SCREEN_HEIGHT = (GRID_HEIGHT + GRID_MARGIN_TOP + GRID_MARGIN_BOTTOM) * CELL_SIZE

SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Snake Game")




DELAY = 500



class GridValue(Enum):
    EMPTY = 0
    SNAKE = 1
    CAKE = 2

class GameStatus(Enum):
    START = 0
    RUNNING = 1
    PAUSED = 2
    GAME_OVER = 3

class Grid:
    def __init__(self, cols: int, rows: int, grid_color: tuple[int, int, int]):
        self.cols = cols
        self.rows = rows
        self.grid_color = grid_color
        self.elements = {(row, col): GridValue.EMPTY for row in range(rows) for col in range(cols)}
        self.game_area = pygame.Rect(
            GRID_MARGIN_LEFT * CELL_SIZE,
            GRID_MARGIN_TOP * CELL_SIZE,
            self.cols * CELL_SIZE,
            self.rows * CELL_SIZE
        )

    # gets top left corner
    @classmethod
    def get_actual_coords(self, col, row) -> Vector2:
        x = (GRID_MARGIN_LEFT + col) * CELL_SIZE + CELL_GAP * (col + 1)
        y = (GRID_MARGIN_TOP + row) * CELL_SIZE + CELL_GAP * (row + 1)
        return Vector2(x, y)
    
    
    def update_grid(self, pos: Vector2, val: GridValue):
        col, row = pos.x, pos.y
        self.elements[(col, row)] = val
    
    def get_valid_spawn_positions(self):
        return [pos for pos in self.elements.keys() if self.elements[pos] == GridValue.EMPTY]

    def draw_grid(self, surface=SCREEN):
        pygame.draw.rect(surface, self.grid_color, self.game_area)

    def clear_grid(self):
        self.elements = {(col, row): GridValue.EMPTY for col in range(self.cols) for row in range(self.rows)}


    

class Pose:
    def __init__(self, grid_pos: Vector2, facing: Vector2):
        self.pos = grid_pos
        self.actual_pos = Grid.get_actual_coords(self.pos.x, self.pos.y)
        self.facing = facing

    def set_pos(self, new_pos: Vector2):
        self.pos = new_pos
        self.actual_pos = Grid.get_actual_coords(self.pos.x, self.pos.y)

    def set_facing(self, new_facing: Vector2):
        self.facing = new_facing

    def get_left(self, magnitude: int=1) -> Vector2:
        return Vector2(self.pos.x - 1, self.pos.y) * magnitude
    
    def get_right(self, magnitude: int=1) -> Vector2:
        return Vector2(self.pos.x + 1, self.pos.y) * magnitude
    
    def get_up(self, magnitude: int=1) -> Vector2:
        return Vector2(self.pos.x, self.pos.y - 1) * magnitude
    
    def get_down(self, magnitude: int=1) -> Vector2:
        return Vector2(self.pos.x, self.pos.y + 1) * magnitude
    
    def get_next_pos(self) -> Vector2:
        return self.pos + Vector2(self.facing)
    
    

class Sprite:
    def __init__(self, image_path: str, pose: Pose):
        self.image = pygame.transform.scale(pygame.image.load(image_path).convert_alpha(), (PIXEL_RES, PIXEL_RES))
        self.pose = pose
        self.rotations = {
            (0, 0): self.image,
            (0, 1): self.image,                             
            (0, -1): pygame.transform.rotate(self.image, 180),
            (1, 0): pygame.transform.rotate(self.image, 90),
            (-1, 0): pygame.transform.rotate(self.image, -90),
        }

    def draw(self, surface=SCREEN):
        # surface is screen
        key = (self.pose.facing.x, self.pose.facing.y)
        rotated_image = self.rotations.get(key, self.rotations[(1, 0)])
        rect = rotated_image.get_rect(center=self.pose.actual_pos.xy)
        surface.blit(rotated_image, rect.topleft)

class SnakeNode:
    def __init__(self, pose: Pose, image_path: str, next=None):
        self.pose = pose
        print(self.pose.facing)
        self.sprite = Sprite(image_path, pose)
        self.next = next

    def get_pose(self) -> tuple[tuple[int, int], tuple[int, int]]:
        # turn vectors into tuples
        return (self.pose.pos.xy, self.pose.facing.xy)
    


class SnakePlayer:
    def __init__(self, start_pose: Pose = None):
        start_pose = start_pose or Pose(Vector2(3, 3), Vector2(1, 0))
        self.head = SnakeNode(start_pose, "assets/snake-head.png")
        self.tail = SnakeNode(Pose(start_pose.get_left(), start_pose.facing), "assets/snake-tail.png")
        self.body_segments = [f for f in glob.glob("assets/snake-body-*.png")] + ["assets/snake-body.png"]
        self.head.next = self.tail
        self.pre_tail = self.head
        self.speed = DELAY

    def face_direction(self, direction: tuple[int, int]):
        self.head.pose.set_facing(Vector2(direction))

    def move(self, grow: bool=False):
        head = self.head

        tail_prev_pos, tail_prev_facing = self.tail.get_pose()
        print('tail prev facing', tail_prev_facing)

        prev_pos, prev_facing = head.get_pose()
        head.pose.set_pos(head.pose.get_next_pos())

        current = head.next
        while current:
            print('moving')
            if grow and current is self.tail:
                break

            tmp_pos, tmp_facing = current.get_pose()
            current.pose.set_pos(Vector2(prev_pos))
            current.pose.set_facing(Vector2(prev_facing))

            prev_pos, prev_facing = tmp_pos, tmp_facing
            current = current.next

        if grow:
            print('trying to grow')
            new_body_segment = random.choice(self.body_segments)
            new_node = SnakeNode(Pose(Vector2(tail_prev_pos), Vector2(tail_prev_facing)), new_body_segment)
            self.pre_tail.next = new_node
            new_node.next = self.tail
            self.pre_tail = new_node



class Cake:
    def __init__(self, image_path: str, pose: Pose):
        self.pose = pose
        self.sprite = Sprite(image_path, pose)

    
class SnakeGame:
    def __init__(self, grid: Grid):
        self.grid = grid
        self.snake = SnakePlayer()
        self.cake = Cake("assets/cake-slice.png", Pose(Vector2(5, 5), Vector2(0, 0)))
        self.score = 0
        self.game_status = GameStatus.START

        current = self.snake.head
        while current:
            self.grid.update_grid(current.pose.pos, GridValue.SNAKE)
            current = current.next


    def reset_game(self):
        self.snake = SnakePlayer()
        self.cake = Cake("assets/cake-slice.png", Pose(Vector2(5, 5), Vector2(0, 0)))
        self.score = 0
        self.grid.clear_grid()
        current = self.snake.head
        while current:
            self.grid.update_grid(current.pose.pos, GridValue.SNAKE)
            current = current.next
        pygame.time.set_timer(pygame.USEREVENT + 1, DELAY)
        self.spawn_cake()

    def set_game_status(self, status: GameStatus):
        self.game_status = status

    def draw_snake(self):
        current = self.snake.head
        while current:
            current.sprite.draw()
            current = current.next

    def draw_cake(self):
        self.cake.sprite.draw()

    def draw_score(self):
        score_ui = BIG_FONT.render(f"Score: {self.score}", True, (255, 255, 255))
        SCREEN.blit(score_ui, (CELL_SIZE, CELL_SIZE, score_ui.get_width(), score_ui.get_height()))
        

    def draw_centered_text(self, text: str, font: pygame.font.Font, surface=SCREEN):
        ui_text = font.render(text, True, (255, 255, 255))
        surface.blit(ui_text, ((SCREEN_WIDTH - ui_text.get_width()) // 2, (SCREEN_HEIGHT - ui_text.get_height()) // 2))
    
    def spawn_cake(self):
        new_pos = Vector2(random.choice(self.grid.get_valid_spawn_positions()))
        self.cake.pose.set_pos(new_pos)
        self.grid.update_grid(self.cake.pose.pos, GridValue.CAKE)

    def hit_wall(self, pos: Vector2):
        return pos.y < 0 or pos.y >= grid.rows or pos.x < 0 or pos.x >= grid.cols
    
    def hit_cake(self, pos: Vector2):
        return grid.elements[(pos.x, pos.y)] == GridValue.CAKE

    def hit_self(self, pos: Vector2):
        # if encountering tail, ignore
        return grid.elements[(pos.x, pos.y)] == GridValue.SNAKE and self.snake.tail.pose.pos != pos

    def update_facing(self, new_orientation: Vector2):
        self.snake.head.pose.set_facing(new_orientation)

    def pause(self):
        while True:
            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == KEYDOWN and event.key == K_SPACE:
                    self.set_game_status(GameStatus.RUNNING)
                    self.play()
                    return
            grid.draw_grid()
            self.draw_cake()
            self.draw_snake()
            self.draw_score()
            self.draw_centered_text("Paused (press SPACE to unpause)", BIG_FONT)
            pygame.display.update()
        

    def game_over(self):
        while True:
            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == KEYDOWN and event.key == K_SPACE:
                    self.reset_game()
                    self.set_game_status(GameStatus.RUNNING)
                    self.play()
                    return
            grid.draw_grid()
            self.draw_cake()
            self.draw_snake()
            self.draw_score()
            self.draw_centered_text("Game Over (press SPACE to restart)", BIG_FONT)
            pygame.display.update()
        

    def start(self):
        while True:
            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == KEYDOWN and event.key == K_SPACE:
                    pygame.time.set_timer(pygame.USEREVENT + 1, DELAY)
                    self.spawn_cake()
                    self.set_game_status(GameStatus.RUNNING)
                    self.play()
                    return
            grid.draw_grid()
            self.draw_snake()
            self.draw_score()
            self.draw_centered_text("Press SPACE to start)", BIG_FONT)
            pygame.display.update()
        
        

    def play(self):
        pygame.time.set_timer(pygame.USEREVENT + 1, self.snake.speed)
        FPS = pygame.time.Clock()
        while self.game_status == GameStatus.RUNNING:
            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == KEYDOWN:
                    if event.key == K_UP:
                        self.snake.face_direction((0, -1))
                    elif event.key == K_DOWN:
                        self.snake.face_direction((0, 1))
                    elif event.key == K_LEFT:
                        self.snake.face_direction((-1, 0))
                    elif event.key == K_RIGHT:
                        self.snake.face_direction((1, 0))
                    elif event.key == K_SPACE:
                        self.set_game_status(GameStatus.PAUSED)
            
                if event.type == pygame.USEREVENT + 1:
                    print('huh')
                    next_pos = self.snake.head.pose.get_next_pos()
                    if self.hit_wall(next_pos) or self.hit_self(next_pos):
                        self.set_game_status(GameStatus.GAME_OVER)
                    elif grid.elements[(next_pos.x, next_pos.y)] == GridValue.CAKE:
                        print('hit cake')
                        self.snake.move(grow=True)
                        self.grid.update_grid(next_pos, GridValue.SNAKE)
                        self.score += 1
                        print('spawning')
                        self.spawn_cake()
                        self.snake.speed = max(250, self.snake.speed - 20)
                        pygame.time.set_timer(pygame.USEREVENT + 1, self.snake.speed)
                        print('finished spawning')
                    
                    else:
                        self.snake.move()
                        self.grid.update_grid(next_pos, GridValue.SNAKE)
                        self.grid.update_grid(self.snake.tail.pose.pos, GridValue.EMPTY)
                else:
                    print('not time')
            # draw
            grid.draw_grid()
            self.draw_cake()
            self.draw_snake()
            self.draw_score()
            pygame.display.update()

        if self.game_status == GameStatus.PAUSED:
            self.pause()
        elif self.game_status == GameStatus.GAME_OVER:
            self.game_over()

grid_color = (50, 50, 50)
     

grid = Grid(
    cols=GRID_WIDTH,
    rows=GRID_HEIGHT,
    grid_color=grid_color
)
game = SnakeGame(grid)
game.start()