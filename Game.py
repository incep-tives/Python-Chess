# Game.py
# Handles the board state, move history, and turn logic
from LegalMoves import get_legal_moves
from PromotionPopup import PromotionDialog
from PyQt6 import QtWidgets
from Sounds import Sounds

class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        self.board = [
            ['bR', 'bN', 'bB', 'bQ', 'bK', 'bB', 'bN', 'bR'],
            ['bP'] * 8,
            [None] * 8,
            [None] * 8,
            [None] * 8,
            [None] * 8,
            ['wP'] * 8,
            ['wR', 'wN', 'wB', 'wQ', 'wK', 'wB', 'wN', 'wR']
        ]
        self.turn = 'w'
        self.selected = None  # (row, col)
        self.legal_moves = []
        self.move_history = []  # [(from_row, from_col, to_row, to_col, piece, captured)]
        self.last_move = None  # ((from_row, from_col), (to_row, to_col))
        self.en_passant = None  # (row, col) where en passant is possible
        self.castling_rights = {
            'wK': True, 'wQ': True, 'bK': True, 'bQ': True
        }  # King/Queen side castling rights

    def select(self, row, col):
        piece = self.board[row][col]
        if piece and piece[0] == self.turn:
            self.selected = (row, col)
            self.legal_moves = get_legal_moves(self.board, row, col, self)
            return True
        return False

    def move(self, to_row, to_col):
        if self.selected is None:
            return False
        from_row, from_col = self.selected
        piece = self.board[from_row][from_col]
        # Promotion check
        is_pawn = piece[1] == 'P'
        is_white = piece[0] == 'w'
        promotion_row = 0 if is_white else 7
        if is_pawn and to_row == promotion_row:
            Sounds.play('promote')
            if QtWidgets.QApplication.instance() is None:
                app = QtWidgets.QApplication([])
            dialog = PromotionDialog(is_white)
            if dialog.exec() == QtWidgets.QDialog.DialogCode.Accepted:
                promote_to = dialog.selectedPiece()
                if promote_to:
                    self.board[to_row][to_col] = piece[0] + promote_to
                    self.board[from_row][from_col] = None
                    self.move_history.append((from_row, from_col, to_row, to_col, piece, None))
                    self.last_move = ((from_row, from_col), (to_row, to_col))
                    self.selected = None
                    self.legal_moves = []
                    self.en_passant = None
                    self.turn = 'b' if self.turn == 'w' else 'w'
                    return True
            return False
        # En passant
        if piece[1] == 'P' and self.en_passant == (to_row, to_col) and from_col != to_col and self.board[to_row][to_col] is None:
            captured = self.board[from_row][to_col]
            self.board[to_row][to_col] = piece
            self.board[from_row][from_col] = None
            self.board[from_row][to_col] = None
            self.move_history.append((from_row, from_col, to_row, to_col, piece, captured))
            self.last_move = ((from_row, from_col), (to_row, to_col))
            self.selected = None
            self.legal_moves = []
            self.en_passant = None
            self.turn = 'b' if self.turn == 'w' else 'w'
            return True
        # Castling
        if piece[1] == 'K' and abs(to_col - from_col) == 2:
            if to_col == 6:  # King-side
                rook_from, rook_to = (from_row, 7), (from_row, 5)
            else:  # Queen-side
                rook_from, rook_to = (from_row, 0), (from_row, 3)
            self.board[to_row][to_col] = piece
            self.board[from_row][from_col] = None
            rook = self.board[rook_from[0]][rook_from[1]]
            self.board[rook_to[0]][rook_to[1]] = rook
            self.board[rook_from[0]][rook_from[1]] = None
            self.move_history.append((from_row, from_col, to_row, to_col, piece, None))
            self.last_move = ((from_row, from_col), (to_row, to_col))
            self.selected = None
            self.legal_moves = []
            self.en_passant = None
            # Remove castling rights
            if self.turn == 'w':
                self.castling_rights['wK'] = False
                self.castling_rights['wQ'] = False
            else:
                self.castling_rights['bK'] = False
                self.castling_rights['bQ'] = False
            self.turn = 'b' if self.turn == 'w' else 'w'
            return True
        # Normal move
        if (to_row, to_col) not in self.legal_moves:
            return False
        captured = self.board[to_row][to_col]
        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = None
        self.move_history.append((from_row, from_col, to_row, to_col, piece, captured))
        self.last_move = ((from_row, from_col), (to_row, to_col))
        # Set en passant
        if piece[1] == 'P' and abs(to_row - from_row) == 2:
            self.en_passant = ((from_row + to_row) // 2, to_col)
        else:
            self.en_passant = None
        # Remove castling rights if king or rook moves
        if piece[1] == 'K':
            if self.turn == 'w':
                self.castling_rights['wK'] = False
                self.castling_rights['wQ'] = False
            else:
                self.castling_rights['bK'] = False
                self.castling_rights['bQ'] = False
        if piece[1] == 'R':
            if self.turn == 'w':
                if from_row == 7 and from_col == 0:
                    self.castling_rights['wQ'] = False
                if from_row == 7 and from_col == 7:
                    self.castling_rights['wK'] = False
            else:
                if from_row == 0 and from_col == 0:
                    self.castling_rights['bQ'] = False
                if from_row == 0 and from_col == 7:
                    self.castling_rights['bK'] = False
        self.selected = None
        self.legal_moves = []
        self.turn = 'b' if self.turn == 'w' else 'w'
        return True

    def get_board(self):
        return self.board

    def get_legal_moves(self):
        return self.legal_moves

    def get_selected(self):
        return self.selected

    def get_last_move(self):
        return self.last_move
