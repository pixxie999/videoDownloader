import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLineEdit, QProgressBar)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineProfile
from PyQt6.QtCore import QUrl, pyqtSignal, QTimer

class BrowserWidget(QWidget):
    url_changed = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.cookies = {}
        
        # Setup cookie listener
        self.profile = QWebEngineProfile.defaultProfile()
        self.cookie_store = self.profile.cookieStore()
        self.cookie_store.cookieAdded.connect(self.on_cookie_added)
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Quick links
        quick_layout = QHBoxLayout()
        self.btn_yt = QPushButton("YouTube")
        self.btn_ig = QPushButton("Instagram")
        self.btn_tk = QPushButton("TikTok")
        self.btn_dy = QPushButton("Douyin")
        self.btn_xhs = QPushButton("Xiaohongshu")
        quick_layout.addWidget(self.btn_yt)
        quick_layout.addWidget(self.btn_ig)
        quick_layout.addWidget(self.btn_tk)
        quick_layout.addWidget(self.btn_dy)
        quick_layout.addWidget(self.btn_xhs)
        quick_layout.addStretch()
        layout.addLayout(quick_layout)
        
        # Nav bar
        nav_layout = QHBoxLayout()
        self.btn_back = QPushButton("<")
        self.btn_forward = QPushButton(">")
        self.btn_reload = QPushButton("Refresh")
        self.url_bar = QLineEdit()
        self.btn_go = QPushButton("Go")
        
        nav_layout.addWidget(self.btn_back)
        nav_layout.addWidget(self.btn_forward)
        nav_layout.addWidget(self.btn_reload)
        nav_layout.addWidget(self.url_bar)
        nav_layout.addWidget(self.btn_go)
        
        layout.addLayout(nav_layout)
        
        # Web View
        self.web_view = QWebEngineView()
        layout.addWidget(self.web_view)
        
        # Loading bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximumHeight(5)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.hide()
        layout.addWidget(self.progress_bar)
        
        self.setLayout(layout)
        
        # Connect signals
        self.btn_yt.clicked.connect(lambda: self.web_view.setUrl(QUrl("https://www.youtube.com")))
        self.btn_ig.clicked.connect(lambda: self.web_view.setUrl(QUrl("https://www.instagram.com")))
        self.btn_tk.clicked.connect(lambda: self.web_view.setUrl(QUrl("https://www.tiktok.com")))
        self.btn_dy.clicked.connect(lambda: self.web_view.setUrl(QUrl("https://www.douyin.com")))
        self.btn_xhs.clicked.connect(lambda: self.web_view.setUrl(QUrl("https://www.xiaohongshu.com")))
        
        self.btn_back.clicked.connect(self.web_view.back)
        self.btn_forward.clicked.connect(self.web_view.forward)
        self.btn_reload.clicked.connect(self.web_view.reload)
        self.btn_go.clicked.connect(self.navigate_to_url)
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        
        self.web_view.urlChanged.connect(self.update_url_bar)
        self.web_view.loadProgress.connect(self.update_progress)
        self.web_view.loadStarted.connect(self.progress_bar.show)
        self.web_view.loadFinished.connect(lambda: self.progress_bar.hide())
        
        # Default start page
        self.web_view.setUrl(QUrl("https://www.youtube.com"))
        
    def navigate_to_url(self):
        url = self.url_bar.text()
        if not url.startswith("http"):
            url = "https://" + url
        self.web_view.setUrl(QUrl(url))
        
    def update_url_bar(self, qurl):
        url_str = qurl.toString()
        self.url_bar.setText(url_str)
        self.url_changed.emit(url_str)
        
    def update_progress(self, p):
        self.progress_bar.setValue(p)

    def on_cookie_added(self, cookie):
        domain = cookie.domain()
        name = cookie.name().data().decode('utf-8', errors='replace')
        value = cookie.value().data().decode('utf-8', errors='replace')
        path = cookie.path()
        secure = cookie.isSecure()
        expiration = str(int(cookie.expirationDate().toSecsSinceEpoch())) if cookie.expirationDate().isValid() else "0"
        
        if domain not in self.cookies:
            self.cookies[domain] = {}
        self.cookies[domain][name] = {
            'domain': domain,
            'name': name,
            'value': value,
            'path': path,
            'secure': secure,
            'expiration': expiration
        }

    def get_cookies_as_netscape_format(self, file_path):
        """Saves current cookies to a file in Netscape format for yt-dlp"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("# Netscape HTTP Cookie File\n")
            for domain, domain_cookies in self.cookies.items():
                for name, cookie_data in domain_cookies.items():
                    try:
                        # Netscape format fields:
                        # domain, include_subdomains, path, secure, expiration, name, value
                        include_subdomains = "TRUE" if domain.startswith('.') else "FALSE"
                        path = cookie_data['path']
                        secure = "TRUE" if cookie_data['secure'] else "FALSE"
                        expiration = cookie_data['expiration']
                        value = cookie_data['value']
                        f.write(f"{domain}\t{include_subdomains}\t{path}\t{secure}\t{expiration}\t{name}\t{value}\n")
                    except Exception as e:
                        print(f"Error writing cookie {name}: {e}")
