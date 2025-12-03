import asyncio
import edge_tts
import pygame
import os
import threading
import time

# --- CẤU HÌNH GIỌNG NÓI ---
# Đổi giọng ở đây:
# 'vi-VN-NamMinhNeural': Giọng Nam (Mới)
# 'vi-VN-HoaiMyNeural': Giọng Nữ (Cũ)
VOICE = "vi-VN-NamMinhNeural" 
RATE = "+20%" # Tốc độ nói nhanh hơn 20%

async def generate_voice(text, output_file):
    """Kết nối server Microsoft để lấy giọng nói"""
    communicate = edge_tts.Communicate(text, VOICE, rate=RATE)
    await communicate.save(output_file)

def speak_now(text):
    """Hàm chạy luồng riêng để xử lý âm thanh"""
    def run():
        try:
            # 1. Xác định đường dẫn file tuyệt đối (Tránh lỗi tìm không thấy file)
            script_dir = os.path.dirname(os.path.abspath(__file__))
            filename = os.path.join(script_dir, "temp_voice.mp3")
            
            # Xóa file cũ nếu còn tồn tại để tránh conflict
            if os.path.exists(filename):
                try:
                    os.remove(filename)
                except PermissionError:
                    print("⚠️ File đang được sử dụng, không thể ghi đè.")
                    return

            # 2. Tải file âm thanh về (Có chờ đợi)
            # Dùng asyncio.run để chạy hàm async trong môi trường thường
            try:
                asyncio.run(generate_voice(text, filename))
            except Exception as e:
                print(f"❌ Lỗi kết nối internet/TTS: {e}")
                return

            # 3. Kiểm tra chắc chắn file đã tải về chưa rồi mới phát
            if not os.path.exists(filename):
                print("❌ Lỗi: Không tạo được file âm thanh (Kiểm tra mạng).")
                return

            # 4. Phát âm thanh
            pygame.mixer.init()
            try:
                pygame.mixer.music.load(filename)
                pygame.mixer.music.play()
                
                # Chờ đọc xong
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
            except Exception as e:
                print(f"❌ Lỗi khi phát nhạc: {e}")
            finally:
                # Dọn dẹp: Tắt mixer để nhả file ra cho lần sau xóa
                pygame.mixer.quit()
                # Xóa file tạm cho sạch máy
                if os.path.exists(filename):
                    try:
                        os.remove(filename)
                    except:
                        pass
                
        except Exception as e:
            print(f"Lỗi hệ thống voice: {e}")

    # Chạy ở luồng riêng (Thread) để không làm đơ con Pet
    t = threading.Thread(target=run)
    t.start()