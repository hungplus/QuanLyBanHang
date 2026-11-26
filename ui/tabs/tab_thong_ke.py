from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
    QComboBox, QDateEdit, QDialog, QFormLayout
)
from PyQt6.QtCore import Qt, QDate, pyqtSignal
from PyQt6.QtGui import QColor, QFont
from datetime import datetime, timedelta

# ==============================================================
# POPUP: XEM CHI TIẾT HÓA ĐƠN
# ==============================================================
class PopupChiTietHoaDon(QDialog):
    def __init__(self, db_manager, id_hd, thoi_gian, tong_tien, pttt, gg, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Chi Tiết Hóa Đơn #{id_hd}")
        self.setFixedSize(650, 450)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)

        layout = QVBoxLayout()
        
        # Phần Header thông tin chung
        header_layout = QFormLayout()
        css_lbl = "font-size: 20px; color: #2c3e50; font-weight: bold;"
        
        chuoi_tong = f"{tong_tien:,.0f}".replace(',', '.')
        header_layout.addRow(QLabel("Thời gian:", styleSheet=css_lbl), QLabel(thoi_gian, styleSheet="font-size: 20px;"))
        header_layout.addRow(QLabel("Thanh toán:", styleSheet=css_lbl), QLabel(f"{chuoi_tong} VNĐ ({pttt})", styleSheet="font-size: 20px; color: #c0392b; font-weight: bold;"))
        layout.addLayout(header_layout)

        # Bảng mặt hàng
        bang = QTableWidget()
        bang.setColumnCount(4)
        bang.setHorizontalHeaderLabels(["Tên Mặt Hàng", "SL", "Đơn Giá", "Thành Tiền"])
        bang.verticalHeader().setVisible(False)
        bang.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        bang.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        bang.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        bang.setStyleSheet("""
            QTableWidget { font-size: 18px; gridline-color: #bdc3c7;} 
            QHeaderView::section { background-color: #34495e; color: white; font-size: 18px; font-weight: bold; padding: 8px;}
        """)
        bang.setAlternatingRowColors(True)
        
        header = bang.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)

        du_lieu = db_manager.lay_chi_tiet_hoa_don(id_hd)
        bang.setRowCount(len(du_lieu))
        
        for r, row in enumerate(du_lieu):
            ten_sp, sl, gia_ban, thanh_tien = row
            
            bang.setItem(r, 0, QTableWidgetItem(ten_sp))
            
            item_sl = QTableWidgetItem(str(sl))
            item_sl.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            bang.setItem(r, 1, item_sl)
            
            chuoi_gia = f"{gia_ban:,.0f}".replace(',', '.')
            item_gia = QTableWidgetItem(chuoi_gia)
            item_gia.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            bang.setItem(r, 2, item_gia)
            
            chuoi_tt = f"{thanh_tien:,.0f}".replace(',', '.')
            item_tt = QTableWidgetItem(chuoi_tt)
            item_tt.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            item_tt.setForeground(QColor("#27ae60"))
            bang.setItem(r, 3, item_tt)

        layout.addWidget(bang)
        
        btn_dong = QPushButton("Đóng")
        btn_dong.setStyleSheet("font-size: 20px; font-weight: bold; background-color: #ecf0f1; padding: 10px;")
        btn_dong.clicked.connect(self.accept)
        layout.addWidget(btn_dong)
        
        self.setLayout(layout)


