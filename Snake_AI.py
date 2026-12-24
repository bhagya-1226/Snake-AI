"""
SNAKE AI: PATHFINDING CHALLENGE
Modes: AI (BFS) and Manual (keyboard)


Choose a mode using the on-screen buttons before the snake starts.
F11 = fullscreen, SPACE = pause/resume, R = restart, ESC = quit.
"""

import random
import sys
from collections import deque

import pygame
import textwrap

# ----------------------------- Game settings -----------------------------
COLS, ROWS = 25, 21
FPS = 10

# ----------------------------- Colour palette ----------------------------
# Neon-arcade palette: midnight navy, electric cyan and vivid magenta
BG = (7, 10, 24)
BOARD = (11, 20, 39)
GRID = (24, 44, 68)
PANEL = (15, 25, 47)
PANEL_LINE = (40, 75, 108)
WHITE = (229, 246, 255)
MUTED = (135, 164, 190)
GREEN = (43, 235, 190)
GREEN_DARK = (12, 151, 154)
BLUE = (34, 190, 255)
PURPLE = (174, 108, 255)
YELLOW = (255, 219, 102)
RED = (255, 91, 145)
FOOD = (255, 76, 160)

pygame.init()
pygame.display.set_caption("Snake AI | Pathfinding Challenge")
screen = pygame.display.set_mode((1180, 780), pygame.RESIZABLE)
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("segoeui", 18)
SMALL = pygame.font.SysFont("segoeui", 15)
TINY = pygame.font.SysFont("segoeui", 13)
HEADING = pygame.font.SysFont("segoeui", 29, bold=True)
BIG = pygame.font.SysFont("segoeui", 34, bold=True)

fullscreen = False


def bfs_next_step(snake, food):
    """Find a shortest safe first move from the head to the food using BFS."""
    if food is None:
        return None

    head = snake[0]
    blocked = set(snake[:-1])
    queue = deque([(head, [])])
    visited = {head}
    directions = [(0, -1), (1, 0), (0, 1), (-1, 0)]

    while queue:
        (x, y), path = queue.popleft()
        if (x, y) == food:
            return path[0] if path else None

        for dx, dy in directions:
            nxt = (x + dx, y + dy)
            nx, ny = nxt
            if not (0 <= nx < COLS and 0 <= ny < ROWS):
                continue
            if nxt in blocked or nxt in visited:
                continue
            visited.add(nxt)
            queue.append((nxt, path + [(dx, dy)]))
    return None


def make_food(snake):
    free = [(x, y) for x in range(COLS) for y in range(ROWS)
            if (x, y) not in snake]
    return random.choice(free) if free else None


class SnakeGame:
    def __init__(self):
        self.reset()

    def reset(self):
        cx, cy = COLS // 2, ROWS // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = (1, 0)
        self.pending_direction = self.direction
        self.food = make_food(self.snake)
        self.score = 0
        self.steps = 0
        self.ai_moves = 0
        self.mode = "Not selected"
        self.started = False
        self.paused = False
        self.game_over = False
        self.won = False
        self.status = "Choose AI MODE or MANUAL MODE to begin."
        self.route_note = "Waiting for mode selection"

    def choose_mode(self, mode):
        if self.game_over:
            return
        self.mode = mode
        self.started = True
        self.paused = False
        self.status = ("AI mode active: BFS is searching for food."
                       if mode == "AI" else
                       "Manual mode active: use the arrow keys.")
        self.route_note = "BFS route will appear here" if mode == "AI" else "AI is inactive in Manual mode"

    def set_direction(self, direction):
        if direction != (-self.direction[0], -self.direction[1]):
            self.pending_direction = direction

    def update(self):
        if not self.started or self.paused or self.game_over:
            return

        if self.mode == "AI":
            next_direction = bfs_next_step(self.snake, self.food)
            if next_direction is not None:
                self.pending_direction = next_direction
                self.ai_moves += 1
                self.route_note = "BFS found a route to the food"
            else:
                self.status = "No safe BFS route found. Try restarting."
                self.game_over = True
                return

        self.direction = self.pending_direction
        hx, hy = self.snake[0]
        dx, dy = self.direction
        new_head = (hx + dx, hy + dy)
        eating = new_head == self.food
        body_to_check = self.snake if eating else self.snake[:-1]

        if (not 0 <= new_head[0] < COLS or
                not 0 <= new_head[1] < ROWS or
                new_head in body_to_check):
            self.game_over = True
            self.status = "Collision detected. Press RESTART to play again."
            return

        self.snake.insert(0, new_head)
        self.steps += 1

        if eating:
            self.score += 10
            self.food = make_food(self.snake)
            self.status = "Food collected! Your score increased by 10."
            if self.food is None:
                self.won = True
                self.game_over = True
                self.status = "All food spaces collected. You win!"
        else:
            self.snake.pop()
            if self.mode == "AI":
                self.status = "BFS is guiding the snake towards the food."
            else:
                self.status = "Manual play: use arrow keys to steer."


