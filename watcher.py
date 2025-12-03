import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from PyQt5.QtCore import QThread, pyqtSignal

# Class xử lý sự kiện file
class MyHandler(FileSystemEventHandler):
    def __init__(self, signal):
        self.signal = signal

    def on_modified(self, event):
        # Chỉ quan tâm đến file .py và không phải thư mục
        if not event.is_directory and event.src_path.endswith(".py"):
            print(f"Phát hiện lưu file: {event.src_path}")
            # Gửi tín hiệu về cho con Pet
            self.signal.emit(event.src_path)

# Class chạy luồng riêng biệt (QThread)
class WatcherThread(QThread):
    file_changed_signal = pyqtSignal(str) # Tín hiệu để bắn tin về Main

    def __init__(self, path_to_watch):
        super().__init__()
        self.path_to_watch = path_to_watch
        self.observer = Observer()

    def run(self):
        # Tạo event handler, truyền tín hiệu vào
        event_handler = MyHandler(self.file_changed_signal)
        self.observer.schedule(event_handler, self.path_to_watch, recursive=True)
        self.observer.start()
        
        # Giữ cho luồng này sống mãi
        try:
            while True:
                time.sleep(1)
        except:
            self.observer.stop()
        self.observer.join()

    def stop(self):
        self.observer.stop()