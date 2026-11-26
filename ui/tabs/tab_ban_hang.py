from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView, QCompleter, QDialog, QRadioButton, QApplication, QFormLayout
)
from PyQt6.QtCore import Qt, pyqtSignal, QStringListModel
from PyQt6.QtGui import QIntValidator, QShortcut, QKeySequence
from datetime import datetime
from utils.tien_ich import bo_dau_tieng_viet, CompleterKhongDau

# ==============================================================
# CỬA SỔ POPUP THANH TOÁN
# ==============================================================
class PopupThanhToan(QDialog):
    def __init__(self, tong_tien_hang, parent=None):
        super().__init__(parent)
        self.tong_tien_hang = tong_tien_hang
        self.setWindowTitle("Xác Nhận Thanh Toán")
        self.setMinimumSize(500, 400)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        
        layout = QVBoxLayout()
        form_layout = QFormLayout()
        
        css_lbl = "font-size: 24px; font-weight: bold; color: #2c3e50;"
        css_input = "font-size: 24px; padding: 10px; border: 2px solid #bdc3c7; border-radius: 6px;"
        
        # Dòng 1: Tổng tiền hàng (định dạng dấu chấm)
        chuoi_tien_hang = f"{self.tong_tien_hang:,.0f}".replace(',', '.')
        self.lbl_tien_hang = QLabel(f"{chuoi_tien_hang} VNĐ")
        self.lbl_tien_hang.setStyleSheet("font-size: 26px; font-weight: bold; color: #8e44ad;")
        
        # Dòng 2: Giảm giá / Bớt số lẻ
        self.txt_giam_gia = QLineEdit("0")
        self.txt_giam_gia.setStyleSheet(css_input)
        self.txt_giam_gia.textChanged.connect(self.tinh_toan_lai)
        
        # Dòng 3: Tổng cần thanh toán
        self.lbl_tong_thanh_toan = QLabel(f"{chuoi_tien_hang} VNĐ")
        self.lbl_tong_thanh_toan.setStyleSheet("font-size: 30px; font-weight: bold; color: #c0392b;")
        
        # Dòng 4: Phương thức
        pt_layout = QHBoxLayout()
        self.radio_tien_mat = QRadioButton("💵 Tiền Mặt")
        self.radio_tien_mat.setStyleSheet(css_lbl)
        self.radio_tien_mat.setChecked(True)
        
        self.radio_chuyen_khoan = QRadioButton("💳 Chuyển Khoản")
        self.radio_chuyen_khoan.setStyleSheet(css_lbl)
        
        self.radio_tien_mat.toggled.connect(self.doi_phuong_thuc)
        
        pt_layout.addWidget(self.radio_tien_mat)
        pt_layout.addWidget(self.radio_chuyen_khoan)
        
        # Dòng 5: Khách đưa (Chỉ hiện khi chọn tiền mặt)
        self.txt_khach_dua = QLineEdit()
        self.txt_khach_dua.setStyleSheet(css_input)
        self.txt_khach_dua.setPlaceholderText("Nhập số tiền khách đưa...")
        self.txt_khach_dua.textChanged.connect(self.tinh_toan_lai)
        
        # Dòng 6: Tiền thối
        self.lbl_tien_thoi = QLabel("0 VNĐ")
        self.lbl_tien_thoi.setStyleSheet("font-size: 26px; font-weight: bold; color: #27ae60;")
        
        form_layout.addRow(QLabel("Tổng tiền hàng:", styleSheet=css_lbl), self.lbl_tien_hang)
        form_layout.addRow(QLabel("Giảm giá (bớt lẻ):", styleSheet=css_lbl), self.txt_giam_gia)
        form_layout.addRow(QLabel("Khách cần trả:", styleSheet=css_lbl), self.lbl_tong_thanh_toan)
        form_layout.addRow(QLabel("Hình thức TT:", styleSheet=css_lbl), pt_layout)
        
        self.lbl_text_khach_dua = QLabel("Khách đưa:", styleSheet=css_lbl)
        self.lbl_text_tien_thoi = QLabel("Tiền thối lại:", styleSheet=css_lbl)
        form_layout.addRow(self.lbl_text_khach_dua, self.txt_khach_dua)
        form_layout.addRow(self.lbl_text_tien_thoi, self.lbl_tien_thoi)
        
        layout.addLayout(form_layout)
        
        # Nút xác nhận
        btn_layout = QHBoxLayout()
        btn_huy = QPushButton("Hủy")
        btn_huy.setStyleSheet("font-size: 24px; background-color: #ecf0f1; padding: 12px; border-radius: 6px;")
        btn_huy.clicked.connect(self.reject)
        
        self.btn_xac_nhan = QPushButton("✅ HOÀN TẤT THANH TOÁN")
        self.btn_xac_nhan.setStyleSheet("font-size: 24px; font-weight: bold; background-color: #27ae60; color: white; padding: 12px; border-radius: 6px;")
        self.btn_xac_nhan.clicked.connect(self.accept)
        
        btn_layout.addWidget(btn_huy)
        btn_layout.addWidget(self.btn_xac_nhan)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        self.tinh_toan_lai()

    def doi_phuong_thuc(self):
        la_tien_mat = self.radio_tien_mat.isChecked()
        self.txt_khach_dua.setVisible(la_tien_mat)
        self.lbl_tien_thoi.setVisible(la_tien_mat)
        self.lbl_text_khach_dua.setVisible(la_tien_mat)
        self.lbl_text_tien_thoi.setVisible(la_tien_mat)
        self.tinh_toan_lai()

    def tinh_toan_lai(self):
        try:
            giam_gia_str = self.txt_giam_gia.text().replace('.', '').strip()
            giam_gia = float(giam_gia_str) if giam_gia_str else 0
        except ValueError:
            giam_gia = 0
            
        khach_can_tra = self.tong_tien_hang - giam_gia
        chuoi_khach_can_tra = f"{khach_can_tra:,.0f}".replace(',', '.')
        self.lbl_tong_thanh_toan.setText(f"{chuoi_khach_can_tra} VNĐ")
        
        if self.radio_tien_mat.isChecked():
            try:
                khach_dua_str = self.txt_khach_dua.text().replace('.', '').strip()
                khach_dua = float(khach_dua_str) if khach_dua_str else 0
            except ValueError:
                khach_dua = 0
                
            tien_thoi = khach_dua - khach_can_tra
            if tien_thoi >= 0:
                chuoi_tien_thoi = f"{tien_thoi:,.0f}".replace(',', '.')
                self.lbl_tien_thoi.setText(f"{chuoi_tien_thoi} VNĐ")
                self.lbl_tien_thoi.setStyleSheet("font-size: 26px; font-weight: bold; color: #27ae60;")
                self.btn_xac_nhan.setEnabled(True)
            else:
                self.lbl_tien_thoi.setText("Khách đưa chưa đủ!")
                self.lbl_tien_thoi.setStyleSheet("font-size: 24px; color: #c0392b;")
                self.btn_xac_nhan.setEnabled(False)
        else:
            self.btn_xac_nhan.setEnabled(True)

    def lay_thong_tin_chot(self):
        pttt = "Tiền mặt" if self.radio_tien_mat.isChecked() else "Chuyển khoản"
        try:
            gg = float(self.txt_giam_gia.text().replace('.', ''))
        except: gg = 0
        
        return pttt, gg, self.tong_tien_hang - gg


