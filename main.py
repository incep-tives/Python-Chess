from PyQt6 import QtWidgets, QtCore, QtGui
from ChessBoard import ChessBoard

class MainWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Chess')
        self.setMinimumSize(200, 200)
        self.resize(800, 800)
        self.setWindowIcon(QtGui.QIcon('icon.ico'))
        layout = QtWidgets.QHBoxLayout(self)
        self.chessboard = ChessBoard(self)
        layout.addWidget(self.chessboard, alignment=QtCore.Qt.AlignmentFlag.AlignCenter)
        self.setLayout(layout)

    def resizeEvent(self, event):
        size = min(self.width(), self.height())
        self.resize(size, size)
        super().resizeEvent(event)

    def showEvent(self, event):
        size = min(self.width(), self.height())
        self.resize(size, size)
        super().showEvent(event)

app = QtWidgets.QApplication([])
window = MainWindow()
window.show()
app.exec()
