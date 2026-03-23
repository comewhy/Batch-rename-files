import os
import sys
import re
from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton, QVBoxLayout, 
                           QWidget, QFileDialog, QMessageBox, QLabel, QCheckBox,
                           QDialog, QHBoxLayout, QTableWidget, QTableWidgetItem,
                           QHeaderView)
from PyQt5.QtCore import Qt, QMimeData
from PyQt5.QtGui import QDragEnterEvent, QDropEvent

class PreviewDialog(QDialog):
    def __init__(self, changes, parent=None):
        super().__init__(parent)
        self.setWindowTitle("处理预览")
        self.setFixedSize(800, 500)
        self.changes = changes
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # 创建表格
        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["原文件名", "新文件名"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        # 填充数据
        self.table.setRowCount(len(self.changes))
        for i, (old_name, new_name) in enumerate(self.changes):
            self.table.setItem(i, 0, QTableWidgetItem(old_name))
            self.table.setItem(i, 1, QTableWidgetItem(new_name))
        
        layout.addWidget(self.table)
        
        # 添加按钮
        button_layout = QHBoxLayout()
        
        confirm_button = QPushButton("确认重命名")
        confirm_button.clicked.connect(self.accept)
        button_layout.addWidget(confirm_button)
        
        cancel_button = QPushButton("取消")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)

