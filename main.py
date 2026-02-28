import sys
import os
import traceback
from datetime import datetime

os.environ['FLAGS_use_mkldnn'] = '0'
os.environ['FLAGS_enable_onednn_backend'] = '0'
os.environ['FLAGS_allocator_strategy'] = 'naive_best_fit'

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMessageBox, QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton
from PyQt5.QtCore import Qt
from ui.main_window import MainWindow
from utils.config import config_manager


class ExceptionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("程序错误")
        self.setMinimumSize(500, 300)
        
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("程序遇到错误，是否继续运行？"))
        
        self.error_text = QTextEdit()
        self.error_text.setReadOnly(True)
        layout.addWidget(self.error_text)
        
        btn_continue = QPushButton("继续运行")
        btn_continue.clicked.connect(self.accept)
        layout.addWidget(btn_continue)
        
        btn_exit = QPushButton("退出程序")
        btn_exit.clicked.connect(self.reject)
        layout.addWidget(btn_exit)
    
    def set_error(self, error_text: str):
        self.error_text.setText(error_text)


def exception_hook(exc_type, exc_value, exc_tb):
    error_msg = ''.join(traceback.format_exception(exc_type, exc_value, exc_tb))
    
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    log_file = os.path.join(log_dir, f"crash_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    with open(log_file, 'w', encoding='utf-8') as f:
        f.write(f"Crash Report - {datetime.now()}\n")
        f.write("=" * 50 + "\n")
        f.write(error_msg)
    
    print(f"程序异常，日志已保存到: {log_file}")
    print(error_msg)
    
    if QApplication.instance():
        dialog = ExceptionDialog()
        dialog.set_error(error_msg)
        if dialog.exec_() == QDialog.Accepted:
            return
    
    sys.__excepthook__(exc_type, exc_value, exc_tb)


def main():
    sys.excepthook = exception_hook
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    app.setApplicationName('RabAI AutoClick')
    app.setApplicationVersion('1.3.0')
    
    window_geometry = config_manager.get_window_geometry()
    
    window = MainWindow()
    
    if window_geometry.get('width', 0) > 0:
        window.setGeometry(
            window_geometry.get('x', 100),
            window_geometry.get('y', 100),
            window_geometry.get('width', 1200),
            window_geometry.get('height', 800)
        )
    
    window.show()
    
    result = app.exec_()
    
    try:
        geo = window.geometry()
        config_manager.set_window_geometry(geo.x(), geo.y(), geo.width(), geo.height())
    except:
        pass
    
    sys.exit(result)


if __name__ == '__main__':
    main()
