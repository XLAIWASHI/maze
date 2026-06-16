import pygame as pg
import json
import random
import heapq

WIDTH = HEIGHT = CELL_SIZE = 0
SCREEN_WIDTH = SCREEN_HEIGHT = 0
BTN_WIDTH = BTN_HEIGHT = BTN_GAP = 0
MOVE_DELAY = AUTO_STEP_DELAY = 0
DFS_TEXT = ASTAR_TEXT = None
FPS = 0
COLORS = {}
maze = []
start = goal = None
player_pos = None
last_move = 0
isRunning = True
window = None
game_win = False

# 按钮相关
btn_total_width = 0
btn_star_x = 0
btn_astar_rect = None
btn_dfs_rect = None
btn_astar_pressed = None
btn_dfs_pressed = None

# dfs相关
is_dfs_searching = False
is_dfs_finished = False
dfs_path = []
dfs_visited = set()
dfs_head = None
dfs_timer = 0

# astar相关
is_astar_searching = False
is_astar_finished = False
astar_parent = {}
astar_path = []
astar_head = None
astar_timer = 0
open_list = []
close_list = set()
g_score = {}

def init():
    pg.init()

    global WIDTH, HEIGHT, CELL_SIZE
    global SCREEN_WIDTH, SCREEN_HEIGHT
    global BTN_WIDTH, BTN_HEIGHT, BTN_GAP
    global MOVE_DELAY, AUTO_STEP_DELAY
    global DFS_TEXT, ASTAR_TEXT
    global COLORS, FPS
    global window
    global btn_total_width, btn_star_x, btn_astar_rect, btn_dfs_rect
    global maze
    
    # 导入配置表
    with open("data\config.json", "r", encoding="utf_8") as f:
        config = json.load(f)
    
    # 初始化
    WIDTH = config["maze"]["width"]
    HEIGHT = config["maze"]["height"]
    CELL_SIZE = config["maze"]["cell_size"]
    BTN_WIDTH = config["buttons"]["button_width"]
    BTN_HEIGHT = config["buttons"]["button_height"]
    BTN_GAP = config["buttons"]["button_gap"]
    MOVE_DELAY = config["movement"]["move_delay_ms"]
    AUTO_STEP_DELAY = config["movement"]["auto_step_delay_ms"]

    ASTAR_TEXT = config["buttons"]["astar"]["text"]
    DFS_TEXT = config["buttons"]["dfs"]["text"]

    FPS = config["window"]["fps"]

    COLORS = {k: tuple(v) for k, v in config["colors"].items()}
    # 计算窗口尺寸
    SCREEN_WIDTH = WIDTH * CELL_SIZE
    SCREEN_HEIGHT = HEIGHT * CELL_SIZE + config["window"]["height"]

    # 计算按钮
    margin = 20
    btn_total_width = 2 * BTN_WIDTH + BTN_GAP
    btn_star_x = (SCREEN_WIDTH - btn_total_width) // 2
    btn_astar_rect = pg.Rect(btn_star_x, SCREEN_HEIGHT - BTN_HEIGHT - margin, BTN_WIDTH, BTN_HEIGHT)
    btn_dfs_rect = pg.Rect(btn_star_x + BTN_WIDTH + BTN_GAP, SCREEN_HEIGHT - BTN_HEIGHT - margin, BTN_WIDTH, BTN_HEIGHT)
    # 初始化迷宫
    maze = [[1] * WIDTH for _ in range(HEIGHT)]

    # 新建窗口
    window = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pg.display.set_caption("迷宫")

    # 生成迷宫
    generate_maze(WIDTH, HEIGHT)

# 曼哈顿距离
def manhattan_distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

# 开始astar
def start_astar():
    global is_astar_searching, is_astar_finished
    global astar_parent, astar_path, astar_head, astar_timer
    global open_list, close_list, g_score
    is_astar_searching = True
    is_astar_finished = False
    astar_parent = {start: None} # 存储父节点
    astar_path = [] # 最终路径
    g_score = {start: 0} # 最短代价
    astar_head = start # 头节点
    astar_timer = 0  # 计时器
    open_list = [(manhattan_distance(start, goal), 0, start)] # 开启列表
    close_list = set() # 关闭列表
    
# 分布astar
def step_astar():
    global is_astar_searching, is_astar_finished
    global open_list, close_list, astar_head, astar_path, astar_parent, g_score
    if not open_list:
        is_astar_searching = False
        return False
    while open_list:
        f, g, current = heapq.heappop(open_list)
        if current in close_list:
            continue
        close_list.add(current)
        astar_head = current
        if current == goal: # 走到终点 
            path = []
            cur = goal
            while cur is not None:
                path.append(cur)
                cur = astar_parent.get(cur)
            astar_path = path[::-1]
            is_astar_searching = False
            is_astar_finished = True
            return True
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx, ny = current[0] + dx, current[1] + dy
            if 0 <= nx < HEIGHT and 0 <= ny < WIDTH and maze[nx][ny] == 0:
                neighbor = (nx, ny)
                tentative_g = g + 1
                if neighbor not in close_list:
                    if neighbor not in g_score or tentative_g < g_score[neighbor]:
                        g_score[neighbor] = tentative_g
                        f_score = tentative_g + manhattan_distance(current, goal)
                        heapq.heappush(open_list, (f_score, tentative_g, neighbor))
                        astar_parent[neighbor] = current
        break
    return False

