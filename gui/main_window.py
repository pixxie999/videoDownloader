import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTabWidget, QPushButton, QLabel, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QMessageBox, QProgressBar, QComboBox)
from PyQt6.QtCore import Qt
from gui.browser import BrowserWidget
from core.database import init_db, add_to_wishlist, get_wishlist, remove_from_wishlist, add_to_history, get_history, remove_from_history
from core.downloader import DownloadWorker

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Universal Video Downloader")
        self.resize(1200, 800)
        
        # Init DB
        init_db()
        
        # Default download dir
        self.download_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Downloads")
        os.makedirs(self.download_dir, exist_ok=True)
        
        self.current_worker = None
        self.init_ui()
        self.load_wishlist()
        self.load_history()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # 1. Browser Tab
        self.browser_tab = QWidget()
        self.tabs.addTab(self.browser_tab, "Browser")
        self.setup_browser_tab()
        
        # 2. Wishlist Tab
        self.wishlist_tab = QWidget()
        self.tabs.addTab(self.wishlist_tab, "Wishlist")
        self.setup_wishlist_tab()
        
        # 3. History Tab
        self.history_tab = QWidget()
        self.tabs.addTab(self.history_tab, "History")
        self.setup_history_tab()
        
        # Global Download Progress Area
        self.progress_area = QWidget()
        progress_layout = QHBoxLayout(self.progress_area)
        
        self.combo_format = QComboBox()
        self.combo_format.addItems(["MP4", "MP3"])
        
        self.lbl_status = QLabel("Ready")
        self.download_progress = QProgressBar()
        self.download_progress.setTextVisible(True)
        self.download_progress.setValue(0)
        
        progress_layout.addWidget(self.combo_format)
        progress_layout.addWidget(self.lbl_status)
        progress_layout.addWidget(self.download_progress, stretch=1)
        
        main_layout.addWidget(self.progress_area)

    def setup_browser_tab(self):
        layout = QVBoxLayout(self.browser_tab)
        
        self.browser_widget = BrowserWidget()
        layout.addWidget(self.browser_widget)
        
        action_layout = QHBoxLayout()
        self.btn_add_wishlist = QPushButton("Add to Wishlist")
        self.btn_add_wishlist.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px;")
        
        self.btn_download_current = QPushButton("Download Video")
        self.btn_download_current.setStyleSheet("background-color: #2196F3; color: white; padding: 10px;")
        
        action_layout.addStretch()
        action_layout.addWidget(self.btn_add_wishlist)
        action_layout.addWidget(self.btn_download_current)
        
        layout.addLayout(action_layout)
        
        # Connect
        self.btn_add_wishlist.clicked.connect(self.on_add_wishlist)
        self.btn_download_current.clicked.connect(self.on_download_current)

    def setup_wishlist_tab(self):
        layout = QVBoxLayout(self.wishlist_tab)
        
        self.table_wishlist = QTableWidget()
        self.table_wishlist.setColumnCount(4)
        self.table_wishlist.setHorizontalHeaderLabels(["ID", "Platform", "URL", "Added At"])
        self.table_wishlist.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table_wishlist.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table_wishlist)
        
        btn_layout = QHBoxLayout()
        self.btn_download_wishlist = QPushButton("Download Selected")
        self.btn_remove_wishlist = QPushButton("Remove Selected")
        
        btn_layout.addWidget(self.btn_download_wishlist)
        btn_layout.addWidget(self.btn_remove_wishlist)
        layout.addLayout(btn_layout)
        
        self.btn_download_wishlist.clicked.connect(self.on_download_wishlist)
        self.btn_remove_wishlist.clicked.connect(self.on_remove_wishlist)

    def setup_history_tab(self):
        layout = QVBoxLayout(self.history_tab)
        
        self.table_history = QTableWidget()
        self.table_history.setColumnCount(5)
        self.table_history.setHorizontalHeaderLabels(["ID", "Platform", "Title", "File Path", "Downloaded At"])
        self.table_history.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table_history.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table_history)

        btn_layout = QHBoxLayout()
        self.btn_play_history = QPushButton("Play Selected Video")
        self.btn_remove_history = QPushButton("Remove Selected")
        btn_layout.addWidget(self.btn_play_history)
        btn_layout.addWidget(self.btn_remove_history)
        layout.addLayout(btn_layout)
        
        self.btn_play_history.clicked.connect(self.on_play_history)
        self.btn_remove_history.clicked.connect(self.on_remove_history)

    def load_wishlist(self):
        items = get_wishlist()
        self.table_wishlist.setRowCount(0)
        for row_idx, item in enumerate(items):
            self.table_wishlist.insertRow(row_idx)
            self.table_wishlist.setItem(row_idx, 0, QTableWidgetItem(str(item['id'])))
            self.table_wishlist.setItem(row_idx, 1, QTableWidgetItem(item['platform']))
            self.table_wishlist.setItem(row_idx, 2, QTableWidgetItem(item['url']))
            self.table_wishlist.setItem(row_idx, 3, QTableWidgetItem(item['added_at']))

    def load_history(self):
        items = get_history()
        self.table_history.setRowCount(0)
        for row_idx, item in enumerate(items):
            self.table_history.insertRow(row_idx)
            self.table_history.setItem(row_idx, 0, QTableWidgetItem(str(item['id'])))
            self.table_history.setItem(row_idx, 1, QTableWidgetItem(item['platform']))
            self.table_history.setItem(row_idx, 2, QTableWidgetItem(item['title']))
            self.table_history.setItem(row_idx, 3, QTableWidgetItem(item['file_path']))
            self.table_history.setItem(row_idx, 4, QTableWidgetItem(item['downloaded_at']))

    def get_current_platform(self, url):
        if "youtube.com" in url or "youtu.be" in url:
            return "YouTube"
        elif "instagram.com" in url:
            return "Instagram"
        elif "tiktok.com" in url:
            return "TikTok"
        elif "douyin.com" in url:
            return "Douyin"
        elif "xiaohongshu.com" in url:
            return "Xiaohongshu"
        return "Unknown"

    def on_add_wishlist(self):
        url = self.browser_widget.url_bar.text()
        platform = self.get_current_platform(url)
        title = self.browser_widget.web_view.title()
        if add_to_wishlist(url, title, platform):
            QMessageBox.information(self, "Success", "Added to wishlist!")
            self.load_wishlist()
        else:
            QMessageBox.warning(self, "Warning", "Already in wishlist.")

    def on_download_current(self):
        url = self.browser_widget.url_bar.text()
        self.start_download(url)

    def on_download_wishlist(self):
        selected = self.table_wishlist.selectedItems()
        if not selected:
            return
        row = selected[0].row()
        url = self.table_wishlist.item(row, 2).text()
        self.start_download(url)

    def on_remove_wishlist(self):
        selected = self.table_wishlist.selectedItems()
        if not selected:
            return
        row = selected[0].row()
        item_id = int(self.table_wishlist.item(row, 0).text())
        remove_from_wishlist(item_id)
        self.load_wishlist()

    def on_play_history(self):
        selected = self.table_history.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Warning", "Please select a video from the history list.")
            return
        row = selected[0].row()
        file_path = self.table_history.item(row, 3).text()
        if os.path.exists(file_path):
            try:
                os.startfile(file_path)
            except AttributeError:
                # Fallback for non-Windows if needed, though OS is Windows
                pass
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to play video:\n{e}")
        else:
            QMessageBox.warning(self, "Error", f"File not found on disk:\n{file_path}")

    def on_remove_history(self):
        selected = self.table_history.selectedItems()
        if not selected:
            return
        row = selected[0].row()
        item_id = int(self.table_history.item(row, 0).text())
        remove_from_history(item_id)
        self.load_history()

    def start_download(self, url):
        if self.current_worker and self.current_worker.isRunning():
            QMessageBox.warning(self, "Warning", "A download is already in progress.")
            return
            
        fmt = self.combo_format.currentText().lower()
        self.lbl_status.setText(f"Preparing {fmt.upper()} download for: {url}")
        self.download_progress.setValue(0)
        
        # Save cookies to temp file for yt-dlp
        cookie_file = os.path.join(self.download_dir, "cookies.txt")
        self.browser_widget.get_cookies_as_netscape_format(cookie_file)
        
        user_agent = self.browser_widget.profile.httpUserAgent()
        self.current_worker = DownloadWorker(url, self.download_dir, cookie_file, user_agent, fmt)
        self.current_worker.progress.connect(self.on_download_progress)
        self.current_worker.finished.connect(self.on_download_finished)
        self.current_worker.error.connect(self.on_download_error)
        self.current_worker.start()

    def on_download_progress(self, data):
        self.download_progress.setValue(data['percent'])
        self.lbl_status.setText(f"Downloading: {data['filename']} ({data['speed']})")

    def on_download_finished(self, url, file_path):
        self.lbl_status.setText("Download Finished!")
        self.download_progress.setValue(100)
        QMessageBox.information(self, "Finished", f"Downloaded to:\n{file_path}")
        platform = self.get_current_platform(url)
        add_to_history(url, "Downloaded Video", platform, file_path)
        self.load_history()
        
        # Clean up cookie file
        cookie_file = os.path.join(self.download_dir, "cookies.txt")
        if os.path.exists(cookie_file):
            try:
                os.remove(cookie_file)
            except:
                pass

    def on_download_error(self, err_msg):
        self.lbl_status.setText("Download Error!")
        QMessageBox.critical(self, "Error", f"Failed to download:\n{err_msg}")
