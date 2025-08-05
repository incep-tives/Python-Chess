# LegalMoves.py
# Provides functions to calculate legal moves for each piece type on a chess board

def in_bounds(row, col):
    return 0 <= row < 8 and 0 <= col < 8

def get_piece_color(piece):
    if piece is None:
        return None
    return 'w' if piece[0] == 'w' else 'b'

def pawn_moves(board, row, col, color, game=None):
    moves = []
    direction = -1 if color == 'w' else 1
    start_row = 6 if color == 'w' else 1
    # Forward move
    if in_bounds(row + direction, col) and board[row + direction][col] is None:
        moves.append((row + direction, col))
        # Double move from start
        if row == start_row and board[row + 2 * direction][col] is None:
            moves.append((row + 2 * direction, col))
    # Captures
    for dc in [-1, 1]:
        nr, nc = row + direction, col + dc
        if in_bounds(nr, nc):
            # Normal capture
            if board[nr][nc] is not None and get_piece_color(board[nr][nc]) != color:
                moves.append((nr, nc))
            # En passant
            if game and game.en_passant == (nr, nc):
                moves.append((nr, nc))
    return moves

def knight_moves(board, row, col, color):
    moves = []
    for dr, dc in [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]:
        nr, nc = row + dr, col + dc
        if in_bounds(nr, nc) and (board[nr][nc] is None or get_piece_color(board[nr][nc]) != color):
            moves.append((nr, nc))
    return moves

def sliding_moves(board, row, col, color, directions):
    moves = []
    for dr, dc in directions:
        nr, nc = row + dr, col + dc
        while in_bounds(nr, nc):
            if board[nr][nc] is None:
                moves.append((nr, nc))
            elif get_piece_color(board[nr][nc]) != color:
                moves.append((nr, nc))
                break
            else:
                break
            nr += dr
            nc += dc
    return moves

def bishop_moves(board, row, col, color):
    return sliding_moves(board, row, col, color, [(-1,-1),(-1,1),(1,-1),(1,1)])

def rook_moves(board, row, col, color):
    return sliding_moves(board, row, col, color, [(-1,0),(1,0),(0,-1),(0,1)])

def queen_moves(board, row, col, color):
    return bishop_moves(board, row, col, color) + rook_moves(board, row, col, color)

def king_moves(board, row, col, color, game=None):
    moves = []
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            nr, nc = row + dr, col + dc
            if in_bounds(nr, nc) and (board[nr][nc] is None or get_piece_color(board[nr][nc]) != color):
                moves.append((nr, nc))
    # Castling
    if game:
        rights = game.castling_rights
        if color == 'w' and row == 7 and col == 4:
            # King-side
            if rights['wK'] and board[7][5] is None and board[7][6] is None and board[7][7] == 'wR':
                moves.append((7, 6))
            # Queen-side
            if rights['wQ'] and board[7][1] is None and board[7][2] is None and board[7][3] is None and board[7][0] == 'wR':
                moves.append((7, 2))
        if color == 'b' and row == 0 and col == 4:
            # King-side
            if rights['bK'] and board[0][5] is None and board[0][6] is None and board[0][7] == 'bR':
                moves.append((0, 6))
            # Queen-side
            if rights['bQ'] and board[0][1] is None and board[0][2] is None and board[0][3] is None and board[0][0] == 'bR':
                moves.append((0, 2))
    return moves

def is_square_attacked(board, row, col, attacker_color, game=None):
    # Check if (row, col) is attacked by any piece of attacker_color
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece and get_piece_color(piece) == attacker_color:
                moves = get_legal_moves(board, r, c, game, ignore_king_check=True)
                if (row, col) in moves:
                    return True
    return False

def find_king(board, color):
    for r in range(8):
        for c in range(8):
            if board[r][c] == color + 'K':
                return (r, c)
    return None

def filter_legal_moves_king_safety(board, row, col, color, game):
    moves = get_legal_moves(board, row, col, game, ignore_king_check=True)
    legal = []
    for (to_row, to_col) in moves:
        # Simulate move
        piece = board[row][col]
        captured = board[to_row][to_col]
        board[row][col] = None
        board[to_row][to_col] = piece
        king_pos = find_king(board, color)
        if king_pos and not is_square_attacked(board, king_pos[0], king_pos[1], 'b' if color == 'w' else 'w', game):
            legal.append((to_row, to_col))
        board[row][col] = piece
        board[to_row][to_col] = captured
    return legal

def get_legal_moves(board, row, col, game=None, ignore_king_check=False):
    piece = board[row][col]
    if piece is None:
        return []
    color = get_piece_color(piece)
    ptype = piece[1]
    if ptype == 'P':
        moves = pawn_moves(board, row, col, color, game)
    elif ptype == 'N':
        moves = knight_moves(board, row, col, color)
    elif ptype == 'B':
        moves = bishop_moves(board, row, col, color)
    elif ptype == 'R':
        moves = rook_moves(board, row, col, color)
    elif ptype == 'Q':
        moves = queen_moves(board, row, col, color)
    elif ptype == 'K':
        moves = king_moves(board, row, col, color, game)
    else:
        moves = []
    if ignore_king_check:
        return moves
    # Only allow moves that do not leave king in check
    return filter_legal_moves_king_safety(board, row, col, color, game)
