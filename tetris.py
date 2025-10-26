import pygame
import random
import sys

# 初始化pygame
pygame.init()

# 游戏常量
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SIDEBAR_WIDTH = 200

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)

# 方块形状定义
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 1], [1, 1]],  # O
    [[1, 1, 1], [0, 1, 0]],  # T
    [[1, 1, 1], [1, 0, 0]],  # L
    [[1, 1, 1], [0, 0, 1]],  # J
    [[0, 1, 1], [1, 1, 0]],  # S
    [[1, 1, 0], [0, 1, 1]]   # Z
]

# 方块颜色
SHAPE_COLORS = [CYAN, YELLOW, MAGENTA, ORANGE, BLUE, GREEN, RED]

class Tetris:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Tetris")
        self.clock = pygame.time.Clock()
        # 使用系统默认字体
        self.font = pygame.font.SysFont(None, 36)
        self.small_font = pygame.font.SysFont(None, 24)
        
        self.reset_game()
        
    def reset_game(self):
        self.board = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.next_piece_index = random.randint(0, len(SHAPES) - 1)
        self.next_piece_color = SHAPE_COLORS[self.next_piece_index]
        self.new_piece()
        self.fall_time = 0
        self.fall_speed = 500  # 初始下落速度（毫秒）
        
    def new_piece(self):
        # 使用预先生成的下一个方块
        shape_index = self.next_piece_index
        self.current_piece = {
            'shape': SHAPES[shape_index],
            'color': SHAPE_COLORS[shape_index],
            'x': GRID_WIDTH // 2 - len(SHAPES[shape_index][0]) // 2,
            'y': 0
        }
        
        # 生成下一个方块
        self.next_piece_index = random.randint(0, len(SHAPES) - 1)
        self.next_piece_color = SHAPE_COLORS[self.next_piece_index]
        
        # 检查游戏是否结束
        if self.check_collision():
            self.game_over = True
    
    def rotate_piece(self):
        # 旋转当前方块
        shape = self.current_piece['shape']
        rotated = list(zip(*shape[::-1]))  # 转置并反转行
        rotated = [list(row) for row in rotated]
        
        old_shape = self.current_piece['shape']
        self.current_piece['shape'] = rotated
        
        # 如果旋转后发生碰撞，恢复原来的形状
        if self.check_collision():
            self.current_piece['shape'] = old_shape
    
    def check_collision(self):
        shape = self.current_piece['shape']
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if cell:
                    board_x = self.current_piece['x'] + x
                    board_y = self.current_piece['y'] + y
                    
                    # 检查边界碰撞
                    if (board_x < 0 or board_x >= GRID_WIDTH or 
                        board_y >= GRID_HEIGHT):
                        return True
                    
                    # 检查与其他方块的碰撞
                    if board_y >= 0 and self.board[board_y][board_x]:
                        return True
        return False
    
    def move_piece(self, dx, dy):
        self.current_piece['x'] += dx
        self.current_piece['y'] += dy
        
        if self.check_collision():
            self.current_piece['x'] -= dx
            self.current_piece['y'] -= dy
            
            # 如果是向下移动发生碰撞，则固定方块
            if dy > 0:
                self.lock_piece()
                self.clear_lines()
                self.new_piece()
                return True
        return False
    
    def lock_piece(self):
        shape = self.current_piece['shape']
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if cell:
                    board_x = self.current_piece['x'] + x
                    board_y = self.current_piece['y'] + y
                    if 0 <= board_y < GRID_HEIGHT and 0 <= board_x < GRID_WIDTH:
                        self.board[board_y][board_x] = self.current_piece['color']
    
    def clear_lines(self):
        lines_to_clear = []
        for y in range(GRID_HEIGHT):
            if all(self.board[y]):
                lines_to_clear.append(y)
        
        for line in lines_to_clear:
            del self.board[line]
            self.board.insert(0, [0 for _ in range(GRID_WIDTH)])
        
        # 更新分数
        if lines_to_clear:
            self.lines_cleared += len(lines_to_clear)
            self.score += (1, 2, 5, 10)[min(len(lines_to_clear) - 1, 3)] * 100 * self.level
            
            # 更新等级和下落速度
            self.level = self.lines_cleared // 10 + 1
            self.fall_speed = max(100, 500 - (self.level - 1) * 50)
    
    def draw_board(self):
        # 绘制游戏区域背景
        board_left = (SCREEN_WIDTH - SIDEBAR_WIDTH - GRID_WIDTH * GRID_SIZE) // 2
        board_top = (SCREEN_HEIGHT - GRID_HEIGHT * GRID_SIZE) // 2
        
        # 绘制游戏区域边框
        pygame.draw.rect(self.screen, GRAY,
                        (board_left - 2, board_top - 2,
                         GRID_WIDTH * GRID_SIZE + 4, GRID_HEIGHT * GRID_SIZE + 4), 2)
        
        # 绘制网格线
        grid_color = (50, 50, 50)  # 深灰色网格线
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(self.screen, grid_color,
                           (board_left + x * GRID_SIZE, board_top),
                           (board_left + x * GRID_SIZE, board_top + GRID_HEIGHT * GRID_SIZE),
                           1)
        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(self.screen, grid_color,
                           (board_left, board_top + y * GRID_SIZE),
                           (board_left + GRID_WIDTH * GRID_SIZE, board_top + y * GRID_SIZE),
                           1)
        
        # 绘制已固定的方块
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.board[y][x]:
                    pygame.draw.rect(self.screen, self.board[y][x],
                                   (board_left + x * GRID_SIZE,
                                    board_top + y * GRID_SIZE,
                                    GRID_SIZE - 1, GRID_SIZE - 1))
        
        # 绘制当前下落的方块
        if not self.game_over:
            shape = self.current_piece['shape']
            for y, row in enumerate(shape):
                for x, cell in enumerate(row):
                    if cell:
                        pygame.draw.rect(self.screen, self.current_piece['color'],
                                       (board_left + (self.current_piece['x'] + x) * GRID_SIZE,
                                        board_top + (self.current_piece['y'] + y) * GRID_SIZE,
                                        GRID_SIZE - 1, GRID_SIZE - 1))
    
    def draw_sidebar(self):
        sidebar_left = SCREEN_WIDTH - SIDEBAR_WIDTH + 20
        
        # 绘制分数
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (sidebar_left, 50))
        
        # 绘制等级
        level_text = self.font.render(f"Level: {self.level}", True, WHITE)
        self.screen.blit(level_text, (sidebar_left, 100))
        
        # 绘制消除行数
        lines_text = self.font.render(f"Lines: {self.lines_cleared}", True, WHITE)
        self.screen.blit(lines_text, (sidebar_left, 150))
        
        # 绘制下一个方块预览
        next_text = self.font.render("Next:", True, WHITE)
        self.screen.blit(next_text, (sidebar_left, 200))
        
        # 绘制下一个方块
        if not self.game_over:
            next_shape = SHAPES[self.next_piece_index]
            preview_size = 20  # 预览方块的大小
            preview_left = sidebar_left + 30
            preview_top = 240
            
            # 绘制预览区域背景
            max_width = max(len(row) for row in next_shape) * preview_size
            max_height = len(next_shape) * preview_size
            pygame.draw.rect(self.screen, GRAY,
                           (preview_left - 5, preview_top - 5,
                            max_width + 10, max_height + 10), 1)
            
            # 绘制下一个方块
            for y, row in enumerate(next_shape):
                for x, cell in enumerate(row):
                    if cell:
                        pygame.draw.rect(self.screen, self.next_piece_color,
                                       (preview_left + x * preview_size,
                                        preview_top + y * preview_size,
                                        preview_size - 1, preview_size - 1))
        
        # 绘制控制说明
        controls = [
            "Controls:",
            "Left/Right : Move",
            "Up : Rotate",
            "Down : Speed Down",
            "Space : Hard Drop",
            "R : Restart",
            "ESC : Quit"
        ]
        
        for i, text in enumerate(controls):
            control_text = self.small_font.render(text, True, WHITE)
            self.screen.blit(control_text, (sidebar_left, 350 + i * 30))
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font.render("Game Over!", True, RED)
        score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        restart_text = self.small_font.render("Press R to Restart", True, WHITE)
        
        self.screen.blit(game_over_text, 
                        (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 
                         SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(score_text,
                        (SCREEN_WIDTH // 2 - score_text.get_width() // 2,
                         SCREEN_HEIGHT // 2))
        self.screen.blit(restart_text,
                        (SCREEN_WIDTH // 2 - restart_text.get_width() // 2,
                         SCREEN_HEIGHT // 2 + 50))
    
    def run(self):
        last_fall_time = pygame.time.get_ticks()
        
        while True:
            current_time = pygame.time.get_ticks()
            delta_time = current_time - last_fall_time
            
            # 处理事件
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if self.game_over:
                        if event.key == pygame.K_r:
                            self.reset_game()
                    else:
                        if event.key == pygame.K_LEFT:
                            self.move_piece(-1, 0)
                        elif event.key == pygame.K_RIGHT:
                            self.move_piece(1, 0)
                        elif event.key == pygame.K_DOWN:
                            self.move_piece(0, 1)
                        elif event.key == pygame.K_UP:
                            self.rotate_piece()
                        elif event.key == pygame.K_SPACE:
                            # 硬降落 - 直接落到底部
                            while not self.move_piece(0, 1):
                                pass
                        elif event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            sys.exit()
                        elif event.key == pygame.K_r:
                            self.reset_game()
            
            # 自动下落
            if not self.game_over and delta_time > self.fall_speed:
                self.move_piece(0, 1)
                last_fall_time = current_time
            
            # 绘制
            self.screen.fill(BLACK)
            self.draw_board()
            self.draw_sidebar()
            
            if self.game_over:
                self.draw_game_over()
            
            pygame.display.flip()
            self.clock.tick(60)

if __name__ == "__main__":
    game = Tetris()
    game.run()