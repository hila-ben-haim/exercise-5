from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

class AboutWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('About Me')
        self.setFixedSize (360, 420)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins (24, 24, 24, 24)
        self.layout.setSpacing (12)

        self.my_name = QLabel('Name: Hila Ben-Chaim\nEmail: hila@example.com', self)
        self.my_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.my_name.setStyleSheet("font-size: 14px; font-weight: bold;")

        self.linkedin_link = QLabel('<a href="https://www.linkedin.com/">My LinkedIn</a>', self)
        self.linkedin_link.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.linkedin_link.setOpenExternalLinks(True)

        self.github_link = QLabel('<a href="https://github.com/hila-ben-haim/exercise-5">Project GitHub</a>')
        self.github_link.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.github_link.setOpenExternalLinks(True)
        
        self.my_picture = QLabel()
        self.my_picture.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image_path = Path(__file__).with_name("Stich.JPG")
        image = QPixmap(str(image_path)).scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation,)
        
        self.my_picture.setPixmap(image)

        self.layout.addWidget(self.my_name)
        self.layout.addWidget(self.github_link)
        self.layout.addWidget(self.linkedin_link)
        self.layout.addWidget(self.my_picture)