class FileRenamer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("文件重命名工具")
        self.setAcceptDrops(True)
        
        # 设置窗口大小和位置
        self.setFixedSize(500, 550)  # 增加窗口高度
        self.center_window()
        
        # 检查并创建关键词文件
        self.keywords_file = "关键词目录.txt"
        if not os.path.exists(self.keywords_file):
            with open(self.keywords_file, "w", encoding="utf-8") as f:
                f.write("")  # 创建空文件
            QMessageBox.information(self, "提示", "检测到没有关键词目录，已为您新建，请先填写关键词。")
        
        # 存储重命名历史
        self.rename_history = []
        
        self.init_ui()
        
    def center_window(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(20)  # 增加主布局的间距
        layout.setContentsMargins(30, 30, 30, 30)  # 增加边距
        
        # 添加说明标签
        instructions = QLabel(
            "使用方法：\n"
            "1. 将文件夹拖放到此窗口\n"
            "2. 或点击下方按钮选择文件夹\n"
            "3. 程序会自动去除文件名中的关键词\n"
            "4. 关键词请在'关键词目录.txt'中设置，每行一个"
        )
        instructions.setAlignment(Qt.AlignLeft)
        instructions.setWordWrap(True)
        instructions.setStyleSheet("QLabel { font-size: 14px; margin-bottom: 15px; }")  # 增加底部边距
        layout.addWidget(instructions)
        
        # 创建选项组布局
        options_group = QWidget()
        options_layout = QVBoxLayout(options_group)
        options_layout.setSpacing(0)
        options_layout.setContentsMargins(0, 0, 0, 0)
        
        # 添加处理选项标签
        options_label = QLabel("请选择要处理的部分：")
        options_label.setAlignment(Qt.AlignLeft)
        options_label.setStyleSheet("QLabel { font-size: 14px; margin: 0px; padding: 0px; }")
        options_layout.addWidget(options_label)
        
        options_layout.addSpacing(15)  # 增加标签和选项组之间的间距
        
        # 创建复选框
        checkbox_layout = QHBoxLayout()
        checkbox_layout.setSpacing(40)  # 增加复选框之间的间距
        checkbox_layout.setContentsMargins(0, 0, 0, 0)
        
        self.name_checkbox = QCheckBox("文件名")
        self.name_checkbox.setChecked(True)
        self.name_checkbox.setStyleSheet("QCheckBox { font-size: 14px; margin: 0px; padding: 0px; }")
        checkbox_layout.addWidget(self.name_checkbox)
        
        self.ext_checkbox = QCheckBox("扩展名")
        self.ext_checkbox.setChecked(True)
        self.ext_checkbox.setStyleSheet("QCheckBox { font-size: 14px; margin: 0px; padding: 0px; }")
        checkbox_layout.addWidget(self.ext_checkbox)
        
        checkbox_layout.addStretch()
        options_layout.addLayout(checkbox_layout)
        
        # 添加区分大小写选项
        case_sensitive_layout = QHBoxLayout()
        case_sensitive_layout.setContentsMargins(0, 0, 0, 0)
        case_sensitive_layout.setSpacing(0)
        
        self.case_sensitive_checkbox = QCheckBox("区分大小写")
        self.case_sensitive_checkbox.setChecked(False)
        self.case_sensitive_checkbox.setStyleSheet("QCheckBox { font-size: 14px; margin: 0px; padding: 0px; }")
        case_sensitive_layout.addWidget(self.case_sensitive_checkbox)
        case_sensitive_layout.addStretch()
        
        options_layout.addSpacing(15)  # 增加垂直间距
        options_layout.addLayout(case_sensitive_layout)
        
        layout.addWidget(options_group)
        
        # 添加选择文件夹按钮
        self.select_button = QPushButton("选择文件夹进行重命名")
        self.select_button.clicked.connect(self.select_folder)
        self.select_button.setMinimumHeight(50)
        self.select_button.setMinimumWidth(200)
        self.select_button.setStyleSheet("""
            QPushButton {
                background-color: #006400;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: 2px solid #004d00;
                border-radius: 5px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #004d00;
            }
        """)
        layout.addWidget(self.select_button)
        
        # 添加拖放区域标签
        self.drop_label = QLabel("或将文件夹拖放到此处")
        self.drop_label.setAlignment(Qt.AlignCenter)
        self.drop_label.setMinimumHeight(150)
        self.drop_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #aaa;
                padding: 25px;
                margin: 10px;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.drop_label)
        
        # 创建撤销按钮的容器
        self.undo_container = QWidget()
        undo_layout = QHBoxLayout(self.undo_container)
        undo_layout.setContentsMargins(0, 0, 0, 0)
        
        # 添加弹性空间，使按钮居中
        undo_layout.addStretch()
        
        # 添加撤销按钮（初始状态隐藏）
        self.undo_button = QPushButton("撤销重命名操作")
        self.undo_button.clicked.connect(self.undo_last_rename)
        self.undo_button.setEnabled(False)
        self.undo_button.setMinimumHeight(50)
        self.undo_button.setMinimumWidth(200)
        self.undo_button.hide()
        self.undo_button.setStyleSheet("""
            QPushButton {
                background-color: #8B0000;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: 2px solid #660000;
                border-radius: 5px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #660000;
            }
        """)
        undo_layout.addWidget(self.undo_button)
        
        # 添加弹性空间，使按钮居中
        undo_layout.addStretch()
        
        layout.addWidget(self.undo_container)
        
        # 设置窗口样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QPushButton {
                background-color: #006400;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: 2px solid #004d00;
                border-radius: 5px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #004d00;
            }
            QLabel {
                font-size: 14px;
                color: #333;
            }
            QCheckBox {
                font-size: 14px;
                color: #333;
            }
            QTableWidget {
                border: 1px solid #ddd;
                background-color: white;
            }
            QHeaderView::section {
                background-color: #f0f0f0;
                padding: 5px;
                border: 1px solid #ddd;
            }
        """)
        
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            
    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            folder_path = urls[0].toLocalFile()
            if os.path.isdir(folder_path):
                self.process_folder(folder_path)
            else:
                QMessageBox.warning(self, "警告", "请拖放文件夹而不是文件！")
                
    def select_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, "选择文件夹")
        if folder_path:
            self.process_folder(folder_path)
            
    def process_folder(self, folder_path):
        try:
            if not self.name_checkbox.isChecked() and not self.ext_checkbox.isChecked():
                QMessageBox.warning(self, "警告", "请至少选择一个要处理的部分！")
                return
                
            with open(self.keywords_file, "r", encoding="utf-8") as f:
                keywords = [line.strip() for line in f.readlines() if line.strip()]
            
            if not keywords:
                QMessageBox.warning(self, "警告", "关键词目录为空，请先添加关键词！")
                return
                
            changes = []
            for filename in os.listdir(folder_path):
                if os.path.isfile(os.path.join(folder_path, filename)):
                    name, ext = os.path.splitext(filename)
                    
                    new_name = name
                    if self.name_checkbox.isChecked():
                        for keyword in keywords:
                            if self.case_sensitive_checkbox.isChecked():
                                new_name = new_name.replace(keyword, "")
                            else:
                                new_name = new_name.replace(keyword.lower(), "")
                                new_name = new_name.replace(keyword.upper(), "")
                    
                    new_ext = ext
                    if self.ext_checkbox.isChecked():
                        for keyword in keywords:
                            if self.case_sensitive_checkbox.isChecked():
                                new_ext = new_ext.replace(keyword, "")
                            else:
                                new_ext = new_ext.replace(keyword.lower(), "")
                                new_ext = new_ext.replace(keyword.upper(), "")
                    
                    if new_name != name or new_ext != ext:
                        changes.append((filename, new_name + new_ext))
            
            if not changes:
                QMessageBox.information(self, "提示", "没有需要重命名的文件。")
                return
                
            preview = PreviewDialog(changes, self)
            if preview.exec_() == QDialog.Accepted:
                for old_name, new_name in changes:
                    old_path = os.path.join(folder_path, old_name)
                    new_path = os.path.join(folder_path, new_name)
                    os.rename(old_path, new_path)
                
                self.rename_history.append((folder_path, changes))
                self.undo_button.setEnabled(True)
                self.undo_button.show()
                
                QMessageBox.information(self, "完成", f"处理完成！共重命名 {len(changes)} 个文件。")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"处理过程中出现错误：{str(e)}")
            
    def undo_last_rename(self):
        if not self.rename_history:
            return
            
        try:
            folder_path, changes = self.rename_history.pop()
            
            for old_name, new_name in reversed(changes):
                old_path = os.path.join(folder_path, old_name)
                new_path = os.path.join(folder_path, new_name)
                os.rename(new_path, old_path)
            
            self.undo_button.setEnabled(bool(self.rename_history))
            if not self.rename_history:
                self.undo_button.hide()
            
            QMessageBox.information(self, "完成", "已撤销上次重命名操作。")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"撤销过程中出现错误：{str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FileRenamer()
    window.show()
    sys.exit(app.exec_()) 