def clean_astar():
    global is_astar_searching, is_astar_finished
    global astar_parent, astar_path, astar_head, astar_timer
    global open_list, close_list, g_score
    is_astar_searching = False
    is_astar_finished = False
    astar_parent = {}
    astar_path = []
    g_score = {}
    astar_head = None
    astar_timer = 0
    open_list = []
    close_list = set()

# 开始dfs
def start_dfs():
    global is_dfs_searching, is_dfs_finished
    global dfs_path, dfs_visited, dfs_head, dfs_timer
    is_dfs_searching = True
    is_dfs_finished = False
    dfs_path = [start]
    dfs_visited = set([start])
    dfs_head = start
    dfs_timer = 0

# 分布dfs
def step_dfs():
    global is_dfs_searching, is_dfs_finished
    global dfs_path, dfs_visited, dfs_head
    if dfs_head == goal:
        is_dfs_searching = False
        is_dfs_finished = True
        return True
    neighbors = []
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nx, ny = dfs_head[0] + dx, dfs_head[1] + dy
        if 0 <= nx < HEIGHT and 0 <= ny < WIDTH and maze[nx][ny] == 0:
            if (nx, ny) not in dfs_visited:
                neighbors.append((nx, ny))
    if neighbors:
        nxt = random.choice(neighbors)
        dfs_visited.add(nxt)
        dfs_path.append(nxt)
        dfs_head = nxt
        return False
    else:
        if len(dfs_path) > 1:
            dfs_path.pop()
            dfs_head = dfs_path[-1]
        else:
            is_dfs_searching = False
            return False

def clean_dfs():
    global is_dfs_searching, is_dfs_finished
    global dfs_path, dfs_visited, dfs_head, dfs_timer
    is_dfs_searching = False
    is_dfs_finished = False
    dfs_path = []
    dfs_visited = set()
    dfs_head = None
    dfs_timer = 0

