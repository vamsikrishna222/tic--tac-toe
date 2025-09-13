import pygame as pg
from sys import exit
import random

# Pygame initialization
pg.init()

# Sound effect initialization for click
try:
    click_sound = pg.mixer.Sound("click_sound.mp3.mp3")
except FileNotFoundError:
    click_sound = None

# Game variables
width, height = 720, 800
win = pg.display.set_mode((width, height))
pg.display.set_caption("6x6 Tic Tac Toe")
block_size = 80  # Adjust block size for 6x6 grid
is_player_turn = True
someone_won = False
pos = (0, 0)
chance_count = 0
pieces = []
matrix = [['-' for _ in range(6)] for _ in range(6)]
clock = pg.time.Clock()

# Load and resize images
def load_and_resize(image_path, size):
    try:
        image = pg.image.load(image_path).convert_alpha()
        return pg.transform.scale(image, (size, size))
    except FileNotFoundError:
        exit()

board_img = load_and_resize("board_6x6.png.png", 6 * block_size)
cross_img = load_and_resize("cross.png", block_size - 10)
circle_img = load_and_resize("circle.png", block_size - 10)
button_img = load_and_resize("button.png", 150)

# Button rectangle for restart
button_img_rect = button_img.get_rect(center=(360, 750))

# Font and label
font = pg.font.Font(None, 36)
label_info = font.render("Player's turn", True, (255, 255, 255))
label_info_rect = label_info.get_rect(center=(360, 30))

# Check if the position clicked is valid in 6x6 grid
def checkClickedPosition(pos):
    if 60 < pos[0] < 660 and 100 < pos[1] < 580:
        col = (pos[0] - 60) // block_size
        row = (pos[1] - 100) // block_size
        return row, col
    return None

# Check winning conditions for 6x6 grid
def checkCompletion(matrix):
    for i in range(6):
        # Check rows
        if matrix[i].count(matrix[i][0]) == 6 and matrix[i][0] != "-":
            winner = "Player" if matrix[i][0] == "x" else "Computer"
            return f"{winner} wins", ((60, 100 + block_size * i + 50), (660, 100 + block_size * i + 50))
        # Check columns
        if all(matrix[j][i] == matrix[0][i] and matrix[0][i] != "-" for j in range(6)):
            winner = "Player" if matrix[0][i] == "x" else "Computer"
            return f"{winner} wins", ((60 + block_size * i + 50, 100), (60 + block_size * i + 50, 580))

    # Check diagonals
    if all(matrix[i][i] == matrix[0][0] and matrix[0][0] != "-" for i in range(6)):
        winner = "Player" if matrix[0][0] == "x" else "Computer"
        return f"{winner} wins", ((60, 100), (660, 580))
    if all(matrix[i][5 - i] == matrix[0][5] and matrix[0][5] != "-" for i in range(6)):
        winner = "Player" if matrix[0][5] == "x" else "Computer"
        return f"{winner} wins", ((660, 100), (60, 580))

    return "No winner", None

# Function for computer to make a strategic move
def computer_move():
    def find_winning_move(symbol):
        for i in range(6):
            # Check rows
            if matrix[i].count(symbol) == 5 and "-" in matrix[i]:
                return i, matrix[i].index("-")
            # Check columns
            col = [matrix[j][i] for j in range(6)]
            if col.count(symbol) == 5 and "-" in col:
                return col.index("-"), i

        # Check diagonals
        diag1 = [matrix[i][i] for i in range(6)]
        if diag1.count(symbol) == 5 and "-" in diag1:
            idx = diag1.index("-")
            return idx, idx

        diag2 = [matrix[i][5 - i] for i in range(6)]
        if diag2.count(symbol) == 5 and "-" in diag2:
            idx = diag2.index("-")
            return idx, 5 - idx

        return None

    # Try to win
    move = find_winning_move("o")
    if move:
        row, col = move
        pieces.append([circle_img, 60 + col * block_size + 5, 100 + row * block_size + 5])
        matrix[row][col] = "o"
        return

    # Try to block the player
    move = find_winning_move("x")
    if move:
        row, col = move
        pieces.append([circle_img, 60 + col * block_size + 5, 100 + row * block_size + 5])
        matrix[row][col] = "o"
        return

    # Make a random move
    empty_cells = [(i, j) for i in range(6) for j in range(6) if matrix[i][j] == "-"]
    if empty_cells:
        row, col = random.choice(empty_cells)
        pieces.append([circle_img, 60 + col * block_size + 5, 100 + row * block_size + 5])
        matrix[row][col] = "o"

# Restart function
def restart():
    global is_player_turn, someone_won, pos, chance_count, pieces, matrix, label_info
    is_player_turn = True
    someone_won = False
    pos = (0, 0)
    chance_count = 0
    pieces = []
    matrix = [['-' for _ in range(6)] for _ in range(6)]
    label_info = font.render("Player's turn", True, (255, 255, 255))

# Main game loop
while True:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            exit()
        if event.type == pg.MOUSEBUTTONUP and is_player_turn and not someone_won:
            pos = pg.mouse.get_pos()
            result = checkClickedPosition(pos)
            if result:
                row, col = result
                if matrix[row][col] == "-":
                    if click_sound:
                        click_sound.play()
                    pieces.append([cross_img, 60 + col * block_size + 5, 100 + row * block_size + 5])
                    matrix[row][col] = "x"
                    chance_count += 1
                    # Check win condition
                    temp_result, win_line = checkCompletion(matrix)
                    if win_line:
                        label_info = font.render(temp_result, True, (255, 255, 255))
                        someone_won = True
                    elif chance_count == 36:
                        label_info = font.render("It's a draw!", True, (255, 255, 255))
                        someone_won = True
                    else:
                        is_player_turn = False
        if event.type == pg.MOUSEBUTTONDOWN and button_img_rect.collidepoint(pg.mouse.get_pos()):
            restart()

    # Computer's turn
    if not is_player_turn and not someone_won:
        computer_move()
        chance_count += 1
        is_player_turn = True
        # Check win condition
        temp_result, win_line = checkCompletion(matrix)
        if win_line:
            label_info = font.render(temp_result, True, (255, 255, 255))
            someone_won = True
        elif chance_count == 36:
            label_info = font.render("It's a draw!", True, (255, 255, 255))
            someone_won = True

    # Drawing screen elements
    win.fill((18, 18, 18))
    win.blit(board_img, (60, 100))
    win.blit(label_info, label_info_rect)
    for piece in pieces:
        win.blit(piece[0], (piece[1], piece[2]))

    # Draw win line if someone won
    if someone_won and win_line:
        pg.draw.line(win, (255, 0, 0), win_line[0], win_line[1], 5)
        win.blit(button_img, button_img_rect)

    # Draw grid for debugging
    for i in range(6):
        for j in range(6):
            pg.draw.rect(win, (255, 255, 255), (60 + j * block_size, 100 + i * block_size, block_size, block_size), 1)

    # Update display and tick clock
    pg.display.update()
    clock.tick(60) 

