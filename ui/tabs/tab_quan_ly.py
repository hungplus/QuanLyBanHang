from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialog, QFormLayout, QComboBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIntValidator, QColor
from utils.tien_ich import bo_dau_tieng_viet
import sqlite3

# ==============================================================
# CỬA SỔ POPUP SỬA THÔNG TIN SẢN PHẨM
# ==============================================================
class PopupSuaSP(QDialog):
    def __init__(self, db_manager, sp_id, sp_ten, sp_ton, sp_ton_toithieu, sp_gia_von, sp_gia_ban, id_npp_hien_tai, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.sp_id = sp_id
        self.setWindowTitle("Sửa Thông Tin Sản Phẩm")
        
        self.setMinimumSize(550, 500)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self.setStyleSheet("QLabel { font-size: 20px; font-weight: bold; color: #2c3e50; }")

        layout = QVBoxLayout()
        form_layout = QFormLayout()
        css_input = "font-size: 22px; padding: 10px; border: 2px solid #bdc3c7; border-radius: 6px;"

        self.txt_ten_sp = QLineEdit(sp_ten)
        self.txt_ten_sp.setStyleSheet(css_input)

        self.txt_ton_kho = QLineEdit(str(sp_ton))
        self.txt_ton_kho.setStyleSheet(css_input)
        self.txt_ton_kho.setValidator(QIntValidator(0, 100000, self))

        self.txt_ton_toithieu = QLineEdit(str(sp_ton_toithieu))
        self.txt_ton_toithieu.setStyleSheet(css_input)
        self.txt_ton_toithieu.setValidator(QIntValidator(0, 100000, self))

        self.txt_gia_von = QLineEdit(str(sp_gia_von))
        self.txt_gia_von.setStyleSheet(css_input)
        
        self.txt_gia_ban = QLineEdit(str(sp_gia_ban))
        self.txt_gia_ban.setStyleSheet(css_input)

        self.cb_npp = QComboBox()
        self.cb_npp.setStyleSheet(css_input)
        self.cb_npp.addItem("Khách lẻ / Sale tự do", None)
        
        self.db.cursor.execute("SELECT id, ten_npp, ten_sale FROM Nha_Phan_Phoi WHERE trang_thai = 1")
        danh_sach_npp = self.db.cursor.fetchall()
        
        chi_muc_chon = 0
        for idx, row in enumerate(danh_sach_npp, start=1):
            npp_id, npp_ten, sale_ten = row
            chuoi_hien_thi = f"{npp_ten} - {sale_ten}" if sale_ten else npp_ten
            self.cb_npp.addItem(chuoi_hien_thi, npp_id)
            if npp_id == id_npp_hien_tai:
                chi_muc_chon = idx
                
        self.cb_npp.setCurrentIndex(chi_muc_chon)

        form_layout.addRow("Tên Sản Phẩm:", self.txt_ten_sp)
        form_layout.addRow("Tồn Kho:", self.txt_ton_kho)
        form_layout.addRow("Mức Tối Thiểu:", self.txt_ton_toithieu)
        form_layout.addRow("Giá Vốn:", self.txt_gia_von)
        form_layout.addRow("Giá Bán:", self.txt_gia_ban)
        form_layout.addRow("Đổi Người Bán:", self.cb_npp)
        layout.addLayout(form_layout)

        btn_layout = QHBoxLayout()
        
        btn_huy = QPushButton("Hủy")
        btn_huy.setStyleSheet("""
            QPushButton {font-size: 22px; font-weight: bold; background-color: #ecf0f1; color: #2c3e50; padding: 12px 20px; border: 2px solid #bdc3c7; border-radius: 6px;}
            QPushButton:hover {background-color: #bdc3c7;}
        """)
        btn_huy.clicked.connect(self.reject)

        btn_luu = QPushButton("💾 CẬP NHẬT")
        btn_luu.setStyleSheet("""
            QPushButton {font-size: 22px; font-weight: bold; background-color: #f39c12; color: white; padding: 12px 20px; border: 2px solid #e67e22; border-radius: 6px;}
            QPushButton:hover {background-color: #e67e22;}
        """)
        btn_luu.clicked.connect(self.xu_ly_luu)

        btn_layout.addWidget(btn_huy)
        btn_layout.addWidget(btn_luu)
        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def xu_ly_luu(self):
        ten_moi = self.txt_ten_sp.text().strip()
        ton_moi = self.txt_ton_kho.text().strip()
        ton_toithieu_str = self.txt_ton_toithieu.text().strip()
        gia_von_str = self.txt_gia_von.text().strip().replace(',', '.')
        gia_ban_str = self.txt_gia_ban.text().strip().replace(',', '.')
        id_npp_moi = self.cb_npp.currentData()

        if not ten_moi or not ton_moi:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đủ Tên và Tồn kho!")
            return

        try:
            ton_toithieu = int(ton_toithieu_str) if ton_toithieu_str else 5
            gia_von = float(gia_von_str) if gia_von_str else 0.0
            gia_ban = float(gia_ban_str) if gia_ban_str else 0.0

            self.db.cursor.execute(
                "UPDATE San_Pham SET ten_sp = ?, ton_kho = ?, ton_toithieu = ?, gia_von = ?, gia_ban = ?, id_npp = ? WHERE id = ?",
                (ten_moi, int(ton_moi), ton_toithieu, gia_von, gia_ban, id_npp_moi, self.sp_id)
            )
            self.db.conn.commit()
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể cập nhật: {e}")

# ==============================================================
# GIAO DIỆN CHÍNH TAB QUẢN LÝ KHO
# ==============================================================
class TabQuanLy(QWidget):
    yeu_cau_lam_moi = pyqtSignal()

    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        lbl_tieu_de = QLabel("⚙️ QUẢN LÝ DANH MỤC HÀNG HÓA")
        lbl_tieu_de.setStyleSheet("font-size: 28px; font-weight: bold; color: #8e44ad; margin-bottom: 10px;")
        lbl_tieu_de.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_tieu_de)

        toolbar_layout = QHBoxLayout()

        self.txt_tim_kiem = QLineEdit()
        self.txt_tim_kiem.setPlaceholderText("🔍 Tìm Tên SP hoặc Tên Người Bán (gõ không dấu cũng được)...")
        self.txt_tim_kiem.setStyleSheet("font-size: 22px; padding: 12px; border: 1px solid #ccc; border-radius: 4px;")
        self.txt_tim_kiem.textChanged.connect(self.loc_du_lieu)
        
        self.cb_loc_trang_thai = QComboBox()
        self.cb_loc_trang_thai.addItems(["🟢 Đang kinh doanh", "🔴 Ngừng kinh doanh", "Tất cả Trạng thái"])
        self.cb_loc_trang_thai.setStyleSheet("font-size: 22px; padding: 12px; border: 1px solid #ccc; border-radius: 4px;")
        self.cb_loc_trang_thai.currentIndexChanged.connect(self.loc_du_lieu)

        self.btn_sua_sp = QPushButton("✏️ Sửa thông tin")
        self.btn_sua_sp.setStyleSheet("""
            QPushButton {font-size: 22px; font-weight: bold; background-color: #f39c12; color: white; padding: 12px 20px; border-radius: 4px;}
            QPushButton:hover {background-color: #e67e22;}
        """)
        self.btn_sua_sp.clicked.connect(self.mo_popup_sua_sp)

        self.btn_doi_trang_thai = QPushButton("🛑 Ngừng kinh doanh")
        self.btn_doi_trang_thai.setStyleSheet("""
            QPushButton {font-size: 22px; font-weight: bold; background-color: #c0392b; color: white; padding: 12px 20px; border-radius: 4px;}
            QPushButton:hover {background-color: #a93226;}
        """)
        self.btn_doi_trang_thai.clicked.connect(self.xu_ly_doi_trang_thai_sp)

        toolbar_layout.addWidget(self.txt_tim_kiem, stretch=2)
        toolbar_layout.addWidget(self.cb_loc_trang_thai, stretch=1)
        toolbar_layout.addWidget(self.btn_sua_sp)
        toolbar_layout.addWidget(self.btn_doi_trang_thai)
        layout.addLayout(toolbar_layout)

        self.bang_quan_ly = QTableWidget()
        self.bang_quan_ly.setColumnCount(8)
        self.bang_quan_ly.setHorizontalHeaderLabels(["ID", "STT", "Tên Sản Phẩm", "Tồn Kho", "Giá Vốn", "Giá Bán", "Người Bán", "Số Điện Thoại"])
        
        self.bang_quan_ly.setColumnHidden(0, True)
        self.bang_quan_ly.verticalHeader().setVisible(False)
        self.bang_quan_ly.setSortingEnabled(True)
        self.bang_quan_ly.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.bang_quan_ly.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.bang_quan_ly.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.bang_quan_ly.setStyleSheet("""
            QTableWidget { font-size: 24px; gridline-color: #bdc3c7; outline: 0;} 
            QHeaderView::section { background-color: #34495e; color: white; font-size: 22px; font-weight: bold; padding: 12px; border: 1px solid #bdc3c7;}
            QTableWidget::item:selected { background-color: #d6eaf8; color: #2c3e50; font-weight: bold;}
        """)
        self.bang_quan_ly.setAlternatingRowColors(True)
        
        self.bang_quan_ly.itemSelectionChanged.connect(self.cap_nhat_nut_trang_thai)

        header = self.bang_quan_ly.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Stretch)

        layout.addWidget(self.bang_quan_ly)
        self.setLayout(layout)
        self.tai_du_lieu()

    def tao_item_so(self, giatri):
        item = QTableWidgetItem()
        item.setData(Qt.ItemDataRole.EditRole, giatri)
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        return item

    def cap_nhat_nut_trang_thai(self):
        row = self.bang_quan_ly.currentRow()
        if row >= 0:
            trang_thai = self.bang_quan_ly.item(row, 0).data(Qt.ItemDataRole.UserRole + 1)
            if trang_thai == 0:
                self.btn_doi_trang_thai.setText("🔄 Khôi phục kinh doanh")
                self.btn_doi_trang_thai.setStyleSheet("""
                    QPushButton {font-size: 22px; font-weight: bold; background-color: #27ae60; color: white; padding: 12px 20px; border-radius: 4px;}
                    QPushButton:hover {background-color: #2ecc71;}
                """)
            else:
                self.btn_doi_trang_thai.setText("🛑 Ngừng kinh doanh")
                self.btn_doi_trang_thai.setStyleSheet("""
                    QPushButton {font-size: 22px; font-weight: bold; background-color: #c0392b; color: white; padding: 12px 20px; border-radius: 4px;}
                    QPushButton:hover {background-color: #a93226;}
                """)

    def tai_du_lieu(self):
        self.bang_quan_ly.setSortingEnabled(False)
        try:
            self.db.cursor.execute('''
                SELECT sp.id, sp.ten_sp, sp.ton_kho, sp.ton_toithieu, sp.gia_von, sp.gia_ban, npp.ten_npp, npp.ten_sale, npp.sdt_sale, sp.id_npp, sp.trang_thai
                FROM San_Pham sp
                LEFT JOIN Nha_Phan_Phoi npp ON sp.id_npp = npp.id
                ORDER BY sp.trang_thai DESC, sp.id DESC
            ''')
            du_lieu = self.db.cursor.fetchall()
        except sqlite3.OperationalError:
            self.db.cursor.execute('''
                SELECT sp.id, sp.ten_sp, sp.ton_kho, 5, 0, 0, npp.ten_npp, npp.ten_sale, npp.sdt_sale, sp.id_npp, 1
                FROM San_Pham sp
                LEFT JOIN Nha_Phan_Phoi npp ON sp.id_npp = npp.id
                ORDER BY sp.id DESC
            ''')
            du_lieu = self.db.cursor.fetchall()

        self.bang_quan_ly.setRowCount(len(du_lieu))

        for r, row in enumerate(du_lieu):
            sp_id, ten_sp, ton_kho, ton_toithieu, gia_von, gia_ban, ten_npp, ten_sale, sdt_sale, id_npp, trang_thai = row
            
            nguoi_ban = ten_sale if ten_sale else (ten_npp or "Khách lẻ / Sale tự do")
            sdt = sdt_sale if sdt_sale else ""
            gv = gia_von if gia_von else 0
            gb = gia_ban if gia_ban else 0
            tt = ton_toithieu if ton_toithieu else 5

            item_id = self.tao_item_so(sp_id)
            item_id.setData(Qt.ItemDataRole.UserRole, id_npp)
            item_id.setData(Qt.ItemDataRole.UserRole + 1, trang_thai)
            self.bang_quan_ly.setItem(r, 0, item_id)
            
            self.bang_quan_ly.setItem(r, 1, self.tao_item_so(r + 1))
            self.bang_quan_ly.setItem(r, 2, QTableWidgetItem(ten_sp))

            item_ton = self.tao_item_so(ton_kho)
            if ton_kho == 0 and trang_thai == 1:
                item_ton.setForeground(QColor("#c0392b"))
            item_ton.setData(Qt.ItemDataRole.UserRole, tt)
            self.bang_quan_ly.setItem(r, 3, item_ton)
            
            chuoi_gv = f"{gv:,.0f}".replace(',', '.')
            chuoi_gb = f"{gb:,.0f}".replace(',', '.')
            
            self.bang_quan_ly.setItem(r, 4, self.tao_item_so(chuoi_gv))
            self.bang_quan_ly.setItem(r, 5, self.tao_item_so(chuoi_gb))
            self.bang_quan_ly.setItem(r, 6, QTableWidgetItem(nguoi_ban))
            
            item_sdt = QTableWidgetItem(sdt)
            item_sdt.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.bang_quan_ly.setItem(r, 7, item_sdt)
            
            if trang_thai == 0:
                mau_xam = QColor("#95a5a6")
                self.bang_quan_ly.item(r, 1).setForeground(mau_xam)
                self.bang_quan_ly.item(r, 2).setForeground(mau_xam)
                self.bang_quan_ly.item(r, 3).setForeground(mau_xam)
                self.bang_quan_ly.item(r, 4).setForeground(mau_xam)
                self.bang_quan_ly.item(r, 5).setForeground(mau_xam)
                self.bang_quan_ly.item(r, 6).setForeground(mau_xam)
                self.bang_quan_ly.item(r, 7).setForeground(mau_xam)

        self.bang_quan_ly.setSortingEnabled(True)
        self.loc_du_lieu() 
        self.cap_nhat_nut_trang_thai()

    def loc_du_lieu(self):
        # Lấy từ khóa và lột bỏ dấu
        tu_khoa = bo_dau_tieng_viet(self.txt_tim_kiem.text().lower())
        
        kieu_loc = self.cb_loc_trang_thai.currentIndex() # 0: Đang KD, 1: Ngừng KD, 2: Tất cả
        tt_can_tim = 1 if kieu_loc == 0 else (0 if kieu_loc == 1 else -1)

        for r in range(self.bang_quan_ly.rowCount()):
            trang_thai = self.bang_quan_ly.item(r, 0).data(Qt.ItemDataRole.UserRole + 1)
            
            # Lấy tên SP và người bán, sau đó lột bỏ dấu để so sánh
            ten_sp_goc = self.bang_quan_ly.item(r, 2).text().lower()
            nguoi_ban_goc = self.bang_quan_ly.item(r, 6).text().lower()
            
            ten_sp_khong_dau = bo_dau_tieng_viet(ten_sp_goc)
            nguoi_ban_khong_dau = bo_dau_tieng_viet(nguoi_ban_goc)
            
            khop_trang_thai = (tt_can_tim == -1) or (trang_thai == tt_can_tim)
            # Tìm kiếm trên chuỗi đã lột dấu
            khop_tu_khoa = (tu_khoa in ten_sp_khong_dau) or (tu_khoa in nguoi_ban_khong_dau)
            
            self.bang_quan_ly.setRowHidden(r, not (khop_trang_thai and khop_tu_khoa))

    def mo_popup_sua_sp(self):
        row_dang_chon = self.bang_quan_ly.currentRow()
        if row_dang_chon < 0:
            QMessageBox.warning(self, "Chưa chọn", "Vui lòng click chọn 1 mặt hàng trong bảng để sửa!")
            return

        sp_id = self.bang_quan_ly.item(row_dang_chon, 0).data(Qt.ItemDataRole.EditRole)
        id_npp_hien_tai = self.bang_quan_ly.item(row_dang_chon, 0).data(Qt.ItemDataRole.UserRole)
        sp_ten = self.bang_quan_ly.item(row_dang_chon, 2).text()
        sp_ton = self.bang_quan_ly.item(row_dang_chon, 3).data(Qt.ItemDataRole.EditRole)
        sp_ton_toithieu = self.bang_quan_ly.item(row_dang_chon, 3).data(Qt.ItemDataRole.UserRole)
        sp_gia_von = self.bang_quan_ly.item(row_dang_chon, 4).data(Qt.ItemDataRole.EditRole)
        sp_gia_ban = self.bang_quan_ly.item(row_dang_chon, 5).data(Qt.ItemDataRole.EditRole)

        popup = PopupSuaSP(self.db, sp_id, sp_ten, sp_ton, sp_ton_toithieu, sp_gia_von, sp_gia_ban, id_npp_hien_tai, self)

        if popup.exec():
            self.tai_du_lieu()
            self.yeu_cau_lam_moi.emit()
            QMessageBox.information(self, "Thành Công", "Đã cập nhật thông tin mặt hàng!")

    def xu_ly_doi_trang_thai_sp(self):
        row_dang_chon = self.bang_quan_ly.currentRow()
        if row_dang_chon < 0:
            QMessageBox.warning(self, "Chưa chọn", "Vui lòng click chọn 1 mặt hàng trong bảng!")
            return

        sp_id = self.bang_quan_ly.item(row_dang_chon, 0).data(Qt.ItemDataRole.EditRole)
        trang_thai = self.bang_quan_ly.item(row_dang_chon, 0).data(Qt.ItemDataRole.UserRole + 1)
        sp_ten = self.bang_quan_ly.item(row_dang_chon, 2).text()

        if trang_thai == 1:
            traloi = QMessageBox.question(
                self, "Xác nhận Ngừng kinh doanh",
                f"Bạn có chắc muốn NGỪNG KINH DOANH:\n[{sp_ten}]\n\n"
                "Mặt hàng này sẽ bị ẩn khỏi màn hình Bán hàng và Cảnh báo.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if traloi == QMessageBox.StandardButton.Yes:
                thanh_cong, msg = self.db.nghiep_vu_ngung_kinh_doanh_sp(sp_id)
                if thanh_cong:
                    self.tai_du_lieu()
                    self.yeu_cau_lam_moi.emit()
                    QMessageBox.information(self, "Đã ẩn", f"Đã ngừng kinh doanh [{sp_ten}]!")
                else:
                    QMessageBox.critical(self, "Lỗi", f"Không thể thao tác: {msg}")
        else:
            traloi = QMessageBox.question(
                self, "Xác nhận Khôi phục",
                f"Bạn muốn BÁN LẠI mặt hàng:\n[{sp_ten}]?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if traloi == QMessageBox.StandardButton.Yes:
                thanh_cong, msg = self.db.nghiep_vu_khoi_phuc_kinh_doanh_sp(sp_id)
                if thanh_cong:
                    self.tai_du_lieu()
                    self.yeu_cau_lam_moi.emit()
                    QMessageBox.information(self, "Đã khôi phục", f"Đã khôi phục [{sp_ten}] thành công!")
                else:
                    QMessageBox.critical(self, "Lỗi", f"Không thể thao tác: {msg}")