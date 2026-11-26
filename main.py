import os
import sys
import ctypes
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from ui.main_window import PhanMemTapHoa

def duong_dan_tai_nguyen(ten_file):
    """Tìm đúng đường dẫn file tài nguyên khi chạy code thường lẫn khi đã đóng gói .exe"""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, ten_file)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), ten_file)

def main():
    # Ép Windows hiển thị đúng logo riêng trên thanh Taskbar
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("taphoa.pos.app.1")
    except Exception:
        pass

    app = QApplication(sys.argv)

    icon = QIcon(duong_dan_tai_nguyen(os.path.join("assets", "logo.ico")))
    app.setWindowIcon(icon)

    window = PhanMemTapHoa()
    window.setWindowIcon(icon)
    window.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()