from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QHeaderView, QApplication, QMessageBox, QComboBox
from PyQt6.QtCore import Qt

class TabCanhBao(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        top_layout = QHBoxLayout()
        
        lbl_tieu_de = QLabel("⚠️ DANH SÁCH MẶT HÀNG SẮP HẾT")
        lbl_tieu_de.setStyleSheet("font-size: 28px; font-weight: bold; color: #c0392b;")
        
        # 1. THÊM BỘ LỌC THEO NHÀ PHÂN PHỐI
        self.cb_loc_npp = QComboBox()
        self.cb_loc_npp.setStyleSheet("font-size: 22px; padding: 6px; border: 2px solid #bdc3c7; border-radius: 6px;")
        self.cb_loc_npp.setMinimumWidth(250)
        self.cb_loc_npp.currentTextChanged.connect(self.loc_theo_npp)
        
        btn_copy_ds = QPushButton("📋 Copy phiếu đặt hàng")
        btn_copy_ds.setStyleSheet("""
            QPushButton {font-size: 22px; font-weight: bold; background-color: #3498db; color: white; padding: 12px 20px; border-radius: 6px;}
            QPushButton:hover {background-color: #2980b9;}
        """)
        btn_copy_ds.clicked.connect(self.copy_danh_sach)
        
        top_layout.addWidget(lbl_tieu_de)
        top_layout.addStretch()
        top_layout.addWidget(QLabel("Lọc NPP:", styleSheet="font-size: 22px; font-weight: bold;"))
        top_layout.addWidget(self.cb_loc_npp)
        top_layout.addWidget(btn_copy_ds)
        layout.addLayout(top_layout)

        # 2. CẬP NHẬT BẢNG LÊN 7 CỘT (THÊM MỨC TỐI THIỂU)
        self.bang = QTableWidget(0, 7)
        self.bang.setHorizontalHeaderLabels(["STT", "Tên Sản Phẩm", "Tồn Kho", "Mức Tối Thiểu", "Nhà Phân Phối", "Người Liên Hệ", "Số Điện Thoại"])
        self.bang.verticalHeader().setVisible(False)
        self.bang.verticalHeader().setDefaultSectionSize(55) # Cố định chiều cao dòng
        self.bang.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        
        self.bang.setStyleSheet("""
            QTableWidget { font-size: 24px; gridline-color: #bdc3c7; outline: 0;} 
            QHeaderView::section { background-color: #34495e; color: white; font-size: 22px; font-weight: bold; padding: 12px; border: 1px solid #bdc3c7;}
        """)
        self.bang.setAlternatingRowColors(True)

        header = self.bang.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)

        layout.addWidget(self.bang)
        self.setLayout(layout)
        self.tai_du_lieu()

    def tao_o_chu(self, text, can_giua=False, mau_do=False, mau_cam=False):
        lbl = QLabel(str(text))
        lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter if can_giua else Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        
        style = "font-size: 24px; padding: 6px 12px; background: transparent;"
        if mau_do: 
            style += " color: #c0392b; font-weight: bold;"
        elif mau_cam:
            style += " color: #d35400; font-weight: bold;"
        lbl.setStyleSheet(style)
        return lbl

    def tai_du_lieu(self):
        du_lieu = self.db.lay_danh_sach_canh_bao()
        self.bang.setRowCount(len(du_lieu))
        
        ds_npp = set() # Dùng set để lọc danh sách NPP không bị trùng
        
        for r, row in enumerate(du_lieu):
            self.bang.setCellWidget(r, 0, self.tao_o_chu(r + 1, can_giua=True))
            self.bang.setCellWidget(r, 1, self.tao_o_chu(row[0]))
            self.bang.setCellWidget(r, 2, self.tao_o_chu(row[1], can_giua=True, mau_do=True))
            self.bang.setCellWidget(r, 3, self.tao_o_chu(row[2], can_giua=True, mau_cam=True)) # Mức tối thiểu
            
            npp = row[3] or "Khách lẻ / Sale tự do"
            ds_npp.add(npp)
            
            self.bang.setCellWidget(r, 4, self.tao_o_chu(npp))
            self.bang.setCellWidget(r, 5, self.tao_o_chu(row[4] or ""))
            self.bang.setCellWidget(r, 6, self.tao_o_chu(row[5] or "", can_giua=True))
        
        # Đổ dữ liệu vào ComboBox lọc
        self.cb_loc_npp.blockSignals(True)
        self.cb_loc_npp.clear()
        self.cb_loc_npp.addItem("Tất cả NPP")
        self.cb_loc_npp.addItems(sorted(list(ds_npp)))
        self.cb_loc_npp.blockSignals(False)

    def loc_theo_npp(self, npp_chon):
        for r in range(self.bang.rowCount()):
            npp_trong_bang = self.bang.cellWidget(r, 4).text()
            if npp_chon == "Tất cả NPP" or npp_chon == npp_trong_bang:
                self.bang.setRowHidden(r, False)
            else:
                self.bang.setRowHidden(r, True)

    def copy_danh_sach(self):
        if self.bang.rowCount() == 0: return
        
        ds_copy = []
        for r in range(self.bang.rowCount()):
            # Chỉ copy những dòng đang được hiển thị (không bị ẩn bởi bộ lọc)
            if not self.bang.isRowHidden(r):
                ten_sp = self.bang.cellWidget(r, 1).text()
                ds_copy.append(f" {ten_sp}: ")
        
        if not ds_copy:
            QMessageBox.warning(self, "Trống", "Không có mặt hàng nào để copy!")
            return
            
        QApplication.clipboard().setText("\n".join(ds_copy))
        QMessageBox.information(self, "Đã Copy", "Đã tạo phiếu đặt hàng thành công!\nHãy mở Zalo dán (Ctrl+V) để gửi cho Sale.")