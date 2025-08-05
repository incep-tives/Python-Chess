from PyQt6 import QtWidgets, QtGui, QtCore, QtSvg
import os

class PromotionDialog(QtWidgets.QDialog):
    def __init__(self, is_white, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Promote Pawn")
        self.resize(400, 220)
        self.selected = None
        label = QtWidgets.QLabel("Choose a piece to promote your pawn to:", self)
        label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        prefix = "assets/images/white_" if is_white else "assets/images/black_"
        # Helper to create icon from SVG
        def piece_icon(svg_path):
            renderer = QtSvg.QSvgRenderer(svg_path)
            pix = QtGui.QPixmap(64, 64)
            pix.fill(QtCore.Qt.GlobalColor.transparent)
            painter = QtGui.QPainter(pix)
            renderer.render(painter)
            painter.end()
            return QtGui.QIcon(pix)
        # Buttons
        self.queenBtn = QtWidgets.QPushButton(self)
        self.queenBtn.setIcon(piece_icon(prefix + "queen.svg"))
        self.queenBtn.setIconSize(QtCore.QSize(64, 64))
        self.queenBtn.setFixedSize(80, 80)
        self.queenBtn.setToolTip("Queen")
        self.rookBtn = QtWidgets.QPushButton(self)
        self.rookBtn.setIcon(piece_icon(prefix + "rook.svg"))
        self.rookBtn.setIconSize(QtCore.QSize(64, 64))
        self.rookBtn.setFixedSize(80, 80)
        self.rookBtn.setToolTip("Rook")
        self.bishopBtn = QtWidgets.QPushButton(self)
        self.bishopBtn.setIcon(piece_icon(prefix + "bishop.svg"))
        self.bishopBtn.setIconSize(QtCore.QSize(64, 64))
        self.bishopBtn.setFixedSize(80, 80)
        self.bishopBtn.setToolTip("Bishop")
        self.knightBtn = QtWidgets.QPushButton(self)
        self.knightBtn.setIcon(piece_icon(prefix + "knight.svg"))
        self.knightBtn.setIconSize(QtCore.QSize(64, 64))
        self.knightBtn.setFixedSize(80, 80)
        self.knightBtn.setToolTip("Knight")
        # Layout
        btnLayout = QtWidgets.QHBoxLayout()
        btnLayout.addWidget(self.queenBtn)
        btnLayout.addWidget(self.rookBtn)
        btnLayout.addWidget(self.bishopBtn)
        btnLayout.addWidget(self.knightBtn)
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(label)
        layout.addLayout(btnLayout)
        self.setLayout(layout)
        # Connect
        self.queenBtn.clicked.connect(lambda: self._select('Q'))
        self.rookBtn.clicked.connect(lambda: self._select('R'))
        self.bishopBtn.clicked.connect(lambda: self._select('B'))
        self.knightBtn.clicked.connect(lambda: self._select('N'))

    def _select(self, piece):
        self.selected = piece
        self.accept()

    def selectedPiece(self):
        return self.selected

