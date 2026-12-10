from tkinter import *


def possible_moves(row: int, col: int) -> list:
    """
    Поиск свободных клеток, доступных для хода конём
    :param row: номер текущей строки
    :param col: номер текущего столбца
    :return: список координат доступных клеток
    :rtype: list
    """
    moves = []
    for dr, dc in [(1, 2), (2, 1), (-1, 2), (-2, 1),
                   (1, -2), (2, -1), (-1, -2), (-2, -1)]:
        r = row + dr
        c = col + dc
        if 0 <= r < 10 and 0 <= c < 10 and board[r][c] == 0:
            moves.append((r, c))
    return moves


def find_pair(row: int, col: int, pairs: dict, visited: set) -> bool:
    """
    Поиск пары клеток с возможным перераспределением прежних пар
    :param row: номер строки свободной клетки
    :param col: номер столбца свободной клетки
    :param pairs: словарь уже найденных пар
    :param visited: множество проверенных клеток за текущий поиск
    :return: True, если удалось добавить пару, иначе False
    :rtype: bool
    """
    for cell in possible_moves(row, col):
        if cell in visited:
            continue
        visited.add(cell)
        if cell not in pairs:
            pairs[cell] = (row, col)
            return True
        old_row, old_col = pairs[cell]
        if find_pair(old_row, old_col, pairs, visited):
            pairs[cell] = (row, col)
            return True
    return False


def matching_size() -> int:
    """
    Нахождение максимального количества непересекающихся пар свободных клеток
    :return: количество пар клеток, соединённых ходом коня
    :rtype: int
    """
    pairs = {}
    for row in range(10):
        for col in range(10):
            if (row + col) % 2 == 0 and board[row][col] == 0:
                find_pair(row, col, pairs, set())
    return len(pairs)


def best_move(moves: list) -> tuple:
    """
    Выбор хода компьютера с учётом всех ответов игрока и исходов игры
    :param moves: непустой список допустимых ходов компьютера
    :return: координаты выбранной клетки
    :rtype: tuple
    """
    best = moves[0]
    best_score = (9, 9)
    for row, col in moves:
        board[row][col] = -1
        replies = possible_moves(row, col)
        before = matching_size()
        losing_replies = 0
        for r, c in replies:
            board[r][c] = -1
            after = matching_size()
            board[r][c] = 0
            # Если число пар не уменьшилось, игрок может победить.
            if before == after:
                losing_replies += 1
        board[row][col] = 0
        # Сначала избегаем проигрышных ответов, затем ограничиваем выбор игрока.
        score = (losing_replies, len(replies))
        if score < best_score:
            best_score = score
            best = (row, col)
    return best


def available_moves() -> list:
    """
    Определение допустимых ходов в текущем состоянии игры
    :return: список координат допустимых клеток
    :rtype: list
    """
    if number == 0:
        return [(0, 0)]
    return possible_moves(last_row, last_col)


def place_number(row: int, col: int) -> None:
    """
    Запись очередного числа в допустимую клетку
    :param row: номер строки
    :param col: номер столбца
    :return: None
    :rtype: None
    """
    global number, last_row, last_col
    number += 1
    board[row][col] = number
    last_row, last_col = row, col


def show_board() -> None:
    """
    Обновление игрового поля и сообщения о ходе или победителе
    :return: None
    :rtype: None
    """
    moves = available_moves()
    for r in range(10):
        for c in range(10):
            value = board[r][c]
            color = '#f0f0f0' if (r + c) % 2 == 0 else '#d7dce2'
            if value != 0:
                color = '#a9cdf5' if value % 2 == 1 else '#f7cb92'
            elif (r, c) in moves:
                color = '#bce6c4'
            cells[r][c]['text'] = str(value) if value != 0 else ''
            cells[r][c]['bg'] = color
    if not moves:
        winner = 'Вы победили!' if number % 2 == 1 else 'Компьютер победил!'
        status['text'] = winner + ' Последнее число: ' + str(number)
    else:
        status['text'] = 'Ваш ход. Поставьте число ' + str(number + 1)


def player_move(row: int, col: int) -> None:
    """
    Проверка хода игрока и выполнение ответного хода компьютера
    :param row: номер выбранной строки
    :param col: номер выбранного столбца
    :return: None
    :rtype: None
    """
    try:
        moves = available_moves()
        if not moves:
            raise ValueError('Игра окончена. Нажмите «Новая игра».')
        if (row, col) not in moves:
            raise ValueError('Выберите свободную зелёную клетку.')
        place_number(row, col)
        moves = available_moves()
        if moves:
            r, c = best_move(moves)
            place_number(r, c)
        error_label['text'] = ''
        show_board()
    except ValueError as error:
        error_label['text'] = str(error)


def new_game() -> None:
    """
    Очистка игрового поля и начало новой партии
    :return: None
    :rtype: None
    """
    global board, number, last_row, last_col
    board = [[0] * 10 for i in range(10)]
    number = 0
    last_row, last_col = 0, 0
    error_label['text'] = ''
    show_board()


root = Tk()
root.title('Ход конём')
Label(root, text='Ход конём', font=('Arial', 20, 'bold')).pack(pady=5)
Label(root, text='Синий — игрок | Оранжевый — компьютер | Зелёный — доступный ход').pack()
status = Label(root, font=('Arial', 12, 'bold'))
status.pack(pady=8)
field = Frame(root)
field.pack(padx=12)
cells = []
for row in range(10):
    line = []
    for col in range(10):
        cell = Button(field, width=4, height=2, font=('Arial', 11),
                      command=lambda r=row, c=col: player_move(r, c))
        cell.grid(row=row, column=col)
        line.append(cell)
    cells.append(line)
error_label = Label(root, fg='red', width=65)
error_label.pack(pady=5)
Button(root, text='Новая игра', command=new_game).pack(pady=6)
new_game()
root.mainloop()
