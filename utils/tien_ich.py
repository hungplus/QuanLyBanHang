import unicodedata
from PyQt6.QtWidgets import QCompleter
from PyQt6.QtCore import Qt

def bo_dau_tieng_viet(text):
    """Hàm dùng chung để lột bỏ dấu tiếng Việt"""
    if not text: return ""
    text = unicodedata.normalize('NFD', text).encode('ascii', 'ignore').decode('utf-8')
    return text.replace('đ', 'd').replace('Đ', 'D')

class CompleterKhongDau(QCompleter):
    """Khung gợi ý tìm kiếm nâng cấp: Gõ không dấu vẫn ra kết quả có dấu"""
    def __init__(self, ds_sp, parent=None):
        super().__init__(ds_sp, parent)
        self.ds_sp_goc = ds_sp
        self.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.setFilterMode(Qt.MatchFlag.MatchContains)

    def cap_nhat_danh_sach(self, ds_moi):
        self.ds_sp_goc = ds_moi
        self.model().setStringList(ds_moi)

    def splitPath(self, path):
        # Lột dấu từ khóa người dùng gõ
        tu_khoa = bo_dau_tieng_viet(path.lower())
        
        # Lọc danh sách gốc xem chữ nào khớp
        ds_loc = []
        for sp in self.ds_sp_goc:
            if tu_khoa in bo_dau_tieng_viet(sp.lower()):
                ds_loc.append(sp)
                
        # Ép khung gợi ý chỉ hiển thị những chữ đã lọc
        self.model().setStringList(ds_loc)
        return [""] # Thủ thuật ép QCompleter bỏ qua bộ lọc gốc