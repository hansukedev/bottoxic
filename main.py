import sys
import os
import time  
from PyQt5.QtWidgets import QApplication, QLabel, QMainWindow, QToolTip
from PyQt5.QtCore import Qt, QPoint, QThread, QTimer 
from PyQt5.QtGui import QPixmap, QFont
from ai_brain import ask_ai  

from watcher import WatcherThread
from analyzer import scan_code
from voice import speak_now

class DesktopPet(QMainWindow):
    def __init__(self, watch_path):
        super().__init__()

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.label = QLabel(self)
        
        # --- LOAD ẢNH ---
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Load ảnh và xử lý lỗi nếu không thấy ảnh
        try:
            normal_path = os.path.join(script_dir, "assets", "pet_normal.png")
            angry_path = os.path.join(script_dir, "assets", "pet_angry.png")
            
            self.pixmap_normal = QPixmap(normal_path).scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.pixmap_angry = QPixmap(angry_path).scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        except:
            print("Lỗi: Không tìm thấy ảnh trong thư mục assets!")
            sys.exit()

        # Trạng thái ban đầu
        self.label.setPixmap(self.pixmap_normal)
        self.label.resize(150, 150)
        self.resize(150, 150)
        self.move(1200, 600)
        self.oldPos = self.pos()

        # --- BIẾN QUẢN LÝ ---
        self.error_queue = [] 
        self.is_scolding = False 
        self.last_trigger_time = 0 # <--- Biến mới: Lưu thời điểm lần cuối bắt lỗi

        # --- KÍCH HOẠT WATCHER ---
        self.thread = WatcherThread(watch_path)
        self.thread.file_changed_signal.connect(self.react_to_change)
        self.thread.start()

    def react_to_change(self, file_path):
        current_time = time.time()
        if current_time - self.last_trigger_time < 2.0:
            return
        self.last_trigger_time = current_time

        print(f"Đang soi code: {file_path}")
        
        # 1. Quét lỗi cơ bản (Offline - Nhanh)
        basic_errors = scan_code(file_path)
        self.error_queue = []

        # Chuyển mặt sang chế độ phán xét
        self.label.setPixmap(self.pixmap_angry)

        if basic_errors:
            # Nếu có lỗi ngớ ngẩn (tên biến, viết hoa...), chửi luôn không cần AI
            print("=> Phát hiện lỗi cơ bản.")
            self.error_queue = basic_errors[:3]
            self.is_scolding = True
            self.process_next_error()
            
        else:
            # 2. Nếu code sạch cú pháp -> Dùng AI soi logic (Online - Chậm hơn chút)
            print("=> Cú pháp ổn. Đang gọi AI để soi mói...")
            
            # Đọc nội dung file để gửi cho AI
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                if not content.strip():
                    return # File rỗng thì thôi
                
                # Gọi AI (Hàm này sẽ mất khoảng 1-2 giây)
                ai_comment = ask_ai(content)
                
                # AI trả lời xong, ném vào hàng đợi để Bot nói
                self.error_queue.append(ai_comment)
                self.is_scolding = True
                self.process_next_error()
                
            except Exception as e:
                print(f"Lỗi đọc file: {e}")
                self.calm_down()
    def process_next_error(self):
        """Hàm đệ quy để hiện từng lỗi một"""
        
        # Nếu hết lỗi -> Tha
        if not self.error_queue:
            self.calm_down()
            return
        
        # --- QUAN TRỌNG: Đảm bảo mặt vẫn đang giận ---
        # (Phòng trường hợp bị reset nhầm)
        self.label.setPixmap(self.pixmap_angry)

        # Lấy lỗi tiếp theo
        current_error = self.error_queue.pop(0)
        
        # 1. Rung lắc
        self.shaking_effect()
        
        # 2. Hiện Tooltip
        QToolTip.setFont(QFont('SansSerif', 11))
        QToolTip.showText(self.mapToGlobal(QPoint(0, -60)), current_error, self)
        
        # 3. Đọc lỗi
        speak_now(current_error)

        # 4. Tính thời gian chờ (Đọc càng dài chờ càng lâu)
        wait_time = max(3500, len(current_error) * 120)
        
        # Gọi đệ quy sau wait_time
        QTimer.singleShot(wait_time, self.process_next_error)

    def calm_down(self):
        self.is_scolding = False
        self.label.setPixmap(self.pixmap_normal)
        print("Bot: Đã nguôi giận.")

    def shaking_effect(self):
        current_x = self.x()
        current_y = self.y()
        for i in range(5):
            self.move(current_x + 10, current_y)
            self.repaint()
            QThread.msleep(50)
            self.move(current_x - 10, current_y)
            self.repaint()
            QThread.msleep(50)
        self.move(current_x, current_y)

    # --- XỬ LÝ KÉO THẢ ---
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.oldPos = event.globalPos()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            delta = QPoint(event.globalPos() - self.oldPos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.oldPos = event.globalPos()

if __name__ == '__main__':
    # Sửa đường dẫn folder code của bạn tại đây
    FOLDER_TO_WATCH = "D:/code" 
    
    app = QApplication(sys.argv)
    pet = DesktopPet(FOLDER_TO_WATCH)
    pet.show()
    sys.exit(app.exec_())