# ==============================================================
# TAB BÁN HÀNG CHÍNH
# ==============================================================
class TabBanHang(QWidget):
    yeu_cau_lam_moi = pyqtSignal()

    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        css_input = "font-size: 24px; padding: 12px; border: 2px solid #3498db; border-radius: 6px;"

        tim_kiem_layout = QHBoxLayout()
        lbl_tim_kiem = QLabel("Sản phẩm:")
        lbl_tim_kiem.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        
        self.txt_tim_kiem = QLineEdit()
        self.txt_tim_kiem.setStyleSheet(css_input)
        self.txt_tim_kiem.setPlaceholderText("Tít mã vạch hoặc gõ tên SP rồi nhấn Enter...")
        self.txt_tim_kiem.returnPressed.connect(self.xu_ly_them_gio)
        
        # Đã cập nhật thành CompleterKhongDau
        self.completer = CompleterKhongDau([], self)
        # Thêm min-height để các dòng cao lên, không bị cắt chân chữ
        self.completer.popup().setStyleSheet("""
            QListView { font-size: 24px; background-color: white; }
            QListView::item { min-height: 45px; padding-left: 10px; }
            QListView::item:selected { background-color: #3498db; color: white; }
        """)
        self.completer.popup().setMinimumWidth(600)
        self.txt_tim_kiem.setCompleter(self.completer)

        lbl_sl = QLabel("SL:")
        lbl_sl.setStyleSheet("font-size: 24px; font-weight: bold;")
        self.txt_so_luong = QLineEdit("1")
        self.txt_so_luong.setStyleSheet(css_input)
        self.txt_so_luong.setFixedWidth(80)
        self.txt_so_luong.setValidator(QIntValidator(1, 10000, self))
        self.txt_so_luong.returnPressed.connect(self.xu_ly_them_gio)
        
        self.btn_them = QPushButton("🛒 Thêm vào giỏ")
        self.btn_them.setStyleSheet("""
            QPushButton {font-size: 24px; font-weight: bold; background-color: #f1c40f; color: #2c3e50; padding: 12px 20px; border-radius: 6px;}
            QPushButton:hover {background-color: #f39c12;}
        """)
        self.btn_them.clicked.connect(self.xu_ly_them_gio)

        tim_kiem_layout.addWidget(lbl_tim_kiem)
        tim_kiem_layout.addWidget(self.txt_tim_kiem, stretch=1)
        tim_kiem_layout.addWidget(lbl_sl)
        tim_kiem_layout.addWidget(self.txt_so_luong)
        tim_kiem_layout.addWidget(self.btn_them)
        layout.addLayout(tim_kiem_layout)

        self.bang = QTableWidget(0, 6)
        self.bang.setHorizontalHeaderLabels(["ID", "Tên Sản Phẩm", "Đơn Giá", "Số Lượng", "Thành Tiền", "Thao Tác"])
        self.bang.setColumnHidden(0, True) 
        self.bang.verticalHeader().setVisible(False)
        self.bang.verticalHeader().setDefaultSectionSize(60)
        
        # Tắt chế độ bôi xám toàn bộ dòng/ô khi click chuột
        self.bang.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        
        # Thêm outline: 0 và CSS xóa màu nền selected để bảng luôn sạch sẽ
        self.bang.setStyleSheet("""
            QTableWidget { font-size: 24px; gridline-color: #bdc3c7; outline: 0;} 
            QHeaderView::section { background-color: #34495e; color: white; font-size: 22px; font-weight: bold; padding: 12px;}
            QTableWidget::item:selected { background-color: transparent; color: black; }
        """)
        self.bang.setAlternatingRowColors(True)
        self.bang.cellChanged.connect(self.xu_ly_sua_so_luong)

        header = self.bang.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.bang)

        thanh_toan_layout = QHBoxLayout()
        self.lbl_tong_tien = QLabel("Tổng tiền: 0 đ")
        self.lbl_tong_tien.setStyleSheet("font-size: 35px; font-weight: bold; color: #c0392b;")
        
        self.btn_thanh_toan = QPushButton("💳 XÁC NHẬN THANH TOÁN (F12)")
        self.btn_thanh_toan.setStyleSheet("""
            QPushButton {font-size: 28px; font-weight: bold; background-color: #27ae60; color: white; padding: 15px 40px; border-radius: 8px;}
            QPushButton:hover {background-color: #2ecc71;}
        """)
        self.btn_thanh_toan.clicked.connect(self.hien_thi_popup_thanh_toan)

        thanh_toan_layout.addWidget(self.lbl_tong_tien)
        thanh_toan_layout.addStretch()
        thanh_toan_layout.addWidget(self.btn_thanh_toan)
        layout.addLayout(thanh_toan_layout)

        # Phím tắt F12
        phim_tat_f12 = QShortcut(QKeySequence(Qt.Key.Key_F12), self)
        phim_tat_f12.activated.connect(self.hien_thi_popup_thanh_toan)

        self.setLayout(layout)
        self.tai_du_lieu()

    def tai_du_lieu(self):
        ds_sp = self.db.lay_danh_sach_ten_san_pham()
        # Đã đổi hàm setModel thành hàm tự viết trong class CompleterKhongDau
        self.completer.cap_nhat_danh_sach(ds_sp)
        self.txt_tim_kiem.setFocus()

    def tao_o_chu(self, text, can_giua=False, cho_phep_sua=False):
        item = QTableWidgetItem(str(text))
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter if can_giua else Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        if not cho_phep_sua:
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        return item

    def xu_ly_them_gio(self):
        tu_khoa = self.txt_tim_kiem.text().strip()
        sl_them_str = self.txt_so_luong.text().strip()
        
        if not tu_khoa or not sl_them_str: return
        sl_them = int(sl_them_str)

        sp = self.db.lay_thong_tin_sp_ban_hang(tu_khoa)

        if not sp:
            QMessageBox.warning(self, "Lỗi", "Không tìm thấy sản phẩm!")
            self.txt_tim_kiem.selectAll()
            return

        sp_id, ten_sp, gia_ban, ton_kho_thuc_te = sp
        gia_ban = gia_ban if gia_ban else 0

        for r in range(self.bang.rowCount()):
            if self.bang.item(r, 0).text() == str(sp_id):
                sl_hien_tai = int(self.bang.item(r, 3).text())
                sl_moi = sl_hien_tai + sl_them
                
                if sl_moi > ton_kho_thuc_te:
                    QMessageBox.warning(self, "Cảnh báo", f"Trong kho chỉ còn {ton_kho_thuc_te} {ten_sp}!")
                    self.txt_tim_kiem.clear()
                    return
                
                self.bang.item(r, 3).setText(str(sl_moi))
                self.txt_tim_kiem.clear()
                self.txt_so_luong.setText("1")
                return

        if ton_kho_thuc_te < sl_them:
            QMessageBox.warning(self, "Không đủ hàng", f"Trong kho chỉ còn {ton_kho_thuc_te} {ten_sp}!")
            self.txt_tim_kiem.clear()
            return

        self.bang.blockSignals(True)
        r = self.bang.rowCount()
        self.bang.insertRow(r)
        
        item_id = self.tao_o_chu(sp_id)
        item_id.setData(Qt.ItemDataRole.UserRole, ton_kho_thuc_te) 
        
        self.bang.setItem(r, 0, item_id)
        self.bang.setItem(r, 1, self.tao_o_chu(ten_sp))
        
        chuoi_gia_ban = f"{gia_ban:,.0f}".replace(',', '.')
        self.bang.setItem(r, 2, self.tao_o_chu(chuoi_gia_ban))
        self.bang.setItem(r, 3, self.tao_o_chu(str(sl_them), can_giua=True, cho_phep_sua=True))
        
        chuoi_thanh_tien = f"{sl_them * gia_ban:,.0f}".replace(',', '.')
        self.bang.setItem(r, 4, self.tao_o_chu(chuoi_thanh_tien))
        
        btn_xoa = QPushButton("❌")
        btn_xoa.setStyleSheet("font-size: 20px; background-color: #e74c3c; color: white; border-radius: 4px; padding: 8px;")
        btn_xoa.clicked.connect(lambda _, row=r: self.xoa_dong(row))
        self.bang.setCellWidget(r, 5, btn_xoa)

        self.bang.blockSignals(False)
        self.cap_nhat_tong_tien()
        
        self.txt_tim_kiem.clear()
        self.txt_so_luong.setText("1")
        self.txt_tim_kiem.setFocus()

    def xu_ly_sua_so_luong(self, row, col):
        if col != 3: return
        
        self.bang.blockSignals(True)
        try:
            sl_str = self.bang.item(row, 3).text()
            sl_moi = int(sl_str)
            
            ton_kho_thuc_te = self.bang.item(row, 0).data(Qt.ItemDataRole.UserRole)
            
            if sl_moi > ton_kho_thuc_te:
                QMessageBox.warning(self, "Vượt tồn kho", f"Trong kho chỉ có tối đa {ton_kho_thuc_te} đơn vị.")
                self.bang.item(row, 3).setText(str(ton_kho_thuc_te))
                sl_moi = ton_kho_thuc_te
            elif sl_moi <= 0:
                sl_moi = 1
                self.bang.item(row, 3).setText("1")
                
            gia_ban = float(self.bang.item(row, 2).text().replace('.', ''))
            thanh_tien = sl_moi * gia_ban
            chuoi_thanh_tien = f"{thanh_tien:,.0f}".replace(',', '.')
            self.bang.item(row, 4).setText(chuoi_thanh_tien)
            
        except ValueError:
            self.bang.item(row, 3).setText("1")
            gia_ban = float(self.bang.item(row, 2).text().replace('.', ''))
            chuoi_gia_ban = f"{gia_ban:,.0f}".replace(',', '.')
            self.bang.item(row, 4).setText(chuoi_gia_ban)
            
        self.bang.blockSignals(False)
        self.cap_nhat_tong_tien()

    def xoa_dong(self, row):
        self.bang.removeRow(row)
        for r in range(self.bang.rowCount()):
            btn = self.bang.cellWidget(r, 5)
            btn.clicked.disconnect()
            btn.clicked.connect(lambda _, curr_row=r: self.xoa_dong(curr_row))
        self.cap_nhat_tong_tien()

    def cap_nhat_tong_tien(self):
        tong = 0
        for r in range(self.bang.rowCount()):
            thanh_tien = float(self.bang.item(r, 4).text().replace('.', ''))
            tong += thanh_tien
        chuoi_tong = f"{tong:,.0f}".replace(',', '.')
        self.lbl_tong_tien.setText(f"Tổng tiền: {chuoi_tong} đ")

    def hien_thi_popup_thanh_toan(self):
        if self.bang.rowCount() == 0:
            QMessageBox.warning(self, "Giỏ hàng trống", "Chưa có sản phẩm nào trong giỏ!")
            return
            
        tong_tien_hang = float(self.lbl_tong_tien.text().replace('Tổng tiền: ', '').replace(' đ', '').replace('.', ''))
        popup = PopupThanhToan(tong_tien_hang, self)
        
        if popup.exec():
            pttt, tien_giam_gia, tong_tien_chot = popup.lay_thong_tin_chot()
            self.thuc_thi_luu_database(pttt, tien_giam_gia, tong_tien_chot)

    def thuc_thi_luu_database(self, pttt, tien_giam_gia, tong_tien_chot):
        danh_sach_hang = []
        text_zalo = f"HÓA ĐƠN MUA HÀNG - {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
        text_zalo += "-"*30 + "\n"
        
        for r in range(self.bang.rowCount()):
            mon = {
                'id_sp': int(self.bang.item(r, 0).text()),
                'so_luong': int(self.bang.item(r, 3).text()),
                'gia_ban': float(self.bang.item(r, 2).text().replace('.', '')),
                'thanh_tien': float(self.bang.item(r, 4).text().replace('.', ''))
            }
            danh_sach_hang.append(mon)
            
            ten_sp = self.bang.item(r, 1).text()
            chuoi_tt = f"{mon['thanh_tien']:,.0f}".replace(',', '.')
            text_zalo += f"• {ten_sp}  x{mon['so_luong']}   = {chuoi_tt}đ\n"
            
        thanh_cong, msg = self.db.nghiep_vu_ban_hang(tong_tien_chot, danh_sach_hang, pttt, tien_giam_gia)
        
        if thanh_cong:
            text_zalo += "-"*30 + "\n"
            if tien_giam_gia > 0:
                chuoi_gg = f"{tien_giam_gia:,.0f}".replace(',', '.')
                text_zalo += f"Giảm giá: -{chuoi_gg}đ\n"
            
            chuoi_tong_chot = f"{tong_tien_chot:,.0f}".replace(',', '.')
            text_zalo += f"TỔNG CỘNG: {chuoi_tong_chot}đ\n({pttt})"
            
            traloi = QMessageBox.question(
                self, "Thanh Toán Thành Công", 
                "Giao dịch đã được lưu và trừ kho thành công!\n\nBạn có muốn COPY hóa đơn để gửi Zalo cho khách không?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if traloi == QMessageBox.StandardButton.Yes:
                QApplication.clipboard().setText(text_zalo)
                QMessageBox.information(self, "Đã Copy", "Hóa đơn đã được đưa vào bộ nhớ.\nHãy mở Zalo và dán (Ctrl+V)!")
                
            self.bang.setRowCount(0)
            self.cap_nhat_tong_tien()
            self.txt_tim_kiem.setFocus()
            self.yeu_cau_lam_moi.emit()
        else:
            QMessageBox.critical(self, "Lỗi Database", msg)