from __future__ import annotations

import sys

from PySide6.QtWidgets import (
    QApplication,
    QFormLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

import database
from analytics import get_analytics


class InstagramAnalyticsWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        database.initialize()

        self.setWindowTitle("Instagram View Analytics")
        self.resize(960, 640)

        self.post_list = QListWidget()
        self.post_list.currentRowChanged.connect(self.show_analytics)

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText(
            "https://www.instagram.com/p/... 또는 /reel/... URL"
        )
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("게시물 이름 (선택 사항)")

        add_button = QPushButton("게시물 추가")
        add_button.clicked.connect(self.add_post)

        record_button = QPushButton("조회수 기록")
        record_button.clicked.connect(self.record_views)

        self.stats = QLabel("게시물을 선택하면 기록된 조회수 분석이 표시됩니다.")
        self.stats.setWordWrap(True)

        form = QFormLayout()
        form.addRow("게시물 URL", self.url_input)
        form.addRow("이름", self.title_input)

        actions = QHBoxLayout()
        actions.addWidget(add_button)
        actions.addWidget(record_button)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("INSTAGRAM VIEW ANALYTICS"))
        layout.addLayout(form)
        layout.addLayout(actions)
        layout.addWidget(self.post_list, 2)
        layout.addWidget(QLabel("분석"))
        layout.addWidget(self.stats, 1)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.refresh_posts()

    def add_post(self) -> None:
        url = self.url_input.text().strip()
        if not (
            url.startswith("https://www.instagram.com/p/")
            or url.startswith("https://www.instagram.com/reel/")
        ):
            QMessageBox.warning(
                self,
                "URL 확인",
                "Instagram 게시물 또는 릴스 URL을 입력하세요.",
            )
            return

        try:
            database.add_post(url, self.title_input.text())
        except Exception as exc:
            QMessageBox.warning(self, "추가 실패", str(exc))
            return

        self.url_input.clear()
        self.title_input.clear()
        self.refresh_posts()

    def refresh_posts(self) -> None:
        self.post_list.clear()
        for post in database.list_posts():
            label = post["title"] or post["url"]
            self.post_list.addItem(f'{post["id"]} | {label}')
        if self.post_list.count():
            self.post_list.setCurrentRow(0)

    def selected_post_id(self) -> int | None:
        row = self.post_list.currentRow()
        posts = database.list_posts()
        if row < 0 or row >= len(posts):
            return None
        return int(posts[row]["id"])

    def record_views(self) -> None:
        post_id = self.selected_post_id()
        if post_id is None:
            QMessageBox.information(self, "게시물 선택", "먼저 게시물을 선택하세요.")
            return

        views, accepted = QInputDialog.getInt(
            self, "조회수 기록", "현재 표시된 조회수:", 0, 0, 2_000_000_000
        )
        if not accepted:
            return

        try:
            database.add_snapshot(post_id, views)
        except Exception as exc:
            QMessageBox.warning(self, "기록 실패", str(exc))
            return
        self.show_analytics()

    def show_analytics(self, _index: int = -1) -> None:
        post_id = self.selected_post_id()
        if post_id is None:
            self.stats.setText("게시물을 선택하세요.")
            return

        data = get_analytics(post_id)
        if data is None:
            self.stats.setText("아직 조회수 기록이 없습니다.")
            return

        self.stats.setText(
            f'현재 조회수: {data["current_views"]:,}\n'
            f'첫 기록 대비 증가: {data["total_growth"]:+,}\n'
            f'직전 기록 대비 증가: {data["recent_growth"]:+,}\n'
            f'기록 횟수: {data["snapshot_count"]}'
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = InstagramAnalyticsWindow()
    window.show()
    sys.exit(app.exec())
