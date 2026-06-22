import os
import yt_dlp
from PyQt6.QtCore import QThread, pyqtSignal

class DownloadWorker(QThread):
    progress = pyqtSignal(dict)  # emits progress info
    finished = pyqtSignal(str, str)  # emits (url, file_path)
    error = pyqtSignal(str)      # emits error message

    def __init__(self, url, output_dir, cookie_file=None, user_agent=None, format_type='mp4'):
        super().__init__()
        self.url = url
        self.output_dir = output_dir
        self.cookie_file = cookie_file
        self.user_agent = user_agent
        self.format_type = format_type

    def run(self):
        try:
            ydl_opts = {
                'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
                'progress_hooks': [self.my_hook],
                'quiet': True,
                'no_warnings': True,
            }
            
            if self.format_type == 'mp3':
                ydl_opts['format'] = 'bestaudio/best'
                ydl_opts['postprocessors'] = [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }]
            else:
                # Use 'best' to get pre-merged video+audio to avoid requiring ffmpeg
                ydl_opts['format'] = 'best[ext=mp4]/best'

            if self.user_agent:
                ydl_opts['http_headers'] = {'User-Agent': self.user_agent}
            if self.cookie_file and os.path.exists(self.cookie_file):
                ydl_opts['cookiefile'] = self.cookie_file

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info_dict = ydl.extract_info(self.url, download=True)
                file_path = ydl.prepare_filename(info_dict)
                self.finished.emit(self.url, file_path)
        except Exception as e:
            self.error.emit(str(e))

    def my_hook(self, d):
        if d['status'] == 'downloading':
            # Calculate progress percentage
            total_bytes = d.get('total_bytes') or d.get('total_bytes_estimate')
            downloaded_bytes = d.get('downloaded_bytes', 0)
            if total_bytes:
                percent = int(downloaded_bytes / total_bytes * 100)
            else:
                percent = 0
            
            speed = d.get('speed', 0)
            speed_str = yt_dlp.utils.format_bytes(speed) + '/s' if speed else 'Unknown'
            
            self.progress.emit({
                'percent': percent,
                'speed': speed_str,
                'filename': d.get('filename', 'Unknown')
            })
        elif d['status'] == 'finished':
            self.progress.emit({
                'percent': 100,
                'speed': 'Done',
                'filename': d.get('filename', 'Unknown')
            })

