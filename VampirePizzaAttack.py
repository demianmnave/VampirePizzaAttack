"""Main game loop for Attack of the Vampire Pizzas."""

from __future__ import annotations

from random import randint

import pygame

pygame.init()

clock = pygame.time.Clock()

# Create window
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 600
WINDOW_RES = (WINDOW_WIDTH, WINDOW_HEIGHT)

# Tile size
WIDTH = 100
HEIGHT = 100

# Colors
WHITE = (255, 255, 255)

SPAWN_RATE = 360
FRAME_RATE = 60

# Counters
STARTING_BUCKS = 15
BUCK_RATE = 120
STARTING_BUCK_BOOSTER = 1

# Win / lose conditions
MAX_BAD_REVIEWS = 3
WIN_TIME = FRAME_RATE * 60 * 3  # 3 minutes

# Speeds
REG_SPEED = 2
SLOW_SPEED = 1

# Create window
GAME_WINDOW = pygame.display.set_mode(WINDOW_RES)
pygame.display.set_caption("Attack of the Vampire Pizzas!")

# Background
background_img = pygame.image.load("gameassets/restaurant.jpg")
background_surf = pygame.Surface.convert_alpha(background_img)
BACKGROUND = pygame.transform.scale(background_surf, WINDOW_RES)
GAME_WINDOW.blit(BACKGROUND, (0, 0))

# Setting up images
# Enemy
pizza_img = pygame.image.load("gameassets/vampire.png")
pizza_surf = pygame.Surface.convert_alpha(pizza_img)
VAMPIRE_PIZZA = pygame.transform.scale(pizza_surf, (WIDTH, HEIGHT))

# Trap images
garlic_img = pygame.image.load("gameassets/garlic.png")
garlic_surf = pygame.Surface.convert_alpha(garlic_img)
GARLIC = pygame.transform.scale(garlic_surf, (WIDTH, HEIGHT))

cutter_img = pygame.image.load("gameassets/pizzacutter.png")
cutter_surf = pygame.Surface.convert_alpha(cutter_img)
CUTTER = pygame.transform.scale(cutter_surf, (WIDTH, HEIGHT))

pepperoni_img = pygame.image.load("gameassets/pepperoni.png")
pepperoni_surf = pygame.Surface.convert_alpha(pepperoni_img)
PEPPERONI = pygame.transform.scale(pepperoni_surf, (WIDTH, HEIGHT))


class VampireSprite(pygame.sprite.Sprite):
    def __init__(self) -> None:
        super().__init__()
        self.speed = REG_SPEED
        self.lane = randint(0, 4)
        all_vampires.add(self)
        self.image = VAMPIRE_PIZZA.copy()
        y = 50 + self.lane * 100
        self.rect = self.image.get_rect(center=(1100, y))
        self.health = 100

    def update(self, game_window: pygame.surface.Surface, counters: "Counters") -> None:
        # Erase last image
        game_window.blit(BACKGROUND, (self.rect.x, self.rect.y), self.rect)
        # Change location
        self.rect.x -= self.speed
        # Draw image to new location
        if self.health <= 0 or self.rect.x <= 100:
            self.kill()
            if self.rect.x <= 100:
                counters.bad_reviews += 1
        else:
            game_window.blit(self.image, (self.rect.x, self.rect.y))

    def attack(self, tile: "BackgroundTile") -> None:
        if tile.trap == SLOW:
            self.speed = SLOW_SPEED
        elif tile.trap == DAMAGE:
            self.health -= 1


class BackgroundTile(pygame.sprite.Sprite):
    def __init__(self, rect: pygame.Rect) -> None:
        super().__init__()
        self.trap: Trap | None = None
        self.rect = rect


class PlayTile(BackgroundTile):
    def set_trap(self, trap: "Trap | None", counters: "Counters") -> None:
        if bool(trap) and not bool(self.trap):
            counters.pizza_bucks -= trap.cost
            self.trap = trap
            if trap == EARN:
                counters.buck_booster += 1
        return None

    def draw_trap(self, game_window: pygame.surface.Surface, trap_applicator: "TrapApplicator") -> None:
        if bool(self.trap):
            game_window.blit(self.trap.trap_img, (self.rect.x, self.rect.y))


