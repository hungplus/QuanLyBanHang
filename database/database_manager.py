import sqlite3

class DatabaseManager:
    def __init__(self, db_path='quanly_taphoa.db'):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute("PRAGMA foreign_keys = ON;")
        self._khoi_tao_db()

    def close(self):
        if self.conn:
            self.conn.close()

    def _khoi_tao_db(self):
        # Đảm bảo bảng Nha_Phan_Phoi luôn tồn tại khi chạy trên máy mới (DB trắng)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Nha_Phan_Phoi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ten_npp TEXT,
                ten_sale TEXT,
                sdt_sale TEXT,
                trang_thai INTEGER DEFAULT 1
            )
        """)
        self.cursor.execute("PRAGMA table_info(Nha_Phan_Phoi)")
        cac_cot = [col[1] for col in self.cursor.fetchall()]
        if 'trang_thai' not in cac_cot:
            self.cursor.execute("ALTER TABLE Nha_Phan_Phoi ADD COLUMN trang_thai INTEGER DEFAULT 1")
            
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS San_Pham (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ten_sp TEXT NOT NULL,
                ton_kho INTEGER DEFAULT 0,
                id_npp INTEGER,
                ma_vach TEXT,
                gia_ban INTEGER DEFAULT 0,
                FOREIGN KEY(id_npp) REFERENCES Nha_Phan_Phoi(id)
            )
        """)
        self.cursor.execute("PRAGMA table_info(San_Pham)")
        cac_cot_sp = [col[1] for col in self.cursor.fetchall()]
        if 'trang_thai' not in cac_cot_sp:
            self.cursor.execute("ALTER TABLE San_Pham ADD COLUMN trang_thai INTEGER DEFAULT 1")
        if 'ton_toithieu' not in cac_cot_sp:
            self.cursor.execute("ALTER TABLE San_Pham ADD COLUMN ton_toithieu INTEGER DEFAULT 5")
        if 'gia_von' not in cac_cot_sp:
            self.cursor.execute("ALTER TABLE San_Pham ADD COLUMN gia_von INTEGER DEFAULT 0")

        # Đảm bảo bảng Lich_Su_Nhap luôn tồn tại khi chạy trên máy mới (DB trắng)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Lich_Su_Nhap (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_sp INTEGER,
                gia_nhap REAL DEFAULT 0,
                so_luong INTEGER NOT NULL,
                ngay_nhap DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(id_sp) REFERENCES San_Pham(id)
            )
        """)
        
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Hoa_Don (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ngay_ban DATETIME DEFAULT CURRENT_TIMESTAMP,
                tong_tien INTEGER DEFAULT 0,
                ghi_chu TEXT,
                phuong_thuc_tt TEXT DEFAULT 'Tiền mặt',
                tien_giam_gia INTEGER DEFAULT 0
            )
        """)
        
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Chi_Tiet_Hoa_Don (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_hoa_don INTEGER,
                id_sp INTEGER,
                so_luong INTEGER NOT NULL,
                gia_ban_thuc_te INTEGER NOT NULL,
                thanh_tien INTEGER NOT NULL,
                FOREIGN KEY (id_hoa_don) REFERENCES Hoa_Don(id),
                FOREIGN KEY (id_sp) REFERENCES San_Pham(id)
            )
        """)
        self.conn.commit()

    def lay_danh_sach_ten_san_pham(self):
        self.cursor.execute("SELECT ten_sp FROM San_Pham WHERE trang_thai = 1")
        return [item[0] for item in self.cursor.fetchall()]

    def lay_danh_sach_npp_hoat_dong(self):
        self.cursor.execute("SELECT DISTINCT ten_npp FROM Nha_Phan_Phoi WHERE ten_npp != 'Khách lẻ / Sale tự do' AND trang_thai = 1")
        return [item[0] for item in self.cursor.fetchall() if item[0]]

    def lay_danh_sach_sale_theo_npp(self, ten_npp_chon):
        self.cursor.execute("SELECT ten_sale, sdt_sale FROM Nha_Phan_Phoi WHERE ten_npp = ? AND trang_thai = 1", (ten_npp_chon,))
        return self.cursor.fetchall()

    def lay_danh_sach_canh_bao(self):
        self.cursor.execute('''
            SELECT sp.ten_sp, sp.ton_kho, sp.ton_toithieu, npp.ten_npp, npp.ten_sale, npp.sdt_sale
            FROM San_Pham sp LEFT JOIN Nha_Phan_Phoi npp ON sp.id_npp = npp.id
            WHERE sp.ton_kho <= sp.ton_toithieu AND sp.trang_thai = 1 ORDER BY sp.ton_kho ASC
        ''')
        return self.cursor.fetchall()

    def lay_thong_tin_san_pham_chi_tiet(self, ten_sp):
        self.cursor.execute('''
            SELECT sp.id, sp.ton_kho, sp.gia_ban, npp.ten_npp, npp.ten_sale, npp.sdt_sale
            FROM San_Pham sp LEFT JOIN Nha_Phan_Phoi npp ON sp.id_npp = npp.id 
            WHERE sp.ten_sp = ? AND sp.trang_thai = 1''', (ten_sp,)
        )
        return self.cursor.fetchone()

    def lay_lich_su_nhap_gan_nhat(self, id_sp, limit=2):
        self.cursor.execute('''
            SELECT gia_nhap, so_luong, strftime('%d/%m/%Y %H:%M', datetime(ngay_nhap, 'localtime')) 
            FROM Lich_Su_Nhap WHERE id_sp = ? ORDER BY ngay_nhap DESC, id DESC LIMIT ?
        ''', (id_sp, limit))
        return self.cursor.fetchall()

    def lay_danh_sach_quan_ly_sp(self):
        # Đã xóa điều kiện WHERE trang_thai = 1 để lấy toàn bộ dữ liệu, cho phép lọc ở giao diện
        self.cursor.execute('''
            SELECT sp.id, sp.ten_sp, sp.ton_kho, sp.ton_toithieu, sp.gia_von, sp.gia_ban, npp.ten_npp, npp.ten_sale, npp.sdt_sale, sp.id_npp, sp.trang_thai
            FROM San_Pham sp LEFT JOIN Nha_Phan_Phoi npp ON sp.id_npp = npp.id
            ORDER BY sp.trang_thai DESC, sp.id DESC
        ''')
        return self.cursor.fetchall()

    def lay_danh_sach_doi_tac(self):
        self.cursor.execute("SELECT id, ten_npp, ten_sale, sdt_sale, trang_thai FROM Nha_Phan_Phoi ORDER BY trang_thai DESC, id DESC")
        return self.cursor.fetchall()

    def lay_trang_thai_doi_tac(self, npp_id):
        self.cursor.execute("SELECT trang_thai FROM Nha_Phan_Phoi WHERE id = ?", (npp_id,))
        row = self.cursor.fetchone()
        return row[0] if row else None
        
    def lay_thong_tin_sp_ban_hang(self, tu_khoa):
        try:
            self.cursor.execute("SELECT id, ten_sp, gia_ban, ton_kho FROM San_Pham WHERE (ten_sp = ? OR ma_vach = ?) AND trang_thai = 1", (tu_khoa, tu_khoa))
            return self.cursor.fetchone()
        except sqlite3.OperationalError:
            self.cursor.execute("SELECT id, ten_sp, gia_ban, ton_kho FROM San_Pham WHERE ten_sp = ? AND trang_thai = 1", (tu_khoa,))
            return self.cursor.fetchone()

    def them_doi_tac(self, ten_npp, ten_sale, sdt):
        self.cursor.execute("INSERT INTO Nha_Phan_Phoi (ten_npp, ten_sale, sdt_sale) VALUES (?, ?, ?)", (ten_npp, ten_sale, sdt))
        self.conn.commit()

    def cap_nhat_san_pham(self, sp_id, ten_moi, ton_moi, npp_moi):
        id_npp = None
        if npp_moi != "Khách lẻ / Sale tự do":
            self.cursor.execute("SELECT id FROM Nha_Phan_Phoi WHERE ten_npp = ? LIMIT 1", (npp_moi,))
            row = self.cursor.fetchone()
            if row: id_npp = row[0]

        self.cursor.execute("UPDATE San_Pham SET ten_sp = ?, ton_kho = ?, id_npp = ? WHERE id = ?", (ten_moi, ton_moi, id_npp, sp_id))
        self.conn.commit()

    def cap_nhat_trang_thai_doi_tac(self, npp_id, tt_moi):
        self.cursor.execute("UPDATE Nha_Phan_Phoi SET trang_thai = ? WHERE id = ?", (tt_moi, npp_id))
        self.conn.commit()
        
    def nghiep_vu_ngung_kinh_doanh_sp(self, sp_id):
        try:
            self.cursor.execute("UPDATE San_Pham SET trang_thai = 0 WHERE id = ?", (sp_id,))
            self.conn.commit()
            return True, "Thành công"
        except Exception as e:
            self.conn.rollback()
            return False, str(e)
            
    def nghiep_vu_khoi_phuc_kinh_doanh_sp(self, sp_id):
        try:
            self.cursor.execute("UPDATE San_Pham SET trang_thai = 1 WHERE id = ?", (sp_id,))
            self.conn.commit()
            return True, "Thành công"
        except Exception as e:
            self.conn.rollback()
            return False, str(e)

    def nghiep_vu_ngung_hop_tac_npp(self, npp_id):
        try:
            self.cursor.execute("UPDATE Nha_Phan_Phoi SET trang_thai = 0 WHERE id = ?", (npp_id,))
            self.conn.commit()
            return True, "Thành công"
        except Exception as e:
            self.conn.rollback()
            return False, str(e)

    def nghiep_vu_nhap_kho(self, ten_npp, ten_sale, ten_sp, tong_so_luong, gia_von, ma_vach="", gia_ban=0.0):
        try:
            self.cursor.execute("BEGIN TRANSACTION;")
            self.cursor.execute("SELECT id FROM Nha_Phan_Phoi WHERE ten_npp = ? AND ten_sale = ?", (ten_npp, ten_sale))
            id_npp_row = self.cursor.fetchone()
            id_npp = id_npp_row[0] if id_npp_row else None

            self.cursor.execute("SELECT id, ton_kho FROM San_Pham WHERE ten_sp = ?", (ten_sp,))
            sp_row = self.cursor.fetchone()
            
            if sp_row:
                id_sp = sp_row[0]
                ton_moi = sp_row[1] + tong_so_luong
                self.cursor.execute("""
                    UPDATE San_Pham 
                    SET ton_kho = ?, ma_vach = ?, gia_ban = ?, gia_von = ?, id_npp = ?, trang_thai = 1 
                    WHERE id = ?
                """, (ton_moi, ma_vach, gia_ban, gia_von, id_npp, id_sp))
            else:
                self.cursor.execute("""
                    INSERT INTO San_Pham (ten_sp, ton_kho, id_npp, ma_vach, gia_ban, gia_von) 
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (ten_sp, tong_so_luong, id_npp, ma_vach, gia_ban, gia_von))
                id_sp = self.cursor.lastrowid

            self.cursor.execute("INSERT INTO Lich_Su_Nhap (id_sp, gia_nhap, so_luong) VALUES (?, ?, ?)", (id_sp, gia_von, tong_so_luong))
            self.conn.commit()
            return True, "Thành công"
        except Exception as e:
            self.conn.rollback()
            return False, str(e)

    def nghiep_vu_tru_kho(self, ten_sp, so_luong_tru):
        try:
            self.cursor.execute("SELECT id, ton_kho FROM San_Pham WHERE ten_sp = ?", (ten_sp,))
            row = self.cursor.fetchone()
            if not row:
                return False, "Không có sản phẩm này trong kho!"
            
            id_sp, ton_kho = row[0], row[1]
            if ton_kho < so_luong_tru:
                return False, f"Trong kho chỉ còn {ton_kho}!"

            self.cursor.execute("UPDATE San_Pham SET ton_kho = ton_kho - ? WHERE id = ?", (so_luong_tru, id_sp))
            self.conn.commit()
            return True, "Thành công"
        except Exception as e:
            self.conn.rollback()
            return False, str(e)

    def nghiep_vu_ban_hang(self, tong_tien, danh_sach_hang, phuong_thuc_tt="Tiền mặt", tien_giam_gia=0):
        try:
            self.cursor.execute("BEGIN TRANSACTION;")
            self.cursor.execute(
                "INSERT INTO Hoa_Don (tong_tien, phuong_thuc_tt, tien_giam_gia) VALUES (?, ?, ?)", 
                (tong_tien, phuong_thuc_tt, tien_giam_gia)
            )
            id_hoa_don = self.cursor.lastrowid

            for mon in danh_sach_hang:
                self.cursor.execute("SELECT ton_kho FROM San_Pham WHERE id = ?", (mon['id_sp'],))
                ton_kho = self.cursor.fetchone()[0]
                if ton_kho < mon['so_luong']:
                    raise ValueError(f"Mặt hàng ID {mon['id_sp']} không đủ số lượng (còn {ton_kho}).")

                self.cursor.execute(
                    """INSERT INTO Chi_Tiet_Hoa_Don (id_hoa_don, id_sp, so_luong, gia_ban_thuc_te, thanh_tien) 
                       VALUES (?, ?, ?, ?, ?)""",
                    (id_hoa_don, mon['id_sp'], mon['so_luong'], mon['gia_ban'], mon['thanh_tien'])
                )
                self.cursor.execute(
                    "UPDATE San_Pham SET ton_kho = ton_kho - ? WHERE id = ?",
                    (mon['so_luong'], mon['id_sp'])
                )

            self.conn.commit()
            return True, "Thanh toán thành công!"
        except Exception as e:
            self.conn.rollback()
            return False, f"Lỗi giao dịch: {str(e)}"
        
    # ==========================================
    # CÁC HÀM THỐNG KÊ - BÁO CÁO DOANH THU
    # ==========================================
    def lay_bao_cao_doanh_thu(self, tu_ngay, den_ngay, phuong_thuc="Tất cả"):
        """Lấy tổng kết (tách Tiền mặt / Chuyển khoản) và danh sách hóa đơn theo giờ Việt Nam"""
        dieu_kien = "WHERE date(ngay_ban, 'localtime') >= ? AND date(ngay_ban, 'localtime') <= ?"
        params = [tu_ngay, den_ngay]

        if phuong_thuc != "Tất cả":
            dieu_kien += " AND phuong_thuc_tt = ?"
            params.append(phuong_thuc)

        query_tong = f"""
            SELECT 
                COUNT(id),
                COALESCE(SUM(tong_tien), 0),
                COALESCE(SUM(tien_giam_gia), 0),
                COALESCE(SUM(CASE WHEN phuong_thuc_tt = 'Tiền mặt' THEN tong_tien ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN phuong_thuc_tt = 'Chuyển khoản' THEN tong_tien ELSE 0 END), 0)
            FROM Hoa_Don
            {dieu_kien}
        """
        self.cursor.execute(query_tong, tuple(params))
        tong_ket = self.cursor.fetchone()

        query_ds = f"""
            SELECT id, strftime('%d/%m/%Y %H:%M', datetime(ngay_ban, 'localtime')), tong_tien, phuong_thuc_tt, tien_giam_gia
            FROM Hoa_Don
            {dieu_kien}
            ORDER BY ngay_ban DESC
        """
        self.cursor.execute(query_ds, tuple(params))
        danh_sach = self.cursor.fetchall()
        
        return tong_ket, danh_sach

    def lay_chi_tiet_hoa_don(self, id_hd):
        """Lấy các mặt hàng bên trong 1 hóa đơn cụ thể"""
        query = """
            SELECT sp.ten_sp, ct.so_luong, ct.gia_ban_thuc_te, ct.thanh_tien
            FROM Chi_Tiet_Hoa_Don ct
            JOIN San_Pham sp ON ct.id_sp = sp.id
            WHERE ct.id_hoa_don = ?
        """
        self.cursor.execute(query, (id_hd,))
        return self.cursor.fetchall()