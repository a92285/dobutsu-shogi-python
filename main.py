import pygame

# 基本參數
pygame.init()
width, height = 400, 580
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("可愛動物將棋")
clock = pygame.time.Clock()

# 盤面長相
rows, cols = 4, 3
cell_Size = 100
board_top_left = (50, 100)

# 持駒區域設置
hand_piece_size = 60  # 棋子大小
hand_piece_spacing = 65  # 棋子間距
player1_hand_pos = (board_top_left[0], board_top_left[1] + rows * cell_Size + 5)
player2_hand_pos = (board_top_left[0], board_top_left[1] - hand_piece_size - 5)

# 顏色 RGB
White = (255, 255, 255)
Black = (0, 0, 0)
Light_Yellow = (255, 255, 200)
Red = (255, 185, 185)
Light_Green = (25, 155, 125)

# 載入字型
try:
    font_large = pygame.font.Font("fonts/NotoSansTC-Medium.ttf", 60)
    font_medium = pygame.font.Font("fonts/NotoSansTC-Light.ttf", 32)
    font_small = pygame.font.Font("fonts/NotoSansTC-Light.ttf", 22)
except:
    font_large = pygame.font.Font(None, 60)
    font_medium = pygame.font.Font(None, 32)
    font_small = pygame.font.Font(None, 22)


# 棋子移動規則
piece_moves = {
    "chick": [(-1, 0)],  # 小雞：只能向前一步
    "elephant": [(-1, -1), (-1, 1), (1, -1), (1, 1)],  # 大象：斜走一步
    "giraffe": [(-1, 0), (1, 0), (0, -1), (0, 1)],  # 長頸鹿：直走一步
    "lion": [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)],  # 獅子：八方向一步
    "rooster": [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, 0)]  # 升級小雞：六方向一步
}

# 雙方持駒字典
hands = {
    1: [],
    2: []
}

# 繪製盤面
def draw_board():
    for row in range(rows):
        for col in range(cols):
            x = board_top_left[0] + col * cell_Size
            y = board_top_left[1] + row * cell_Size
            rect = pygame.Rect(x, y, cell_Size, cell_Size)
            pygame.draw.rect(screen, Light_Yellow, rect)
            pygame.draw.rect(screen, Black, rect, 3)
            if selected_cell == (row, col):
                pygame.draw.rect(screen, Red, rect, 4)

# 繪製持駒棋子
def draw_hand_pieces():
    hand_positions = {
        1: player1_hand_pos,
        2: player2_hand_pos
    }

    for player in [1, 2]:
        hand_count = len(hands[player])
        # 沒有持駒跳過
        if hand_count == 0:
            continue

        # 持駒為 6 時置中處理
        if hand_count == 6:
            total_width = 6 * hand_piece_spacing
            start_x = board_top_left[0] + (cols * cell_Size - total_width) // 2
        else:
            start_x = hand_positions[player][0]

        for i in range(hand_count):
            piece_name = hands[player][i]
            x = start_x + (i * hand_piece_spacing)
            y = hand_positions[player][1]

            if piece_name in pieces:
                image = pygame.transform.scale(pieces[piece_name], (hand_piece_size, hand_piece_size))
                screen.blit(image, (x, y))

            # 被選中的時候加上外框
            if selected_hand_piece == (player, i):
                rect = pygame.Rect(x, y, hand_piece_size, hand_piece_size)
                pygame.draw.rect(screen, Red, rect, 4)


# 載入圖片
piece_sheet = pygame.image.load("image/tokens.png")
piece_size = 100

# 裁切函式
def get_image(col, row):
    rect = pygame.Rect(col * piece_size, row * piece_size, piece_size, piece_size)
    return piece_sheet.subsurface(rect).copy()

# 繪製棋子
def draw_pieces():
    for row in range(rows):
        for col in range(cols):
            piece_name = board[row][col]
            if piece_name:
                x = board_top_left[0] + col * cell_Size
                y = board_top_left[1] + row * cell_Size
                image = pygame.transform.scale(pieces[piece_name], (cell_Size, cell_Size))
                screen.blit(image, (x, y))

# 棋子圖片（1 = 畫面上方、0 = 畫面下方）
pieces = {
    "chick_0": get_image(0, 0),
    "elephant_0": get_image(1, 0),
    "giraffe_0": get_image(2, 0),
    "lion_0": get_image(3, 0),
    "rooster_0": get_image(4, 0),

    "chick_1": get_image(0, 1),
    "elephant_1": get_image(1, 1),
    "giraffe_1": get_image(2, 1),
    "lion_1": get_image(3, 1),
    "rooster_1": get_image(4, 1),
}

# 盤面狀態
board = [
    ["giraffe_1", "lion_1", "elephant_1"],
    [None, "chick_1", None],
    [None, "chick_0", None],
    ["elephant_0", "lion_0", "giraffe_0"]
]