class ButtonTile(BackgroundTile):
    """Tile a player clicks on to select a trap to build."""

    def set_trap(self, trap: "Trap | None", counters: "Counters") -> "Trap | None":
        if counters.pizza_bucks >= self.trap.cost:
            return self.trap
        return None

    def draw_trap(self, game_window: pygame.surface.Surface, trap_applicator: "TrapApplicator") -> None:
        if bool(trap_applicator.selected) and trap_applicator.selected == self.trap:
            pygame.draw.rect(game_window, (238, 190, 47), (self.rect.x, self.rect.y, WIDTH, HEIGHT), 5)


class InactiveTile(BackgroundTile):
    """Tiles that are not playable and cannot have traps."""

    def set_trap(self, trap: "Trap | None", counters: "Counters") -> None:
        return None

    def draw_trap(self, game_window: pygame.surface.Surface, trap_applicator: "TrapApplicator") -> None:
        return None


class Counters:
    def __init__(self, pizza_bucks: int, buck_rate: int, buck_booster: int, timer: int) -> None:
        self.loop_count = 0
        self.display_font = pygame.font.Font("gameassets/pizza_font.ttf", 25)
        self.pizza_bucks = pizza_bucks
        self.buck_rate = buck_rate
        self.buck_booster = buck_booster
        self.bucks_rect: pygame.Rect | None = None
        self.timer = timer
        self.timer_rect: pygame.Rect | None = None
        self.bad_reviews = 0
        self.bad_rev_rect: pygame.Rect | None = None

    def increment_bucks(self) -> None:
        if self.loop_count % self.buck_rate == 0:
            self.pizza_bucks += self.buck_booster

    def draw_bucks(self, game_window: pygame.surface.Surface) -> None:
        if bool(self.bucks_rect):
            game_window.blit(BACKGROUND, (self.bucks_rect.x, self.bucks_rect.y), self.bucks_rect)
        bucks_surf = self.display_font.render(str(self.pizza_bucks), True, WHITE)
        self.bucks_rect = bucks_surf.get_rect()
        self.bucks_rect.x = WINDOW_WIDTH - 50
        self.bucks_rect.y = WINDOW_HEIGHT - 50
        game_window.blit(bucks_surf, self.bucks_rect)

    def draw_bad_reviews(self, game_window: pygame.surface.Surface) -> None:
        if bool(self.bad_rev_rect):
            game_window.blit(BACKGROUND, (self.bad_rev_rect.x, self.bad_rev_rect.y), self.bad_rev_rect)
        bad_rev_surf = self.display_font.render(str(self.bad_reviews), True, WHITE)
        self.bad_rev_rect = bad_rev_surf.get_rect()
        self.bad_rev_rect.x = WINDOW_WIDTH - 150
        self.bad_rev_rect.y = WINDOW_HEIGHT - 50
        game_window.blit(bad_rev_surf, self.bad_rev_rect)

    def draw_timer(self, game_window: pygame.surface.Surface) -> None:
        if bool(self.timer_rect):
            game_window.blit(BACKGROUND, (self.timer_rect.x, self.timer_rect.y), self.timer_rect)
        timer_surf = self.display_font.render(str(WIN_TIME - self.loop_count // FRAME_RATE), True, WHITE)
        self.timer_rect = timer_surf.get_rect()
        self.timer_rect.x = WINDOW_WIDTH - 250
        self.timer_rect.y = WINDOW_HEIGHT - 50
        game_window.blit(timer_surf, self.timer_rect)

    def update(self, game_window: pygame.surface.Surface) -> None:
        self.loop_count += 1
        self.increment_bucks()
        self.draw_bucks(game_window)
        self.draw_bad_reviews(game_window)
        self.draw_timer(game_window)


class Trap:
    def __init__(self, trap_kind: str, cost: int, trap_img: pygame.surface.Surface) -> None:
        self.trap_kind = trap_kind
        self.cost = cost
        self.trap_img = trap_img


class TrapApplicator:
    def __init__(self) -> None:
        self.selected: Trap | None = None

    def select_trap(self, trap: Trap) -> None:
        if trap.cost <= counters.pizza_bucks:
            self.selected = trap

    def select_tile(self, tile: BackgroundTile, counters: Counters) -> None:
        self.selected = tile.set_trap(self.selected, counters)


# Class instances and groups
all_vampires = pygame.sprite.Group()

counters = Counters(STARTING_BUCKS, BUCK_RATE, STARTING_BUCK_BOOSTER, WIN_TIME)

SLOW = Trap("SLOW", 5, GARLIC)
DAMAGE = Trap("DAMAGE", 3, CUTTER)
EARN = Trap("EARN", 7, PEPPERONI)
trap_applicator = TrapApplicator()

# Loop and draw tiles
tile_grid: list[list[BackgroundTile]] = []
tile_color = WHITE
for row in range(6):
    row_of_tiles: list[BackgroundTile] = []
    tile_grid.append(row_of_tiles)

    for column in range(11):
        tile_rect = pygame.Rect(WIDTH * column, HEIGHT * row, WIDTH, HEIGHT)
        if column <= 1:
            new_tile = InactiveTile(tile_rect)
        elif row == 5:
            if 2 <= column <= 4:
                new_tile = ButtonTile(tile_rect)
                new_tile.trap = [SLOW, DAMAGE, EARN][column - 2]
            else:
                new_tile = InactiveTile(tile_rect)
        else:
            new_tile = PlayTile(tile_rect)

        row_of_tiles.append(new_tile)
        if row == 5 and 2 <= column <= 4:
            BACKGROUND.blit(new_tile.trap.trap_img, (new_tile.rect.x, new_tile.rect.y))

        if column != 0 and row != 5 and column != 1:
            pygame.draw.rect(BACKGROUND, tile_color, (WIDTH * column, HEIGHT * row, WIDTH, HEIGHT), 1)

GAME_WINDOW.blit(BACKGROUND, (0, 0))

# Game loop
game_running = True
program_running = True

while game_running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game_running = False
            program_running = False

        # Event for when a user clicks in a space
        elif event.type == pygame.MOUSEBUTTONDOWN:
            coordinates = pygame.mouse.get_pos()
            x = coordinates[0]
            y = coordinates[1]
            tile_y = y // 100
            tile_x = x // 100
            trap_applicator.select_tile(tile_grid[tile_y][tile_x], counters)

    # Spawn sprites
    if randint(1, SPAWN_RATE) == 1:
        VampireSprite()

    for tile_row in tile_grid:
        for tile in tile_row:
            if bool(tile.trap):
                GAME_WINDOW.blit(BACKGROUND, (tile.rect.x, tile.rect.y), tile.rect)

    # Collision detection
    for vampire in all_vampires:
        tile_row = tile_grid[vampire.rect.y // 100]
        vamp_left_side = vampire.rect.x // 100
        vamp_right_side = (vampire.rect.x + vampire.rect.width) // 100

        left_tile = tile_row[vamp_left_side] if 0 <= vamp_left_side <= 10 else None
        right_tile = tile_row[vamp_right_side] if 0 <= vamp_right_side <= 10 else None

        if bool(left_tile):
            vampire.attack(left_tile)

        if bool(right_tile) and right_tile != left_tile:
            vampire.attack(right_tile)

        # Win/lose conditions
        if counters.bad_reviews >= MAX_BAD_REVIEWS:
            game_running = False
        if counters.loop_count > WIN_TIME:
            game_running = False

    # Update displays
    for vampire in all_vampires:
        vampire.update(GAME_WINDOW, counters)

    for tile_row in tile_grid:
        for tile in tile_row:
            tile.draw_trap(GAME_WINDOW, trap_applicator)

    counters.update(GAME_WINDOW)
    pygame.display.update()

    clock.tick(FRAME_RATE)

end_font = pygame.font.Font("gameassets/pizza_font.ttf", 50)
if program_running:
    if counters.bad_reviews >= MAX_BAD_REVIEWS:
        end_surf = end_font.render("Game Over", True, WHITE)
    else:
        end_surf = end_font.render("You Win!", True, WHITE)
    GAME_WINDOW.blit(end_surf, (350, 200))
    pygame.display.update()

# End of game loop
while program_running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            program_running = False
    clock.tick(FRAME_RATE)

pygame.quit()
