import os
from PyQt6.QtMultimedia import QSoundEffect
from PyQt6.QtCore import QUrl, QObject

class Sounds(QObject):
    _sound_dir = os.path.join(os.path.dirname(__file__), 'assets', 'sounds')
    _cache = {}

    @staticmethod
    def play(name):
        filename = {
            'move': 'move.wav',
            'capture': 'capture.wav',
            'castle': 'castle.wav',
            'promote': 'promote.wav',
            'illegal': 'illegal.wav',
        }.get(name)
        if not filename:
            return
        path = os.path.join(Sounds._sound_dir, filename)
        if not os.path.exists(path):
            print(f"[DEBUG] Sound not found: {path}")
            return
        # Use a new QSoundEffect instance every time to avoid blocking and allow overlap
        effect = QSoundEffect()
        effect.setSource(QUrl.fromLocalFile(path))
        effect.setVolume(0.5)
        effect.setLoopCount(1)
        # Keep a reference to prevent garbage collection before sound plays
        def cleanup():
            effect.deleteLater()
        effect.play()
        effect.playingChanged.connect(cleanup)