# 玩家 1（下方）先走
current_turn = 1
game_over = False
game_winner = None

# 選中的棋盤格與持駒
selected_cell = None
selected_hand_piece = None

# 滑鼠位置轉為盤面座標
def get_cell_from_pos(pos):
    mx, my = pos
    for row in range(rows):
        for col in range(cols):
            x = board_top_left[0] + col * cell_Size
            y = board_top_left[1] + row * cell_Size
            rect = pygame.Rect(x, y, cell_Size, cell_Size)
            if rect.collidepoint(mx, my):
                return (row, col)
    return None

# 檢查是否點到持駒
def get_hand_piece_from_pos(pos):
    mx, my = pos

    hand_positions = {
        1: player1_hand_pos,
        2: player2_hand_pos
    }

    for player in [1, 2]:
        hand_count = len(hands[player])
        if hand_count == 0:
            continue

        # 計算起始位置
        if hand_count == 6:
            total_width = 6 * hand_piece_spacing
            start_x = board_top_left[0] + (cols * cell_Size - total_width) // 2
        else:
            start_x = hand_positions[player][0]

        for i in range(hand_count):
            x = start_x + (i * hand_piece_spacing)
            y = hand_positions[player][1]
            rect = pygame.Rect(x, y, hand_piece_size, hand_piece_size)
            if rect.collidepoint(mx, my):
                return (player, i)

    return None

# 判斷棋子屬於哪一方
def get_side(piece_name):
    if piece_name.endswith("_0"):
        return 1
    elif piece_name.endswith("_1"):
        return 2
    return None

# 判斷棋子類型
def get_type(name):
    if name:
        return name.split('_')[0]
    return None

# 檢查放置持駒的位置是否合法
def can_drop_piece(piece_type, to_row, to_col, player):
    # 目標位置是否為空
    if board[to_row][to_col] is not None:
        return False

    # 小雞不能放最後一排（因為無法移動）
    if piece_type == "chick":
        if player == 1 and to_row == 0:
            return False
        if player == 2 and to_row == (rows - 1):
            return False

    return True

# 被吃棋子成為持駒
def add_to_hand(piece_name, capturing_player):
    # 先把公雞變回小雞
    base_type = get_type(piece_name)
    if base_type == "rooster":
        base_type = "chick"

    # 轉換成自己的棋子
    new_piece = f"{base_type}_{0 if capturing_player == 1 else 1}"
    hands[capturing_player].append(new_piece)

# 移動合法性判斷
def move_judge(from_row, from_col, to_row, to_col):
    piece_name = board[from_row][from_col]
    if not piece_name:
        return False

    piece_type = get_type(piece_name)
    piece_side = get_side(piece_name)

    # 檢查移動目標是否超出盤面
    if not (0 <= to_row < rows and 0 <= to_col < cols):
        return False

    # 檢查是否符合該棋子移動方向
    if piece_type in piece_moves:
        moves = piece_moves[piece_type]

        for r, c in moves:
            if piece_side == 1:  # 玩家 1
                new_row = from_row + r
                new_col = from_col + c
            else:  # 玩家 2
                new_row = from_row - r
                new_col = from_col - c

            if new_row == to_row and new_col == to_col:
                return True

    return False

# 滑鼠點擊處理
def handle_click(pos):
    global selected_cell, run, current_turn, game_over, game_winner, selected_hand_piece

    # 遊戲結束後不接受棋盤操作
    if game_over:
        return

    clicked_hand = get_hand_piece_from_pos(pos)

    # 優先檢查是否選擇持駒
    if clicked_hand:
        player, piece_index = clicked_hand
        if player == current_turn:
            if selected_hand_piece == clicked_hand:
                selected_hand_piece = None
            else:
                selected_hand_piece = clicked_hand
                selected_cell = None
        return

    # 滑鼠點擊座標轉換成盤面座標
    clicked_cell = get_cell_from_pos(pos)
    if clicked_cell:
        r, c = clicked_cell

        # 處理放置持駒
        if selected_hand_piece:
            player, piece_index = selected_hand_piece
            if player == current_turn:
                if piece_index < len(hands[player]):
                    piece_name = hands[player][piece_index]
                    piece_type = get_type(piece_name)

                    # 檢查可否放置
                    if can_drop_piece(piece_type, r, c, current_turn):
                        # 放到棋盤
                        board[r][c] = piece_name

                        # 從持駒區域移除
                        hands[player].pop(piece_index)

                        # 取消選擇
                        selected_hand_piece = None

                        # 切換回合
                        current_turn = 2 if current_turn == 1 else 1
                    else:
                        selected_hand_piece = None
                return

        # 一般棋盤移動
        if selected_cell:
            # 再點同一格代表取消選取
            if selected_cell == clicked_cell:
                selected_cell = None
            else:
                sel_r, sel_c = selected_cell
                selected_piece = board[sel_r][sel_c]
                clicked_piece = board[r][c]

                # 不能吃己方棋子
                if clicked_piece and get_side(clicked_piece) == get_side(selected_piece):
                    return

                # 檢查移動是否合法
                if move_judge(sel_r, sel_c, r, c):
                    # 如果吃掉敵方棋子則加入持駒
                    if clicked_piece and get_side(clicked_piece) != get_side(selected_piece):
                        add_to_hand(clicked_piece, current_turn)

                    # 移動棋子到新位置
                    board[r][c] = board[sel_r][sel_c]
                    board[sel_r][sel_c] = None
                    selected_cell = None

                    # 小雞走到底線升級為公雞
                    if board[r][c] and get_type(board[r][c]) == "chick":
                        piece_side = get_side(board[r][c])
                        if piece_side == 1 and r == 0:
                            board[r][c] = "rooster_0"
                        elif piece_side == 2 and r == rows - 1:
                            board[r][c] = "rooster_1"

                    # 勝負判斷
                    winner = check_win()
                    if winner:
                        game_winner = winner
                        game_over = True

                    # 切換回合
                    if current_turn == 1:
                        current_turn = 2
                    else:
                        current_turn = 1
                else:
                    selected_cell = None
        else:
            if board[r][c] is not None:
                # 只能選取己方棋子
                if get_side(board[r][c]) == current_turn:
                    selected_cell = (r, c)
                    selected_hand_piece = None