# ==============================================================
# GIAO DIỆN CHÍNH TAB BÁO CÁO DOANH THU
# ==============================================================
class TabThongKe(QWidget):
    yeu_cau_lam_moi = pyqtSignal()

    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        css_input = "font-size: 20px; padding: 8px; border: 1px solid #bdc3c7; border-radius: 4px;"
        css_lbl_loc = "font-size: 20px; font-weight: bold;"

        # --- 1. KHU VỰC BỘ LỌC THỜI GIAN & PHƯƠNG THỨC THANH TOÁN ---
        filter_layout = QHBoxLayout()
        
        lbl_tieu_de = QLabel("📊 BÁO CÁO DOANH THU")
        lbl_tieu_de.setStyleSheet("font-size: 26px; font-weight: bold; color: #2980b9;")
        
        self.cb_moc_tg = QComboBox()
        self.cb_moc_tg.addItems(["Hôm nay", "Tuần này", "Tháng này", "Năm nay", "Tùy chỉnh..."])
        self.cb_moc_tg.setStyleSheet(css_input)
        self.cb_moc_tg.currentIndexChanged.connect(self.thay_doi_moc_thoi_gian)
        
        # MỚI: Bộ lọc theo phương thức thanh toán
        self.cb_pttt = QComboBox()
        self.cb_pttt.addItems(["Tất cả", "Tiền mặt", "Chuyển khoản"])
        self.cb_pttt.setStyleSheet(css_input)
        self.cb_pttt.currentIndexChanged.connect(self.tai_du_lieu)
        
        self.date_tu = QDateEdit()
        self.date_tu.setCalendarPopup(True)
        self.date_tu.setStyleSheet(css_input)
        
        self.date_den = QDateEdit()
        self.date_den.setCalendarPopup(True)
        self.date_den.setStyleSheet(css_input)
        
        btn_xem = QPushButton("🔍 Lọc Dữ Liệu")
        btn_xem.setStyleSheet("""
            QPushButton {font-size: 20px; font-weight: bold; background-color: #34495e; color: white; padding: 8px 15px; border-radius: 4px;}
            QPushButton:hover {background-color: #2c3e50;}
        """)
        btn_xem.clicked.connect(self.tai_du_lieu)

        filter_layout.addWidget(lbl_tieu_de)
        filter_layout.addStretch()
        filter_layout.addWidget(QLabel("Mốc TG:", styleSheet=css_lbl_loc))
        filter_layout.addWidget(self.cb_moc_tg)
        filter_layout.addWidget(QLabel("TT:", styleSheet=css_lbl_loc))
        filter_layout.addWidget(self.cb_pttt)
        filter_layout.addWidget(QLabel("Từ:", styleSheet=css_lbl_loc))
        filter_layout.addWidget(self.date_tu)
        filter_layout.addWidget(QLabel("Đến:", styleSheet=css_lbl_loc))
        filter_layout.addWidget(self.date_den)
        filter_layout.addWidget(btn_xem)
        layout.addLayout(filter_layout)

        # --- 2. KHU VỰC CHỈ SỐ TỔNG QUAN (5 THẺ KPI ĐỐI SOÁT DÒNG TIỀN) ---
        kpi_layout = QHBoxLayout()
        
        self.lbl_kpi_doanh_thu = self.tao_kpi_card("TỔNG DOANH THU", "0 đ", "#27ae60")
        self.lbl_kpi_tien_mat = self.tao_kpi_card("💵 TIỀN MẶT (KÉT)", "0 đ", "#16a085")
        self.lbl_kpi_chuyen_khoan = self.tao_kpi_card("💳 CHUYỂN KHOẢN", "0 đ", "#2980b9")
        self.lbl_kpi_don_hang = self.tao_kpi_card("SỐ ĐƠN HÀNG", "0 đơn", "#8e44ad")
        self.lbl_kpi_giam_gia = self.tao_kpi_card("TỔNG GIẢM GIÁ", "0 đ", "#e67e22")
        
        kpi_layout.addWidget(self.lbl_kpi_doanh_thu)
        kpi_layout.addWidget(self.lbl_kpi_tien_mat)
        kpi_layout.addWidget(self.lbl_kpi_chuyen_khoan)
        kpi_layout.addWidget(self.lbl_kpi_don_hang)
        kpi_layout.addWidget(self.lbl_kpi_giam_gia)
        layout.addLayout(kpi_layout)

        # --- 3. BẢNG LIỆT KÊ HÓA ĐƠN ---
        self.bang_hd = QTableWidget(0, 5)
        self.bang_hd.setHorizontalHeaderLabels(["Mã HĐ", "Thời Gian", "Tổng Tiền", "Phương Thức", "Giảm Giá"])
        self.bang_hd.verticalHeader().setVisible(False)
        
        # Giữ nguyên cấu hình tắt bôi màu khi click
        self.bang_hd.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.bang_hd.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.bang_hd.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        
        self.bang_hd.setStyleSheet("""
            QTableWidget { font-size: 22px; gridline-color: #bdc3c7; outline: 0;} 
            QHeaderView::section { background-color: #3498db; color: white; font-size: 20px; font-weight: bold; padding: 10px;}
            QTableWidget::item:selected { background-color: transparent; color: black; }
        """)
        self.bang_hd.setAlternatingRowColors(True)
        self.bang_hd.cellDoubleClicked.connect(self.xem_chi_tiet)

        header = self.bang_hd.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.bang_hd)
        
        huong_dan = QLabel("💡 <i>Nhấp đúp chuột vào 1 dòng hóa đơn để xem chi tiết các mặt hàng khách đã mua.</i>")
        huong_dan.setStyleSheet("color: #7f8c8d; font-size: 16px;")
        layout.addWidget(huong_dan)

        self.setLayout(layout)
        
        # Đặt mặc định là Hôm nay và tải dữ liệu
        self.thay_doi_moc_thoi_gian()

    def tao_kpi_card(self, tieu_de, gia_tri, mau_sac):
        lbl = QLabel(
            f"<div style='text-align: center;'>"
            f"<span style='font-size: 16px; color: #7f8c8d; font-weight: bold;'>{tieu_de}</span><br/>"
            f"<span style='font-size: 28px; font-weight: bold; color: {mau_sac};'>{gia_tri}</span>"
            f"</div>"
        )
        lbl.setStyleSheet(f"background-color: white; border: 2px solid {mau_sac}; border-radius: 8px; padding: 12px;")
        return lbl

    def cap_nhat_kpi_card(self, lbl, tieu_de, gia_tri, mau_sac):
        lbl.setText(
            f"<div style='text-align: center;'>"
            f"<span style='font-size: 16px; color: #7f8c8d; font-weight: bold;'>{tieu_de}</span><br/>"
            f"<span style='font-size: 28px; font-weight: bold; color: {mau_sac};'>{gia_tri}</span>"
            f"</div>"
        )

    def thay_doi_moc_thoi_gian(self):
        lua_chon = self.cb_moc_tg.currentText()
        hom_nay = datetime.now().date()
        
        cho_phep_chon_tay = (lua_chon == "Tùy chỉnh...")
        self.date_tu.setEnabled(cho_phep_chon_tay)
        self.date_den.setEnabled(cho_phep_chon_tay)
        
        if lua_chon == "Hôm nay":
            tu_ngay = hom_nay
            den_ngay = hom_nay
        elif lua_chon == "Tuần này":
            tu_ngay = hom_nay - timedelta(days=hom_nay.weekday()) # Thứ 2 đầu tuần
            den_ngay = hom_nay
        elif lua_chon == "Tháng này":
            tu_ngay = hom_nay.replace(day=1)
            den_ngay = hom_nay
        elif lua_chon == "Năm nay":
            tu_ngay = hom_nay.replace(month=1, day=1)
            den_ngay = hom_nay
        else:
            return
            
        self.date_tu.setDate(QDate(tu_ngay.year, tu_ngay.month, tu_ngay.day))
        self.date_den.setDate(QDate(den_ngay.year, den_ngay.month, den_ngay.day))
        self.tai_du_lieu()

    def tai_du_lieu(self):
        str_tu = self.date_tu.date().toString("yyyy-MM-dd")
        str_den = self.date_den.date().toString("yyyy-MM-dd")
        pttt_loc = self.cb_pttt.currentText()
        
        tong_ket, danh_sach = self.db.lay_bao_cao_doanh_thu(str_tu, str_den, pttt_loc)
        
        # 1. Cập nhật 5 khối KPI
        so_don = tong_ket[0] or 0
        doanh_thu = tong_ket[1] or 0
        giam_gia = tong_ket[2] or 0
        tien_mat = tong_ket[3] or 0
        chuyen_khoan = tong_ket[4] or 0
        
        chuoi_dt = f"{doanh_thu:,.0f}".replace(',', '.')
        chuoi_tm = f"{tien_mat:,.0f}".replace(',', '.')
        chuoi_ck = f"{chuyen_khoan:,.0f}".replace(',', '.')
        chuoi_gg = f"{giam_gia:,.0f}".replace(',', '.')
        
        self.cap_nhat_kpi_card(self.lbl_kpi_doanh_thu, "TỔNG DOANH THU", f"{chuoi_dt} đ", "#27ae60")
        self.cap_nhat_kpi_card(self.lbl_kpi_tien_mat, "💵 TIỀN MẶT (KÉT)", f"{chuoi_tm} đ", "#16a085")
        self.cap_nhat_kpi_card(self.lbl_kpi_chuyen_khoan, "💳 CHUYỂN KHOẢN", f"{chuoi_ck} đ", "#2980b9")
        self.cap_nhat_kpi_card(self.lbl_kpi_don_hang, "SỐ ĐƠN HÀNG", f"{so_don} đơn", "#8e44ad")
        self.cap_nhat_kpi_card(self.lbl_kpi_giam_gia, "TỔNG GIẢM GIÁ", f"{chuoi_gg} đ", "#e67e22")
        
        # 2. Cập nhật Bảng danh sách
        self.bang_hd.setRowCount(len(danh_sach))
        for r, row in enumerate(danh_sach):
            id_hd, tg, tong_tien, pttt, gg = row
            
            item_id = QTableWidgetItem(f"#{id_hd}")
            item_id.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_id.setData(Qt.ItemDataRole.UserRole, id_hd)
            self.bang_hd.setItem(r, 0, item_id)
            
            self.bang_hd.setItem(r, 1, QTableWidgetItem(tg))
            
            chuoi_tong = f"{tong_tien:,.0f}".replace(',', '.')
            item_tong = QTableWidgetItem(chuoi_tong)
            item_tong.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
            item_tong.setForeground(QColor("#27ae60"))
            self.bang_hd.setItem(r, 2, item_tong)
            
            item_pt = QTableWidgetItem(pttt)
            item_pt.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if pttt == "Chuyển khoản":
                item_pt.setForeground(QColor("#2980b9"))
                font_pt = QFont()
                font_pt.setBold(True)
                item_pt.setFont(font_pt)
            self.bang_hd.setItem(r, 3, item_pt)
            
            chuoi_giam = f"{gg:,.0f}".replace(',', '.')
            item_giam = QTableWidgetItem(chuoi_giam)
            item_giam.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
            self.bang_hd.setItem(r, 4, item_giam)

    def xem_chi_tiet(self, row, column):
        id_hd = self.bang_hd.item(row, 0).data(Qt.ItemDataRole.UserRole)
        tg = self.bang_hd.item(row, 1).text()
        tong_tien = float(self.bang_hd.item(row, 2).text().replace('.', ''))
        pttt = self.bang_hd.item(row, 3).text()
        gg = float(self.bang_hd.item(row, 4).text().replace('.', ''))
        
        popup = PopupChiTietHoaDon(self.db, id_hd, tg, tong_tien, pttt, gg, self)
        popup.exec()