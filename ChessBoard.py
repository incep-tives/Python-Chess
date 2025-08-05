from Game import Game
from PyQt6 import QtWidgets, QtGui, QtCore
import io
from PIL import Image
import cairosvg
from Sounds import Sounds

class ChessBoard(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(200, 200)
        self.svg_paths = {
            'wK': 'assets/images/white_king.svg',
            'wQ': 'assets/images/white_queen.svg',
            'wR': 'assets/images/white_rook.svg',
            'wB': 'assets/images/white_bishop.svg',
            'wN': 'assets/images/white_knight.svg',
            'wP': 'assets/images/white_pawn.svg',
            'bK': 'assets/images/black_king.svg',
            'bQ': 'assets/images/black_queen.svg',
            'bR': 'assets/images/black_rook.svg',
            'bB': 'assets/images/black_bishop.svg',
            'bN': 'assets/images/black_knight.svg',
            'bP': 'assets/images/black_pawn.svg',
        }
        for k, path in self.svg_paths.items():
            if not QtCore.QFile.exists(path):
                print(f"[DEBUG] SVG not found: {path}")
            else:
                print(f"[DEBUG] SVG found: {path}")
        self.game = Game()
        self.dragging = False
        self.drag_piece = None
        self.drag_offset = (0, 0)
        self.drag_pos = None
        self.selection_state = "none"
        self.setMouseTracking(True)
        self.flash_red = False
        self.flash_timer = QtCore.QTimer(self)
        self.flash_timer.setSingleShot(True)
        self.flash_timer.timeout.connect(self._clear_flash)

    def svg_to_qpixmap(self, svg_path, size):
        if not hasattr(self, '_pixmap_cache'):
            self._pixmap_cache = {}
        key = (svg_path, int(size))
        if key in self._pixmap_cache:
            return self._pixmap_cache[key]
        png_bytes = cairosvg.svg2png(url=svg_path, output_width=size, output_height=size)
        image = Image.open(io.BytesIO(png_bytes)).convert('RGBA')
        data = image.tobytes('raw', 'RGBA')
        qimage = QtGui.QImage(data, image.width, image.height, QtGui.QImage.Format.Format_RGBA8888)
        pixmap = QtGui.QPixmap.fromImage(qimage)
        self._pixmap_cache[key] = pixmap
        return pixmap

    def sizeHint(self):
        return QtCore.QSize(self.parent().width(), self.parent().height()) if self.parent() else QtCore.QSize(800, 800)

    def square_at_pos(self, pos):
        size = min(self.width(), self.height())
        square_size = size / 8
        x_offset = (self.width() - size) / 2
        y_offset = (self.height() - size) / 2
        x, y = pos.x() - x_offset, pos.y() - y_offset
        if 0 <= x < size and 0 <= y < size:
            return int(y // square_size), int(x // square_size)
        return None, None

    def mousePressEvent(self, event):
        row, col = self.square_at_pos(event.position())
        if row is not None and col is not None:
            board = self.game.get_board()
            piece = board[row][col]
            # If a piece is already selected and user clicks a legal move dot, move there
            if self.game.selected and (row, col) in self.game.get_legal_moves():
                from_row, from_col = self.game.selected
                piece = self.game.get_board()[from_row][from_col]
                target = self.game.get_board()[row][col]
                is_castle = piece[1] == 'K' and abs(col - from_col) == 2
                is_capture = target is not None
                is_pawn_promotion = piece[1] == 'P' and (row == 0 or row == 7)
                if is_castle:
                    Sounds.play('castle')
                elif is_capture and not is_pawn_promotion:
                    Sounds.play('capture')
                elif not is_capture and not is_pawn_promotion:
                    Sounds.play('move')
                self.game.move(row, col)
                self.selection_state = "none"
                self.dragging = False
                self.drag_piece = None
                self.drag_pos = None
                self.update()
                return
            # Deselect if clicking the selected square again (NO SOUND)
            if self.game.selected == (row, col):
                self.selection_state = "armed_for_deselect"
                self.dragging = True
                self.drag_piece = piece
                self.drag_offset = (event.position().x(), event.position().y())
                self.drag_pos = event.position()
                # No sound here
                self.update()
                return
            # Select a piece if it's the player's turn
            if piece and piece[0] == self.game.turn:
                self.game.select(row, col)
                self.selection_state = "selected"
                self.dragging = True
                self.drag_piece = piece
                self.drag_offset = (event.position().x(), event.position().y())
                self.drag_pos = event.position()
                Sounds.play('click')
                self.update()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.dragging:
            # Only update the area where the piece was and is now
            old_pos = self.drag_pos
            self.drag_pos = event.position()
            size = min(self.width(), self.height())
            square_size = size / 8
            update_rects = []
            if old_pos:
                update_rects.append(QtCore.QRectF(
                    old_pos.x() - square_size/2, old_pos.y() - square_size/2, square_size, square_size
                ))
            update_rects.append(QtCore.QRectF(
                self.drag_pos.x() - square_size/2, self.drag_pos.y() - square_size/2, square_size, square_size
            ))
            for rect in update_rects:
                self.update(rect.toRect())
        else:
            super().mouseMoveEvent(event)

    def _clear_flash(self):
        self.flash_red = False
        self.update()

    def mouseReleaseEvent(self, event):
        row, col = self.square_at_pos(event.position())
        moved = False
        if self.dragging and row is not None and col is not None:
            if self.game.selected and (row, col) in self.game.get_legal_moves():
                from_row, from_col = self.game.selected
                piece = self.game.get_board()[from_row][from_col]
                target = self.game.get_board()[row][col]
                is_castle = piece[1] == 'K' and abs(col - from_col) == 2
                is_capture = target is not None
                is_pawn_promotion = piece[1] == 'P' and (row == 0 or row == 7)
                if is_castle:
                    Sounds.play('castle')
                elif is_capture and not is_pawn_promotion:
                    Sounds.play('capture')
                elif not is_capture and not is_pawn_promotion:
                    Sounds.play('move')
                # For promotion, promote sound is played in Game.py
                self.game.move(row, col)
                self.selection_state = "none"
                moved = True
            elif self.selection_state == "armed_for_deselect" and self.game.selected == (row, col):
                Sounds.play('move')
                self.game.selected = None
                self.game.legal_moves = []
                self.selection_state = "none"
            elif self.game.selected == (row, col):
                self.selection_state = "selected"
            else:
                from LegalMoves import find_king, is_square_attacked
                board = self.game.get_board()
                color = 'w' if self.game.turn == 'w' else 'b'
                king_pos = find_king(board, color)
                enemy = 'b' if color == 'w' else 'w'
                if king_pos and is_square_attacked(board, king_pos[0], king_pos[1], enemy):
                    self.flash_red = True
                    self.flash_timer.start(350)
                    Sounds.play('illegal')
                self.game.selected = None
                self.game.legal_moves = []
                self.selection_state = "none"
        self.dragging = False
        self.drag_piece = None
        self.drag_pos = None
        self.update()

    def draw_piece(self, painter, piece, row, col, square_size, x_offset, y_offset):
        if piece in self.svg_paths:
            svg_path = self.svg_paths[piece]
            if not QtCore.QFile.exists(svg_path):
                print(f"[DEBUG] SVG for {piece} not found: {svg_path}")
                return
            try:
                pixmap = self.svg_to_qpixmap(svg_path, int(square_size))
                x = x_offset + col * square_size
                y = y_offset + row * square_size
                painter.setRenderHint(QtGui.QPainter.RenderHint.SmoothPixmapTransform, True)
                painter.drawPixmap(int(x), int(y), int(square_size), int(square_size), pixmap)
            except Exception as e:
                print(f"[DEBUG] Exception rendering SVG for {piece}: {e}")

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QtGui.QPainter.RenderHint.SmoothPixmapTransform, True)
        light_color = QtGui.QColor(240, 217, 181)
        dark_color = QtGui.QColor(181, 136, 99)
        yellow = QtGui.QColor(246, 246, 105, 180)
        gray_dot = QtGui.QColor(80, 80, 80, 180)
        red_flash = QtGui.QColor(255, 0, 0, 120)
        size = min(self.width(), self.height())
        square_size = size / 8
        x_offset = (self.width() - size) / 2
        y_offset = (self.height() - size) / 2
        board = self.game.get_board()
        selected = self.game.get_selected()
        legal_moves = self.game.get_legal_moves()
        last_move = self.game.get_last_move()
        # Check detection
        from LegalMoves import find_king, is_square_attacked
        for color in ['w', 'b']:
            king_pos = find_king(board, color)
            if king_pos:
                enemy = 'b' if color == 'w' else 'w'
                if is_square_attacked(board, king_pos[0], king_pos[1], enemy):
                    # Draw check.svg behind the king using QSvgRenderer for SVG
                    svg_path = 'assets/images/check.svg'
                    if QtCore.QFile.exists(svg_path):
                        from PyQt6 import QtSvg
                        renderer = QtSvg.QSvgRenderer(svg_path)
                        px = x_offset + king_pos[1] * square_size
                        py = y_offset + king_pos[0] * square_size
                        painter.save()
                        renderer.render(painter, QtCore.QRectF(px, py, square_size, square_size))
                        painter.restore()
        # Draw squares
        for row in range(8):
            for col in range(8):
                color = light_color if (row + col) % 2 == 0 else dark_color
                rect = QtCore.QRectF(x_offset + col * square_size, y_offset + row * square_size, square_size, square_size)
                painter.fillRect(rect, color)
                # Highlight last move
                if last_move and ((row, col) == last_move[0] or (row, col) == last_move[1]):
                    painter.fillRect(rect, yellow)
                # Highlight selected
                if selected == (row, col):
                    painter.fillRect(rect, yellow)
        # Flash king's square red if needed
        if self.flash_red:
            from LegalMoves import find_king
            color = 'w' if self.game.turn == 'w' else 'b'
            king_pos = find_king(board, color)
            if king_pos:
                rect = QtCore.QRectF(x_offset + king_pos[1] * square_size, y_offset + king_pos[0] * square_size, square_size, square_size)
                painter.fillRect(rect, red_flash)
        # Draw legal move dots
        if selected:
            for (r, c) in legal_moves:
                cx = x_offset + c * square_size + square_size / 2
                cy = y_offset + r * square_size + square_size / 2
                painter.setBrush(gray_dot)
                painter.setPen(QtCore.Qt.PenStyle.NoPen)
                painter.drawEllipse(QtCore.QPointF(cx, cy), square_size * 0.15, square_size * 0.15)
        # Draw pieces
        for row in range(8):
            for col in range(8):
                piece = board[row][col]
                if piece and (not self.dragging or (row, col) != selected):
                    self.draw_piece(painter, piece, row, col, square_size, x_offset, y_offset)
        # Draw dragged piece on top
        if self.dragging and self.drag_piece and self.drag_pos:
            pixmap = self.svg_to_qpixmap(self.svg_paths[self.drag_piece], int(square_size))
            painter.setRenderHint(QtGui.QPainter.RenderHint.SmoothPixmapTransform, True)
            painter.drawPixmap(int(self.drag_pos.x() - square_size/2), int(self.drag_pos.y() - square_size/2), int(square_size), int(square_size), pixmap)
        painter.end()