# 檢查指定位置是否會被敵方攻擊
def is_under_attack(row, col, side):
    for r in range(rows):
        for c in range(cols):
            piece = board[r][c]
            if piece and get_side(piece) != side:
                if move_judge(r, c, row, col):
                    return True
    return False

# 勝負判定
def check_win():
    lion_0_alive = False
    lion_1_alive = False
    lion_0_pos = None
    lion_1_pos = None

    # 取得雙方獅子位置
    for row_idx, row in enumerate(board):
        for col_idx, piece in enumerate(row):
            if piece == "lion_0":
                lion_0_alive = True
                lion_0_pos = (row_idx, col_idx)
            if piece == "lion_1":
                lion_1_alive = True
                lion_1_pos = (row_idx, col_idx)

    # 吃掉對方獅子獲勝
    if not lion_0_alive:
        return 2
    if not lion_1_alive:
        return 1

    # 獅子走到底線且不會立即被吃則獲勝
    if lion_0_alive and lion_0_pos[0] == 0:
        if not is_under_attack(lion_0_pos[0], lion_0_pos[1], 1):
            return 1
    if lion_1_alive and lion_1_pos[0] == rows - 1:
        if not is_under_attack(lion_1_pos[0], lion_1_pos[1], 2):
            return 2

    # 未分勝負
    return None

# 重新開始遊戲
def restart_game():
    global board, current_turn, game_over, game_winner, selected_cell, selected_hand_piece, hands

    current_turn = 1
    game_over = False
    game_winner = None
    selected_cell = None
    selected_hand_piece = None

    board = [
        ["giraffe_1", "lion_1", "elephant_1"],
        [None, "chick_1", None],
        [None, "chick_0", None],
        ["elephant_0", "lion_0", "giraffe_0"]
    ]

    hands = {
        1: [],
        2: []
    }

# 繪製勝利與重新開始訊息
def draw_win_message(winner):
    text = font_large.render(f"玩家 {winner} 勝利！", True, Red)
    text_width, text_height = text.get_size()
    x = (width - text_width) // 2 + 10
    y = (height - text_height) // 2 - 10

    restart_text = font_medium.render("按 R 重新開始", True, Red)
    restart_text_width, restart_text_height = restart_text.get_size()
    restart_x = (width - restart_text_width) // 2 + 5
    restart_y = (height - restart_text_height) - 20

    overlay = pygame.Surface((width, height))
    overlay.set_alpha(200)
    overlay.fill(Black)
    screen.blit(overlay, (0, 0))

    screen.blit(text, (x, y))
    screen.blit(restart_text, (restart_x, restart_y))

# 顯示當前玩家提示
def current_player_hint():
    if game_over:
        return

    if current_turn == 1:
        player_text = "當前玩家：下方"
    else:
        player_text = "當前玩家：上方"

    text = font_small.render(player_text, True, Light_Green)
    text_rect = text.get_rect()

    x = width - text_rect.width - 10
    y = 5

    screen.blit(text, (x, y))

# 主迴圈
run = True
while run:
    screen.fill(White)
    draw_board()
    draw_pieces()
    draw_hand_pieces()
    current_player_hint()

    if game_over and game_winner:
        draw_win_message(game_winner)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                handle_click(event.pos)
        if event.type == pygame.KEYDOWN:
            if event.scancode == 21 and game_over:
                restart_game()

    pygame.display.flip()
    clock.tick(60)
pygame.quit()