def draw_text(surface, text, pos, font=FONT, color=WHITE):
    surface.blit(font.render(str(text), True, color), pos)


def draw_button(surface, rect, label, color, active=False, font=SMALL):
    fill = tuple(min(255, c + 25) for c in color) if active else color
    pygame.draw.rect(surface, fill, rect, border_radius=9)
    pygame.draw.rect(surface, (220, 232, 245), rect, 1, border_radius=9)
    txt = font.render(label, True, WHITE)
    surface.blit(txt, txt.get_rect(center=rect.center))


def wrap_words(text, max_chars):
    words = text.split()
    lines, current = [], ""
    for word in words:
        test = (current + " " + word).strip()
        if len(test) > max_chars and current:
            lines.append(current)
            current = word
        else:
            current = test
    if current:
        lines.append(current)
    return lines


def layout_for(size):
    w, h = size
    cell = max(17, min(31, int(min((w * 0.60) / COLS, (h - 115) / ROWS))))
    board_w, board_h = COLS * cell, ROWS * cell
    left_x = max(18, int(w * 0.035))
    board_y = max(60, (h - board_h) // 2 + 18)
    panel_x = left_x + board_w + 28
    panel_w = max(300, w - panel_x - 24)
    return cell, board_w, board_h, left_x, board_y, panel_x, panel_w


def draw_glow(surface, center, radius, color):
    """Soft layered glow used for the food and active UI accents."""
    for extra, alpha in ((10, 22), (6, 35), (3, 55)):
        layer = pygame.Surface((radius * 2 + extra * 2, radius * 2 + extra * 2), pygame.SRCALPHA)
        pygame.draw.circle(layer, (*color, alpha), (layer.get_width() // 2, layer.get_height() // 2), radius + extra)
        surface.blit(layer, (center[0] - layer.get_width() // 2,
                             center[1] - layer.get_height() // 2))


def draw(game, size, buttons_out):
    w, h = size
    screen.fill(BG)
    cell, board_w, board_h, bx, by, px, pw = layout_for(size)

    # Subtle diagonal circuit-like background accents.
    for i in range(0, w, 90):
        pygame.draw.line(screen, (12, 24, 43), (i, 0), (i + 130, h), 1)

    # Header and small arcade status marker.
    draw_text(screen, "NEON SERPENT", (bx, 13), HEADING, BLUE)
    draw_text(screen, "// AI PATHFINDING LAB", (bx + 230, 24), SMALL, PURPLE)
    pygame.draw.circle(screen, GREEN if game.started and not game.paused else MUTED,
                       (w - 34, 28), 6)
    draw_text(screen, "LIVE" if game.started and not game.paused else "STANDBY",
              (w - 100, 19), TINY, MUTED)

    # Board frame with a double neon outline.
    frame = pygame.Rect(bx - 7, by - 7, board_w + 14, board_h + 14)
    pygame.draw.rect(screen, (9, 17, 34), frame, border_radius=13)
    pygame.draw.rect(screen, (30, 105, 135), frame, 2, border_radius=13)
    board_rect = pygame.Rect(bx, by, board_w, board_h)
    pygame.draw.rect(screen, BOARD, board_rect, border_radius=7)

    # Fine grid with brighter coordinate ticks around the board.
    for gx in range(COLS + 1):
        x = bx + gx * cell
        pygame.draw.line(screen, GRID, (x, by), (x, by + board_h), 1)
    for gy in range(ROWS + 1):
        y = by + gy * cell
        pygame.draw.line(screen, GRID, (bx, y), (bx + board_w, y), 1)

    # Food: glowing magenta diamond so it is visually distinct from the snake.
    if game.food is not None:
        fx, fy = game.food
        center = (bx + fx * cell + cell // 2, by + fy * cell + cell // 2)
        pulse = 1 + int((pygame.time.get_ticks() // 180) % 3)
        draw_glow(screen, center, max(4, cell // 4), FOOD)
        points = [(center[0], center[1] - cell // 2 + pulse),
                  (center[0] + cell // 2 - pulse, center[1]),
                  (center[0], center[1] + cell // 2 - pulse),
                  (center[0] - cell // 2 + pulse, center[1])]
        pygame.draw.polygon(screen, FOOD, points)
        pygame.draw.circle(screen, WHITE, center, max(2, cell // 9))

    # Snake body: rounded cyan segments, with a brighter head and eye.
    for i, (sx, sy) in enumerate(game.snake):
        rect = pygame.Rect(bx + sx * cell + 2, by + sy * cell + 2,
                           cell - 4, cell - 4)
        if i == 0:
            pygame.draw.rect(screen, (104, 255, 231), rect, border_radius=max(4, cell // 3))
            pygame.draw.rect(screen, BLUE, rect, 2, border_radius=max(4, cell // 3))
            ex = 3 if game.direction[0] >= 0 else -3
            ey = -3 if game.direction[1] >= 0 else 3
            pygame.draw.circle(screen, (5, 25, 42),
                               (rect.centerx + ex, rect.centery + ey), max(2, cell // 10))
        else:
            shade = max(0, 18 - min(i, 18))
            body_color = (max(0, GREEN[0] - shade), max(0, GREEN[1] - shade),
                          max(0, GREEN[2] - shade))
            pygame.draw.rect(screen, body_color, rect, border_radius=max(3, cell // 4))

    # Right-side dashboard.
    panel_rect = pygame.Rect(px, 10, pw, h - 20)
    pygame.draw.rect(screen, PANEL, panel_rect, border_radius=16)
    pygame.draw.rect(screen, PANEL_LINE, panel_rect, 2, border_radius=16)
    x = px + 17
    inner_w = pw - 34

    draw_text(screen, "MISSION CONTROL", (x, 23), HEADING, WHITE)
    draw_text(screen, "SNAKE AI  /  BFS NAVIGATION", (x, 59), TINY, MUTED)

    # Two compact stat tiles.
    tile_gap = 9
    tile_w = (inner_w - tile_gap) // 2
    score_tile = pygame.Rect(x, 86, tile_w, 66)
    length_tile = pygame.Rect(x + tile_w + tile_gap, 86, tile_w, 66)
    for tile in (score_tile, length_tile):
        pygame.draw.rect(screen, (21, 40, 66), tile, border_radius=10)
        pygame.draw.rect(screen, (40, 88, 122), tile, 1, border_radius=10)
    draw_text(screen, "SCORE", (score_tile.x + 10, score_tile.y + 8), TINY, MUTED)
    draw_text(screen, str(game.score), (score_tile.x + 10, score_tile.y + 27), BIG, YELLOW)
    draw_text(screen, "LENGTH", (length_tile.x + 10, length_tile.y + 8), TINY, MUTED)
    draw_text(screen, str(len(game.snake)), (length_tile.x + 10, length_tile.y + 27), BIG, GREEN)

    draw_text(screen, f"Moves  {game.steps}", (x, 164), SMALL, WHITE)
    mode_color = BLUE if game.mode == "AI" else PURPLE if game.mode == "Manual" else MUTED
    draw_text(screen, f"Selected mode  {game.mode}", (x, 187), SMALL, mode_color)

    # Mode selection is explicit: the game remains at READY until a button is chosen.
    draw_text(screen, "01  SELECT GAME MODE", (x, 222), FONT, WHITE)
    gap = 9
    bw = (inner_w - gap) // 2
    ai_rect = pygame.Rect(x, 253, bw, 42)
    manual_rect = pygame.Rect(x + bw + gap, 253, bw, 42)
    draw_button(screen, ai_rect, "AI  /  BFS", BLUE, game.mode == "AI")
    draw_button(screen, manual_rect, "MANUAL", PURPLE, game.mode == "Manual")
    buttons_out["ai"] = ai_rect
    buttons_out["manual"] = manual_rect

    draw_text(screen, "02  QUICK CONTROLS", (x, 310), FONT, WHITE)
    half = (inner_w - gap) // 2
    pause_rect = pygame.Rect(x, 341, half, 37)
    restart_rect = pygame.Rect(x + half + gap, 341, half, 37)
    draw_button(screen, pause_rect, "PAUSE / PLAY", GREEN_DARK)
    draw_button(screen, restart_rect, "NEW RUN", (66, 83, 112))
    buttons_out["pause"] = pause_rect
    buttons_out["restart"] = restart_rect

    # Short instructions with a clear keyboard guide.
    divider_y = 394
    pygame.draw.line(screen, PANEL_LINE, (x, divider_y), (px + pw - 17, divider_y), 1)
    draw_text(screen, "HOW TO PLAY", (x, divider_y + 10), FONT, WHITE)
    instructions = [
        "Choose AI / BFS for automatic play.",
        "Choose MANUAL to steer with arrow keys.",
        "Collect each pink energy orb: +10 points.",
        "Avoid the walls and your own body.",
        "SPACE pause  |  R restart  |  F11 fullscreen",
    ]
    for i, line in enumerate(instructions):
        draw_text(screen, line, (x, divider_y + 38 + i * 20), TINY, MUTED)

    # Algorithm panel makes the AI component visible during faculty demonstration.
    details_y = divider_y + 150
    pygame.draw.line(screen, PANEL_LINE, (x, details_y), (px + pw - 17, details_y), 1)
    draw_text(screen, "AI TELEMETRY", (x, details_y + 10), FONT, GREEN)
    draw_text(screen, "Algorithm   Breadth-First Search", (x, details_y + 38), TINY, WHITE)
    draw_text(screen, f"AI decisions   {game.ai_moves}", (x, details_y + 59), TINY, WHITE)
    draw_text(screen, game.route_note, (x, details_y + 80), TINY, MUTED)
    draw_text(screen, "BFS checks reachable cells level by level", (x, details_y + 101), TINY, MUTED)
    draw_text(screen, "and chooses a shortest discovered route.", (x, details_y + 120), TINY, MUTED)

    status_y = details_y + 151
    pygame.draw.line(screen, PANEL_LINE, (x, status_y), (px + pw - 17, status_y), 1)
    draw_text(screen, "SYSTEM STATUS", (x, status_y + 9), FONT, YELLOW)
    status_color = GREEN if game.won else RED if game.game_over else WHITE
    for i, line in enumerate(wrap_words(game.status, max(24, int(inner_w / 8)))[:2]):
        draw_text(screen, line, (x, status_y + 36 + i * 19), TINY, status_color)

    # Board overlay for the initial state, pause, win and game-over states.
    if not game.started or game.paused or game.game_over:
        overlay = pygame.Surface((board_w, board_h), pygame.SRCALPHA)
        overlay.fill((3, 8, 20, 190))
        screen.blit(overlay, (bx, by))
        if game.won:
            message, sub = "MISSION COMPLETE", "All available food collected"
        elif game.game_over:
            message, sub = "RUN TERMINATED", "Press NEW RUN to try again"
        elif game.paused:
            message, sub = "SYSTEM PAUSED", "Press PAUSE / PLAY to continue"
        else:
            message, sub = "READY PLAYER", "Select a mode in Mission Control"
        title = BIG.render(message, True, BLUE if not game.game_over else YELLOW)
        subtitle = SMALL.render(sub, True, WHITE)
        screen.blit(title, title.get_rect(center=(bx + board_w // 2, by + board_h // 2 - 15)))
        screen.blit(subtitle, subtitle.get_rect(center=(bx + board_w // 2, by + board_h // 2 + 25)))

    pygame.display.flip()


def main():
    global screen, fullscreen
    game = SnakeGame()
    buttons = {}
    running = True

    while running:
        clock.tick(FPS)
        size = screen.get_size()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.VIDEORESIZE and not fullscreen:
                screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if buttons.get("ai") and buttons["ai"].collidepoint(event.pos):
                    game.choose_mode("AI")
                elif buttons.get("manual") and buttons["manual"].collidepoint(event.pos):
                    game.choose_mode("Manual")
                elif buttons.get("pause") and buttons["pause"].collidepoint(event.pos):
                    if game.started and not game.game_over:
                        game.paused = not game.paused
                        game.status = "Game paused." if game.paused else "Game resumed."
                elif buttons.get("restart") and buttons["restart"].collidepoint(event.pos):
                    game.reset()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((1180, 780), pygame.RESIZABLE)
                elif event.key == pygame.K_r:
                    game.reset()
                elif event.key == pygame.K_SPACE:
                    if game.started and not game.game_over:
                        game.paused = not game.paused
                        game.status = "Game paused." if game.paused else "Game resumed."
                elif event.key == pygame.K_a:
                    game.choose_mode("AI")
                elif event.key == pygame.K_m:
                    game.choose_mode("Manual")
                elif game.mode == "Manual" and game.started and not game.game_over:
                    key_map = {
                        pygame.K_UP: (0, -1),
                        pygame.K_RIGHT: (1, 0),
                        pygame.K_DOWN: (0, 1),
                        pygame.K_LEFT: (-1, 0),
                    }
                    if event.key in key_map:
                        game.set_direction(key_map[event.key])

        game.update()
        draw(game, screen.get_size(), buttons)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