def generate_maze(w, h):
    global maze, player_pos
    global start, goal
    maze = [[1] * w for _ in range(h)]
    start = (1, 1)
    goal = (h - 2, w - 2)
    player_pos = start
    maze[start[0]][start[1]] = 0
    stack = [start]

    while stack:
        x, y = stack[-1]
        neighbors = []
        for dx, dy in [(2, 0), (-2, 0), (0, 2), (0, -2)]:
            nx, ny = x + dx, y + dy
            if 1 <= nx < h - 1 and 1 <= ny < w - 1 and maze[nx][ny] == 1:
                neighbors.append((nx, ny, dx // 2, dy // 2))
        if neighbors:
            nx, ny, mx, my = random.choice(neighbors)
            maze[nx][ny] = 0
            maze[x+mx][y+my] = 0
            stack.append((nx, ny))
        else:
            stack.pop()
    maze[goal[0]][goal[1]] = 0 # 开通终点
    # 必须最后开通，不然会找不到终点

def handle(event):
    global btn_astar_pressed, btn_dfs_pressed
    global isRunning, game_win
    global player_pos
    if game_win:
        if event.type == pg.KEYDOWN:
            game_win = False
            generate_maze(WIDTH, HEIGHT)
            player_pos = start
            clean_astar()
            clean_dfs()

    if event.type == pg.QUIT:
        isRunning = False
    elif event.type == pg.MOUSEBUTTONDOWN:
        if event.button == 1:
            if btn_astar_rect and btn_astar_rect.collidepoint(event.pos):
               btn_astar_pressed = True
               btn_dfs_pressed = False
               clean_dfs()
               start_astar()
            elif btn_dfs_rect and btn_dfs_rect.collidepoint(event.pos):
               btn_astar_pressed = False
               btn_dfs_pressed = True
               clean_astar()
               start_dfs()
               
    elif event.type == pg.MOUSEBUTTONUP:
        if event.button == 1:
            btn_astar_pressed = False
            btn_dfs_pressed = False        

def update(deltaTime):
    global last_move, player_pos
    global dfs_timer, astar_timer
    global game_win
    now = pg.time.get_ticks()

    # 自动解题
    if is_astar_searching:
        if now - astar_timer > AUTO_STEP_DELAY:
            step_astar()
            astar_timer = now
        #return
    if is_dfs_searching:
        if now - dfs_timer > AUTO_STEP_DELAY:
            step_dfs()
            dfs_timer = now
        #return
    
    if game_win:
        return

    # 玩家移动
    keys = pg.key.get_pressed()
    if now - last_move > MOVE_DELAY:
        x, y = player_pos
        moved = False
        if keys[pg.K_w]:
            nx, ny = x - 1, y
        elif keys[pg.K_s]:
            nx, ny = x + 1, y
        elif keys[pg.K_a]:
            nx, ny = x, y - 1
        elif keys[pg.K_d]:
            nx, ny = x, y + 1
        else:
            return
        # 边界判断
        if 0 <= nx < HEIGHT and 0 <= ny < WIDTH and maze[nx][ny] == 0:
            player_pos = (nx, ny)
            moved = True
        if moved:
            last_move = now
            if player_pos == goal:
                game_win = True

def render():
    global btn_astar_rect, btn_dfs_rect
    global ASTAR_TEXT, DFS_TEXT
    # 清屏
    window.fill((0, 0, 0))
    # 绘制地图
    for y in range(HEIGHT):
        for x in range(WIDTH):
            rect = pg.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if maze[y][x] == 0:
                pg.draw.rect(window, COLORS["white"], rect)
    
    # 绘制起点和终点  坐标是行列
    rect = pg.Rect(start[1] * CELL_SIZE, start[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pg.draw.rect(window, COLORS["blue"], rect)
    rect = pg.Rect(goal[1] * CELL_SIZE, goal[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pg.draw.rect(window, COLORS["red"], rect)

    # 绘制按钮
    normal_color = COLORS["blue"]
    pressed_color = (0, 0, 128)
    if btn_astar_rect and btn_dfs_rect:
        pg.draw.rect(window, pressed_color if btn_astar_pressed else normal_color, btn_astar_rect)
        pg.draw.rect(window, pressed_color if btn_dfs_pressed else normal_color, btn_dfs_rect)
        # 加载字体
        font = pg.font.SysFont('simhei', 24)
        # 渲染文字
        text_astar = font.render(ASTAR_TEXT, True, COLORS["white"])
        text_dfs = font.render(DFS_TEXT, True, COLORS["white"])
        window.blit(text_astar, 
                    (btn_astar_rect.x + btn_astar_rect.width // 2 - text_astar.get_width() // 2,
                     btn_astar_rect.y + btn_astar_rect.height // 2 - text_astar.get_height() // 2))
        window.blit(text_dfs, 
                    (btn_dfs_rect.x + btn_dfs_rect.width // 2 - text_dfs.get_width() // 2,
                     btn_dfs_rect.y + btn_dfs_rect.height // 2 - text_dfs.get_height() // 2))

    # astar解题
    # 路径
    if is_astar_searching and close_list:
        for (px, py) in close_list:
            if (px, py) != start and (px, py) != goal:
                pg.draw.rect(window, COLORS["pink"], (py * CELL_SIZE, px * CELL_SIZE, CELL_SIZE, CELL_SIZE))
    # 头
    if is_astar_searching and astar_head:
        pg.draw.rect(window, COLORS["cyan"], (astar_head[1] * CELL_SIZE, astar_head[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
    # 最终路径
    if is_astar_finished and astar_path:
        for (px, py) in astar_path:
            if (px, py) != start and (px, py) != goal:
                pg.draw.rect(window, COLORS["purple"], (py * CELL_SIZE, px * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # dfs解题
    # 路径
    if is_dfs_searching and dfs_path:
        for (px, py) in dfs_path:
            if (px, py) != start and (px, py) != goal:
                pg.draw.rect(window, COLORS["pink"], (py * CELL_SIZE, px * CELL_SIZE, CELL_SIZE, CELL_SIZE))
    # 头
    if is_dfs_searching and dfs_head:
        pg.draw.rect(window, COLORS["cyan"], (dfs_head[1] * CELL_SIZE, dfs_head[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
    # 最终路径
    if is_dfs_finished and dfs_path:
        for (px, py) in dfs_path:
            if (px, py) != start and (px, py) != goal:
                pg.draw.rect(window, COLORS["purple"], (py * CELL_SIZE, px * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # 渲染玩家
    player_rect = pg.Rect(player_pos[1] * CELL_SIZE, player_pos[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pg.draw.rect(window, COLORS["green"], player_rect)

    # 渲染胜利界面
    if game_win:
        s = pg.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        s.set_alpha(180)
        s.fill((0, 0, 0))
        # 将表面 s 绘制到主窗口 window 的左上角 (0, 0) 位置
        window.blit(s, (0, 0))
        # 加载字体
        font = pg.font.SysFont('simhei', 48)
        # render(文字内容， 抗锯齿， 颜色)
        text = font.render("胜利！按任意键继续", True, (255, 255, 0))
        tw, th = text.get_size()
        window.blit(text, (SCREEN_WIDTH // 2 - tw // 2, SCREEN_HEIGHT // 2 - th // 2))

    # 显示
    pg.display.flip()

def clean():
    pg.quit()

def run():
    global isRunning, FPS
    clock = pg.time.Clock()
    while isRunning:
        deltaTime = clock.tick(FPS) / 1000.0
        for event in pg.event.get():
            handle(event)
        update(deltaTime)
        render()

def main():
    init()
    run()
    clean()

if __name__ == "__main__":
    main()