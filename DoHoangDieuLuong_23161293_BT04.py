"""
Bài tập 04 - Giao diện điều khiển (ON - OFF) 4 thiết bị bằng Python và PyQt5
Phòng trọ sinh viên 2.5D, nhìn từ góc chéo trên xuống (phép chiếu isometric).

Bật / tắt bằng ổ cắm điện bên phải, hoặc bấm thẳng vào đồ vật trong phòng.

Cài thư viện : pip install -r requirements.txt
Chạy         : python3 DoHoangDieuLuong_23161293_BT04.py

Số liệu cảm biến là MÔ PHỎNG (xem lớp CamBienMoPhong).
"""

import math
import random
import sys
from collections import deque

from PyQt5.QtCore import QDate, QPointF, QRectF, Qt, QTimer
from PyQt5.QtGui import (
    QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF,
    QRadialGradient, QTransform,
)
from PyQt5.QtWidgets import QAbstractButton, QApplication, QPushButton, QWidget

SINH_VIEN = "Đỗ Hoàng Diệu Lượng - 23161293"

DEN, QUAT, PHUN_SUONG, COI = "Đèn", "Quạt", "Máy phun sương", "Còi báo động"
THIET_BI = (DEN, QUAT, PHUN_SUONG, COI)

NEN, MUC, CHU_MO, DO = "#f5d7de", "#4a3541", "#785461", "#a92f47"

# Font chữ: máy không có font đầu thì tự dùng font kế tiếp (Georgia, Segoe UI có trên Windows)
FONT_TIEU_DE = ["American Typewriter", "Georgia"]
FONT_THUONG = ["Avenir Next", "Segoe UI", "Helvetica Neue"]


# ==================== PHÉP CHIẾU 2.5D ====================
# Trong phòng dùng tọa độ 3 chiều: x chạy dọc tường phải, y chạy dọc tường trái,
# z là chiều cao. Hàm p() đổi (x, y, z) thành một điểm trên màn hình.

DAI, SAU, CAO = 300, 300, 210          # kích thước căn phòng
TI_LE = 1.15                           # 1 đơn vị trong phòng = 1,15 pixel
COS = math.cos(math.radians(30)) * TI_LE
SIN = math.sin(math.radians(30)) * TI_LE
GOC_X, GOC_Y = 345, 291                # góc trong cùng của sàn trên màn hình


def p(x, y, z=0):
    return QPointF(GOC_X + (x - y) * COS, GOC_Y + (x + y) * SIN - z * TI_LE)


# Ba phép biến đổi để vẽ hình phẳng (chữ, hình tròn...) nằm đúng trên từng mặt
def mat_san(z=0):         # tọa độ vẽ là (x, y)
    return QTransform(COS, SIN, -COS, SIN, GOC_X, GOC_Y - z * TI_LE)


def mat_phai(y=0):        # song song tường phải, tọa độ vẽ là (x, -z)
    return QTransform(COS, SIN, 0, TI_LE, GOC_X - y * COS, GOC_Y + y * SIN)


def mat_trai(x=0):        # song song tường trái, tọa độ vẽ là (-y, -z)
    return QTransform(COS, -SIN, 0, TI_LE, GOC_X + x * COS, GOC_Y + x * SIN)


# ==================== HÀM VẼ DÙNG CHUNG ====================

def to_mau(ve, mau, vien=None, day=1.0):
    ve.setBrush(QColor(mau) if mau else Qt.NoBrush)
    ve.setPen(QPen(QColor(vien), day) if vien else Qt.NoPen)


def viet(ve, o, chu, co, mau, dam=False, can=Qt.AlignLeft | Qt.AlignVCenter, font=FONT_THUONG):
    phong_chu = QFont()
    phong_chu.setFamilies(font)
    phong_chu.setPixelSize(co)
    phong_chu.setWeight(QFont.DemiBold if dam else QFont.Normal)
    ve.setFont(phong_chu)
    ve.setPen(QColor(mau))
    ve.drawText(QRectF(*o), can, chu)


def mat(ve, mau, *cac_dinh):
    """Tô một mặt phẳng cho bởi các đỉnh (x, y, z)."""
    to_mau(ve, mau, mau, 0.6)  # viền cùng màu để không hở khe giữa hai mặt
    ve.drawPolygon(QPolygonF([p(*dinh) for dinh in cac_dinh]))


def hop(ve, x, y, z, dx, dy, dz, mau):
    """Khối hộp: mặt trên sáng nhất, mặt trái vừa, mặt phải tối nhất."""
    x2, y2, z2 = x + dx, y + dy, z + dz
    mat(ve, QColor(mau).lighter(118), (x, y, z2), (x2, y, z2), (x2, y2, z2), (x, y2, z2))
    mat(ve, QColor(mau), (x, y2, z), (x2, y2, z), (x2, y2, z2), (x, y2, z2))
    mat(ve, QColor(mau).darker(128), (x2, y, z), (x2, y2, z), (x2, y2, z2), (x2, y, z2))


def tru(ve, x, y, z, r, cao, mau, vom=0):
    """Khối trụ đứng; vom > 0 thì mặt trên phồng lên thành mái vòm."""
    day_, dinh = p(x, y, z), p(x, y, z + cao)
    rx, ry = r * COS * math.sqrt(2), r * SIN * math.sqrt(2)
    mau = QColor(mau)
    bong = QLinearGradient(day_.x() - rx, 0, day_.x() + rx, 0)
    bong.setColorAt(0, mau.lighter(108))
    bong.setColorAt(1, mau.darker(135))
    ve.setPen(Qt.NoPen)
    ve.setBrush(bong)
    than = QPainterPath()
    than.moveTo(dinh.x() - rx, dinh.y())
    than.lineTo(day_.x() - rx, day_.y())
    than.arcTo(QRectF(day_.x() - rx, day_.y() - ry, 2 * rx, 2 * ry), 180, 180)
    than.lineTo(dinh.x() + rx, dinh.y())
    if vom:
        than.arcTo(QRectF(dinh.x() - rx, dinh.y() - vom, 2 * rx, 2 * vom), 0, 180)
        ve.drawPath(than)
    else:
        than.closeSubpath()
        ve.drawPath(than)
        ve.setBrush(mau.lighter(118))
        ve.drawEllipse(dinh, rx, ry)


# ==================== CẢM BIẾN ====================

class CamBienMoPhong:
    """Số liệu giả lập, có phản ứng theo thiết bị: bật quạt thì mát hơn,
    bật máy phun sương thì ẩm hơn. Có cảm biến thật thì viết lại hàm doc()."""

    def __init__(self):
        self.nhiet_do, self.do_am, self.gas = 30.0, 62.0, 240.0

    def doc(self, quat_bat, phun_suong_bat):
        # Mỗi giây giá trị đi 1/40 quãng đường còn lại tới đích, cộng chút nhiễu
        def tien_toi(gia_tri, dich, nhieu):
            return gia_tri + (dich - gia_tri) / 40 + random.uniform(-nhieu, nhieu)

        self.nhiet_do = tien_toi(self.nhiet_do, 27 if quat_bat else 35, 0.12)
        self.do_am = tien_toi(self.do_am, 75 if phun_suong_bat else 50, 0.4)
        self.gas = tien_toi(self.gas, 240, 5)
        return self.nhiet_do, self.do_am, self.gas


# ==================== CĂN PHÒNG ====================

class CanPhong(QWidget):
    MAY_PHUN = (212, 27, 62)  # chỗ đặt máy phun sương trên bàn học

    def __init__(self, cha, khi_bam):
        super().__init__(cha)
        self.khi_bam = khi_bam
        self.resize(690, 700)
        self.setMouseTracking(True)
        self.bat = dict.fromkeys(THIET_BI, False)
        self.do_sang = 0.0      # 0 = tối, 1 = đèn sáng hẳn
        self.goc_quat = 0.0     # góc cánh quạt (độ)
        self.toc_do_quat = 0.0  # độ quay thêm mỗi khung hình
        self.thoi_gian = 0.0    # giây, dùng cho gió và còi
        self.hat_suong = []     # mỗi hạt: [x, y, tốc độ ngang, tuổi]
        self.dong_ho = QTimer(self)
        self.dong_ho.timeout.connect(self.chuyen_dong)

        def vung(tam, rong, cao):
            return QRectF(tam.x() - rong / 2, tam.y() - cao / 2, rong, cao)

        self.vung_bam = {
            DEN: vung(p(165, 8, 184), 124, 84),
            QUAT: vung(p(60, 250, 68), 92, 170),
            PHUN_SUONG: vung(p(212, 27, 80), 48, 62),
            COI: vung(p(262, 6, 170), 48, 52),
        }

        # Đường bao cả căn phòng (nới ra 1 đơn vị để che hết viền), để bóng tối và ánh sáng không tràn ra nền
        self.duong_bao = QPainterPath()
        self.duong_bao.addPolygon(QPolygonF([
            p(-11, SAU + 1, CAO + 1), p(-11, -11, CAO + 1), p(DAI + 1, -11, CAO + 1),
            p(DAI + 1, -11, -15), p(DAI + 1, SAU + 1, -15), p(-11, SAU + 1, -15)]))

    def dat_thiet_bi(self, ten, bat):
        self.bat[ten] = bat
        self.dong_ho.start(33)  # khoảng 30 khung hình / giây

    # ---------- Chuyển động ----------
    def chuyen_dong(self):
        self.thoi_gian += 0.033
        self.do_sang += (self.bat[DEN] - self.do_sang) * 0.25
        # Quạt tăng tốc và giảm tốc từ từ như thật
        self.toc_do_quat += ((23 if self.bat[QUAT] else 0) - self.toc_do_quat) * 0.05
        self.goc_quat = (self.goc_quat + self.toc_do_quat) % 360
        if self.bat[PHUN_SUONG]:
            x, y, z = self.MAY_PHUN
            voi = p(x, y, z + 39)
            self.hat_suong.append([voi.x() + random.uniform(-2, 2), voi.y(),
                                   random.uniform(-0.35, 0.35), 0])
        for hat in self.hat_suong:
            hat[0] += hat[2]
            hat[1] -= 1.5
            hat[3] += 1
        self.hat_suong = [hat for hat in self.hat_suong if hat[3] < 60]
        self.update()

        # Mọi thứ đứng yên thì dừng đồng hồ cho nhẹ máy
        dang_dong = (self.bat[QUAT] or self.bat[PHUN_SUONG] or self.bat[COI] or self.hat_suong
                     or self.toc_do_quat > 0.05 or abs(self.bat[DEN] - self.do_sang) > 0.01)
        if not dang_dong:
            self.do_sang, self.toc_do_quat = float(self.bat[DEN]), 0.0
            self.dong_ho.stop()

    # ---------- Chuột ----------
    def vat_tai(self, vi_tri):
        return next((ten for ten, vung in self.vung_bam.items()
                     if vung.contains(QPointF(vi_tri))), None)

    def mouseMoveEvent(self, su_kien):
        ten = self.vat_tai(su_kien.pos())
        self.setCursor(Qt.PointingHandCursor if ten else Qt.ArrowCursor)
        self.setToolTip(f"{ten}: bấm để bật / tắt" if ten else "")

    def mousePressEvent(self, su_kien):
        ten = self.vat_tai(su_kien.pos())
        if ten and su_kien.button() == Qt.LeftButton:
            self.khi_bam(ten)

    # ---------- Vẽ: vật ở xa vẽ trước, vật ở gần vẽ sau ----------
    def paintEvent(self, _):
        ve = QPainter(self)
        ve.setRenderHint(QPainter.Antialiasing)
        self.ve_san(ve)
        self.ve_tuong(ve)
        self.ve_den_tuyp(ve)
        self.ve_giuong(ve)
        self.ve_ban_hoc(ve)
        self.ve_chau_cay(ve)
        self.ve_coi(ve)
        self.ve_ghe(ve)
        self.ve_meo(ve)
        self.ve_quat(ve)
        # Đèn tắt thì phủ một lớp tối lên cả phòng
        ve.setClipPath(self.duong_bao)
        ve.fillRect(self.rect(), QColor(52, 34, 72, int(160 * (1 - self.do_sang))))
        # Những thứ tự phát sáng thì vẽ sau lớp tối
        self.ve_troi_dem(ve)
        self.ve_man_hinh(ve)
        self.ve_anh_sang(ve)

    def ve_san(self, ve):
        # Nền móng rồi tới sàn gỗ
        mat(ve, "#b98068", (-10, SAU, -14), (DAI, SAU, -14), (DAI, SAU, 0), (-10, SAU, 0))
        mat(ve, "#935f4c", (DAI, -10, -14), (DAI, SAU, -14), (DAI, SAU, 0), (DAI, -10, 0))
        ve.save()
        ve.setTransform(mat_san(), True)
        ve.fillRect(QRectF(0, 0, DAI, SAU), QColor("#cfa184"))
        for hang in range(15):  # mỗi hàng ván lệch nhau một đoạn
            x = -((hang * 37) % 90)
            while x < DAI:
                trai, phai = max(x, 0), min(x + 90, DAI)
                mau = ("#ecc9ae", "#e6bfa2", "#f1d2ba")[(hang * 2 + x // 7) % 3]
                ve.fillRect(QRectF(trai + 0.5, hang * 20 + 0.5, phai - trai - 1, 19), QColor(mau))
                x += 90
        # Thảm tròn
        for r, mau in ((62, "#e6b0bd"), (55, "#fff6f8"), (42, "#e6b0bd"), (36, "#fff6f8")):
            to_mau(ve, mau)
            ve.drawEllipse(QPointF(205, 190), r, r)
        self.quang_sang(ve, 165, 90, 260, 90)
        # Bóng đổ của đồ vật
        to_mau(ve, QColor(60, 30, 20, 60))
        ve.drawRect(QRectF(94, 10, 9, 184))
        ve.drawRect(QRectF(124, 52, 114, 12))
        for x, y, r in ((267, 34, 18), (57, 260, 24), (172, 92, 22)):
            ve.drawEllipse(QPointF(x, y), r, r)
        ve.restore()

    def quang_sang(self, ve, x, y, ban_kinh, dam):
        """Vệt sáng của đèn tuýp hắt lên một mặt phẳng."""
        if self.do_sang < 0.01:
            return
        quang = QRadialGradient(QPointF(x, y), ban_kinh)
        quang.setColorAt(0, QColor(255, 253, 236, int(dam * self.do_sang)))
        quang.setColorAt(1, QColor(255, 253, 236, 0))
        ve.fillRect(QRectF(-DAI, -CAO, 2 * DAI, CAO) if y < 0 else QRectF(0, 0, DAI, SAU), quang)

    def ve_tuong(self, ve):
        # Tường phải (sáng hơn), tường trái, rồi bề dày của tường
        mat(ve, "#fcecea", (0, 0, 0), (DAI, 0, 0), (DAI, 0, CAO), (0, 0, CAO))
        mat(ve, "#f1dbdc", (0, 0, 0), (0, SAU, 0), (0, SAU, CAO), (0, 0, CAO))
        mat(ve, "#ffffff", (-10, -10, CAO), (DAI, -10, CAO), (DAI, 0, CAO), (0, 0, CAO),
            (0, SAU, CAO), (-10, SAU, CAO))
        mat(ve, "#e6cdd3", (-10, SAU, 0), (0, SAU, 0), (0, SAU, CAO), (-10, SAU, CAO))
        mat(ve, "#d5b7bf", (DAI, -10, 0), (DAI, 0, 0), (DAI, 0, CAO), (DAI, -10, CAO))

        # Hình trên tường phải: ánh đèn, nẹp chân tường, lịch bloc
        ngay = QDate.currentDate()
        thu = "Chủ nhật" if ngay.dayOfWeek() == 7 else f"Thứ {ngay.dayOfWeek() + 1}"
        giua = Qt.AlignCenter
        ve.save()
        ve.setTransform(mat_phai(), True)
        ve.save()
        ve.setClipRect(QRectF(0, -CAO, DAI, CAO), Qt.IntersectClip)
        self.quang_sang(ve, 165, -186, 190, 150)
        ve.restore()
        ve.fillRect(QRectF(0, -10, DAI, 10), QColor("#ffffff"))
        ve.fillRect(QRectF(34, -166, 50, 15), QColor("#b9667c"))
        ve.fillRect(QRectF(34, -151, 50, 51), QColor("#fbfaf6"))
        viet(ve, (34, -166, 50, 15), f"Tháng {ngay.month()}", 9, "#ffffff", True, giua, FONT_TIEU_DE)
        viet(ve, (34, -151, 50, 35), str(ngay.day()), 29, "#b9667c", True, giua, FONT_TIEU_DE)
        viet(ve, (34, -117, 50, 14), thu, 9, MUC, False, giua)
        ve.restore()

        # Hình trên tường trái: nẹp chân tường, cửa sổ và rèm
        ve.save()
        ve.setTransform(mat_trai(), True)
        ve.fillRect(QRectF(-SAU, -10, SAU, 10), QColor("#e6cdd3"))
        ve.fillRect(QRectF(-222, -186, 81, 100), QColor("#ffffff"))
        ve.restore()
        hop(ve, 0, 138, 84, 7, 87, 4, "#dfe5e6")  # bệ cửa sổ nhô ra

    def ve_giuong(self, ve):
        hop(ve, 4, 1, 0, 90, 5, 52, "#f6eef0")     # đầu giường
        hop(ve, 4, 6, 0, 90, 184, 14, "#f6eef0")   # khung giường
        hop(ve, 6, 7, 14, 86, 181, 12, "#eceae2")  # nệm
        hop(ve, 20, 12, 26, 56, 28, 7, "#ffffff")  # gối
        hop(ve, 5, 60, 15, 89, 130, 14, "#ebb3c0")  # chăn
        ve.save()
        ve.setTransform(mat_san(29), True)
        ve.fillRect(QRectF(5, 60, 89, 16), QColor("#fff0f5"))  # mép chăn gấp lại
        for y in (96, 122, 148, 174):
            ve.fillRect(QRectF(5, y, 89, 4), QColor("#fbe6ea"))
        ve.restore()

    def ve_ban_hoc(self, ve):
        # Kệ sách trên tường
        hop(ve, 122, 0, 116, 74, 20, 4, "#f6eef0")
        for x, day_, cao, mau in ((126, 7, 24, "#b9667c"), (133, 6, 27, "#e6b0bd"),
                                  (139, 8, 22, "#fff6f8"), (147, 6, 26, "#a9c7b8"),
                                  (153, 7, 23, "#f3c0a0"), (174, 8, 20, "#b7a3c4"),
                                  (182, 6, 25, "#e6b0bd")):
            hop(ve, x, 2, 120, day_, 15, cao, mau)
        # Bàn học: chân trái, hộc tủ bên phải, mặt bàn
        hop(ve, 122, 6, 0, 5, 44, 58, "#cfd6d8")
        hop(ve, 192, 6, 0, 42, 44, 58, "#e3e8e9")
        ve.save()
        ve.setTransform(mat_phai(50), True)
        for k in range(3):  # ba ngăn kéo nằm trên mặt trước của hộc tủ
            to_mau(ve, None, "#a9b4b8", 1.2)
            ve.drawRect(QRectF(196, -54 + k * 17, 34, 14))
            ve.fillRect(QRectF(208, -49 + k * 17, 10, 2.5), QColor("#6d7a80"))
        ve.restore()
        hop(ve, 118, 2, 58, 120, 52, 4, "#f6eef0")
        # Laptop và ly nước
        hop(ve, 138, 22, 62, 38, 24, 2, "#e2c6ce")
        hop(ve, 138, 19, 62, 38, 2.5, 28, "#c8a3af")
        tru(ve, 190, 40, 62, 4, 9, "#b9667c")
        # Máy phun sương
        x, y, z = self.MAY_PHUN
        tru(ve, x, y, z, 13, 5, "#8fa3ad")
        tru(ve, x, y, z + 5, 13, 14, "#f1f4f4", vom=20)
        tru(ve, x, y, z + 35, 3, 3, "#8fa3ad")

    def ve_chau_cay(self, ve):
        tru(ve, 262, 28, 0, 14, 26, "#dba0ae")
        tru(ve, 262, 28, 21, 15.5, 6, "#e3afbb")
        goc = p(262, 28, 27)
        to_mau(ve, "#4b2b1a")
        ve.drawEllipse(goc, 14, 8)
        for nghieng, dai, mau in ((-62, 48, "#7fa58a"), (58, 50, "#759a80"), (-34, 62, "#8db397"),
                                  (32, 64, "#86ab90"), (-6, 72, "#9bbfa4")):
            ve.save()
            ve.translate(goc)
            ve.rotate(nghieng)
            la = QPainterPath(QPointF(0, 0))
            la.cubicTo(-13, -dai * 0.4, -9, -dai * 0.8, 0, -dai)
            la.cubicTo(9, -dai * 0.8, 13, -dai * 0.4, 0, 0)
            to_mau(ve, mau)
            ve.drawPath(la)
            ve.setPen(QPen(QColor(255, 255, 255, 45), 1))
            ve.drawLine(QPointF(0, -4), QPointF(0, -dai + 6))
            ve.restore()

    def ve_coi(self, ve, mau="#c2645c"):
        hop(ve, 250, 0, 156, 24, 14, 5, "#a39da6")
        tru(ve, 262, 7, 161, 7.5, 9, mau, vom=11)

    def ve_meo(self, ve):
        """Mèo tuxedo nằm trên thảm: bình thường thì ngủ, còi kêu thì mở mắt."""
        den, trang = "#24202c", "#ffffff"
        ve.save()
        ve.translate(p(205, 190))
        ve.scale(1.25, 1.25)
        to_mau(ve, QColor(60, 20, 45, 60))
        ve.drawEllipse(QPointF(1, 4), 34, 13)
        # Đuôi cuộn quanh người, chóp đuôi trắng
        duoi = QPainterPath(QPointF(27, -5))
        duoi.cubicTo(43, 3, 30, 13, 12, 8)
        ve.setBrush(Qt.NoBrush)
        ve.setPen(QPen(QColor(den), 7, Qt.SolidLine, Qt.RoundCap))
        ve.drawPath(duoi)
        ve.setPen(QPen(QColor(trang), 6, Qt.SolidLine, Qt.RoundCap))
        ve.drawLine(QPointF(12, 8), QPointF(14, 8.4))
        # Thân, vệt sáng trên lưng và đùi sau
        to_mau(ve, den)
        ve.drawEllipse(QPointF(5, -9), 28, 16)
        ve.setBrush(Qt.NoBrush)
        ve.setPen(QPen(QColor("#575064"), 1.3, Qt.SolidLine, Qt.RoundCap))
        ve.drawArc(QRectF(-16, -22, 42, 26), 40 * 16, 75 * 16)
        ve.drawArc(QRectF(12, -12, 19, 17), 60 * 16, 130 * 16)
        # Yếm trắng trước ngực và hai chân đi tất trắng
        to_mau(ve, trang)
        ve.drawEllipse(QPointF(-14, -2), 9, 8)
        ve.setPen(QPen(QColor("#cdbcc6"), 0.8))
        ve.drawEllipse(QPointF(-22, 4), 6.5, 3.6)
        ve.drawEllipse(QPointF(-10, 6), 6.5, 3.6)
        # Tai và đầu
        for x in (-29, -14):
            to_mau(ve, den)
            ve.drawPolygon(QPolygonF([QPointF(x - 5.5, -17), QPointF(x + 5.5, -17), QPointF(x, -31)]))
            to_mau(ve, "#eeb4c1")
            ve.drawPolygon(QPolygonF([QPointF(x - 2.5, -19), QPointF(x + 2.5, -19), QPointF(x, -26)]))
        to_mau(ve, den)
        ve.drawEllipse(QPointF(-21.5, -11), 13.5, 11.5)
        # Mặt nạ: vệt trắng giữa trán loe xuống thành mõm trắng
        mat_na = QPainterPath(QPointF(-21.5, -19))
        mat_na.cubicTo(-20.8, -11, -14.5, -9.5, -14, -5)
        mat_na.cubicTo(-14.5, 0.5, -28.5, 0.5, -29, -5)
        mat_na.cubicTo(-28.5, -9.5, -22.2, -11, -21.5, -19)
        to_mau(ve, trang)
        ve.drawPath(mat_na)
        for x in (-28, -15):
            if self.bat[COI]:
                to_mau(ve, "#ffe169")
                ve.drawEllipse(QPointF(x, -13), 3.4, 3.8)
                to_mau(ve, den)
                ve.drawEllipse(QPointF(x, -13), 1.2, 2.8)
            else:
                ve.setBrush(Qt.NoBrush)
                ve.setPen(QPen(QColor("#d8ccd6"), 1.4, Qt.SolidLine, Qt.RoundCap))
                ve.drawArc(QRectF(x - 2.8, -16, 5.6, 4.6), 180 * 16, 180 * 16)
        to_mau(ve, "#eaa7b6")
        ve.drawEllipse(QPointF(-21.5, -7), 1.9, 1.4)
        ve.setPen(QPen(QColor("#8a7482"), 0.9, Qt.SolidLine, Qt.RoundCap))
        ve.drawLine(QPointF(-21.5, -5.6), QPointF(-21.5, -4))
        ve.restore()

    def ve_den_tuyp(self, ve, mau="#c9d2d6"):
        hop(ve, 108, 0, 182, 114, 5, 9, "#eef1f1")
        ve.save()
        ve.setTransform(mat_phai(8), True)
        ve.fillRect(QRectF(109, -188, 6, 8), QColor("#6d7a80"))
        ve.fillRect(QRectF(215, -188, 6, 8), QColor("#6d7a80"))
        to_mau(ve, mau)
        ve.drawRoundedRect(QRectF(114, -187, 102, 6), 3, 3)
        ve.restore()

    def ve_quat(self, ve):
        x, y, z, r = 60, 250, 96, 36
        tru(ve, x, y, 0, 21, 5, "#dfe6ea")
        tru(ve, x, y, 5, 2.6, 78, "#c3ced4")
        tru(ve, x, y, 48, 6, 14, "#dfe6ea")
        hop(ve, x - 16, y - 7, z - 7, 16, 14, 14, "#dfe6ea")  # mô tơ phía sau
        ve.save()
        ve.setTransform(mat_trai(x - 3), True)
        to_mau(ve, None, "#9fb0b9", 1.6)
        ve.drawEllipse(QPointF(-y, -z), r, r)
        ve.restore()

        ve.save()
        ve.setTransform(mat_trai(x + 2), True)
        ve.translate(-y, -z)
        to_mau(ve, QColor(255, 255, 255, 45))
        ve.drawEllipse(QPointF(0, 0), r, r)
        ve.save()
        ve.rotate(self.goc_quat)
        to_mau(ve, "#eaa7b6")
        for _ in range(3):
            canh = QPainterPath(QPointF(0, 0))
            canh.cubicTo(-17, -10, -15, -32, 2, -32)
            canh.cubicTo(15, -31, 12, -13, 0, 0)
            ve.drawPath(canh)
            ve.rotate(120)
        ve.restore()
        ve.restore()

        ve.save()
        ve.setTransform(mat_trai(x + 7), True)  # lồng quạt phía trước
        ve.translate(-y, -z)
        ve.setPen(QPen(QColor(245, 249, 250, 170), 0.8))
        for k in range(20):
            goc = math.radians(k * 18)
            ve.drawLine(QPointF(7 * math.cos(goc), 7 * math.sin(goc)),
                        QPointF(r * math.cos(goc), r * math.sin(goc)))
        to_mau(ve, None, "#f3f7f8", 2.6)
        ve.drawEllipse(QPointF(0, 0), r, r)
        to_mau(ve, "#f3f7f8")
        ve.drawEllipse(QPointF(0, 0), 7, 7)
        ve.restore()

        # Gió thổi dọc theo trục x, ra phía trước quạt
        manh = self.toc_do_quat / 23
        if manh > 0.05:
            for k, (dy, dz) in enumerate(((-20, 8), (4, 20), (18, -4), (-6, -18), (10, 6), (-14, -4))):
                tien = (self.thoi_gian * 0.9 + k / 6) % 1
                mau = QColor(255, 255, 255, int(150 * manh * math.sin(math.pi * tien)))
                ve.setPen(QPen(mau, 1.8, Qt.SolidLine, Qt.RoundCap))
                dau = 76 + 120 * tien
                ve.drawLine(p(dau, y + dy, z + dz), p(dau + 26, y + dy, z + dz))

    def ve_ghe(self, ve):
        for x, y in ((152, 66), (176, 66), (152, 90), (176, 90)):
            hop(ve, x, y, 0, 5, 5, 34, "#d8a2af")
        hop(ve, 149, 63, 34, 35, 35, 5, "#e3b0bc")

    def ve_troi_dem(self, ve):
        ve.save()
        ve.setTransform(mat_trai(), True)
        ve.fillRect(QRectF(-217, -181, 71, 90), QColor("#55618f"))
        to_mau(ve, "#f3e9c4")
        ve.drawEllipse(QPointF(-172, -160), 8, 8)
        # Nhà cao tầng phía xa, vài ô cửa còn sáng
        for x, rong, cao in ((-205, 16, 38), (-189, 13, 52), (-176, 18, 30), (-158, 12, 44)):
            ve.fillRect(QRectF(x, -91 - cao, rong, cao), QColor("#414c77"))
            for k in range(int(cao // 11)):
                sang = "#f5c242" if (k * 3 + rong) % 4 < 2 else "#5f6b9b"
                ve.fillRect(QRectF(x + 3 + (k % 2) * 5, -88 - cao + k * 10, 3, 4), QColor(sang))
        # Khung kính, rồi rèm hai bên (tối theo đèn trong phòng)
        toi = int(160 * (1 - self.do_sang))
        for mau in (QColor("#ffffff"), QColor(52, 34, 72, toi)):
            ve.fillRect(QRectF(-183.5, -181, 4, 90), mau)
            for trai in (-236, -154):
                rem = QColor("#ebb3c0") if mau.alpha() == 255 else mau
                ve.fillRect(QRectF(trai, -192, 27, 112), rem)
        ve.setPen(QPen(QColor(170, 105, 125, 110), 1.2))
        for x in (-229, -222, -215, -147, -140, -133):
            ve.drawLine(QPointF(x, -190), QPointF(x, -81))
        ve.setPen(QPen(QColor(MUC), 2.4, Qt.SolidLine, Qt.RoundCap))
        ve.drawLine(QPointF(-240, -193), QPointF(-123, -193))
        ve.restore()

    def ve_man_hinh(self, ve):
        """Màn hình laptop luôn sáng, đang mở code."""
        ve.save()
        ve.setTransform(mat_phai(21.6), True)
        ve.fillRect(QRectF(140, -88, 34, 23), QColor("#1f2a44"))
        dong = (("#ff8f7a", 0, 9), ("#f5c242", 0, 15), ("#8fd3c0", 4, 18), ("#dfe7f5", 4, 12),
                ("#8fd3c0", 8, 14), ("#ff8f7a", 0, 10))
        for k, (mau, thut, dai) in enumerate(dong):
            ve.fillRect(QRectF(143 + thut, -86 + k * 3.4, dai, 1.7), QColor(mau))
        ve.restore()

    def ve_anh_sang(self, ve):
        # Đèn tuýp sáng lên
        if self.do_sang > 0.01:
            ve.setOpacity(self.do_sang)
            ve.save()
            ve.setTransform(mat_phai(8), True)
            to_mau(ve, "#fffef4")
            ve.drawRoundedRect(QRectF(114, -187, 102, 6), 3, 3)
            ve.translate(165, -184)
            ve.scale(2.1, 1)  # quầng sáng kéo dài theo thân đèn
            quang = QRadialGradient(QPointF(0, 0), 38)
            quang.setColorAt(0, QColor(255, 255, 240, 170))
            quang.setColorAt(1, QColor(255, 255, 240, 0))
            ve.setBrush(quang)
            ve.drawEllipse(QPointF(0, 0), 38, 38)
            ve.restore()
            ve.setOpacity(1)

        # Sương: càng bay lên càng to và nhạt
        ve.setPen(Qt.NoPen)
        for x, y, _, tuoi in self.hat_suong:
            # Phòng sáng thì sương ngả xanh để nổi trên tường nhạt, phòng tối thì trắng
            ve.setBrush(QColor(int(244 - 94 * self.do_sang), int(249 - 59 * self.do_sang),
                               int(252 - 30 * self.do_sang), int(125 * (1 - tuoi / 60))))
            ve.drawEllipse(QPointF(x, y), 3 + tuoi * 0.22, 3 + tuoi * 0.22)

        # Còi chớp khoảng 1 lần / giây, ánh đỏ hắt ra cả phòng
        if self.bat[COI]:
            manh = (1 - math.cos(self.thoi_gian * 6)) / 2
            tam = p(262, 7, 170)
            anh_do = QRadialGradient(tam, 460)
            anh_do.setColorAt(0, QColor(255, 45, 25, int(185 * manh)))
            anh_do.setColorAt(1, QColor(255, 45, 25, 0))
            ve.fillRect(self.rect(), anh_do)
            ve.setOpacity(0.35 + 0.65 * manh)
            self.ve_coi(ve, "#ff4a2e")
            ve.setOpacity(1)


# ==================== BẢNG ĐIỀU KHIỂN ====================

class CongTac(QAbstractButton):
    """Một ô trên ổ cắm điện: lỗ cắm, công tắc có đèn đỏ và tên thiết bị."""

    def __init__(self, ten, cha):
        super().__init__(cha)
        self.ten = ten
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setAccessibleName(f"Công tắc {ten}")
        self.resize(84, 162)

    def paintEvent(self, _):
        bat = self.isChecked()
        ve = QPainter(self)
        ve.setRenderHint(QPainter.Antialiasing)
        # Lỗ cắm
        to_mau(ve, "#e6e4dc")
        ve.drawEllipse(QPointF(42, 30), 19, 19)
        to_mau(ve, MUC)
        ve.drawEllipse(QPointF(35, 30), 3, 3)
        ve.drawEllipse(QPointF(49, 30), 3, 3)
        # Công tắc: bật thì sáng đỏ
        if self.hasFocus():
            to_mau(ve, None, MUC, 2)
            ve.drawRoundedRect(QRectF(14, 56, 56, 46), 8, 8)
        to_mau(ve, "#b4536e" if bat else "#7c6872")
        ve.drawRoundedRect(QRectF(18, 60, 48, 38), 5, 5)
        to_mau(ve, QColor(255, 255, 255, 60 if bat else 25))
        ve.drawRect(QRectF(18, 64 if bat else 88, 48, 5))  # vệt bóng cho biết phím nghiêng phía nào
        viet(ve, (18, 60, 48, 38), "ON" if bat else "OFF", 15, "#ffffff", True, Qt.AlignCenter)
        viet(ve, (6, 122, 72, 38), self.ten, 13, MUC, bat,
             Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap)


class DongHoDo(QWidget):
    """Số đo hiện tại bên trái, đường ghi 60 giây gần nhất bên phải."""

    def __init__(self, ten, don_vi, so_le, khoang, nguong, loi_nhac, bao_khi_cao, cha):
        super().__init__(cha)
        self.ten, self.don_vi, self.so_le = ten, don_vi, so_le
        self.thap_nhat, self.cao_nhat = khoang
        self.nguong, self.loi_nhac, self.bao_khi_cao = nguong, loi_nhac, bao_khi_cao
        self.du_lieu = deque(maxlen=60)
        self.vuot = False
        self.resize(346, 86)

    def cap_nhat(self, gia_tri):
        self.du_lieu.append(gia_tri)
        self.vuot = gia_tri > self.nguong if self.bao_khi_cao else gia_tri < self.nguong
        self.update()

    def paintEvent(self, _):
        if not self.du_lieu:
            return
        ve = QPainter(self)
        ve.setRenderHint(QPainter.Antialiasing)
        mau = DO if self.vuot else MUC
        so = f"{self.du_lieu[-1]:.{self.so_le}f}".replace(".", ",")
        viet(ve, (0, 0, 150, 20), self.ten, 14, CHU_MO)
        viet(ve, (0, 20, 150, 36), f"{so} {self.don_vi}", 28, mau, True, font=FONT_TIEU_DE)
        viet(ve, (0, 58, 180, 18), self.loi_nhac if self.vuot else "", 13, DO, True)

        trai, phai = 184, 306

        def toa_do_y(v):
            ty_le = (v - self.thap_nhat) / (self.cao_nhat - self.thap_nhat)
            return 70 - min(max(ty_le, 0), 1) * 60

        y_nguong = toa_do_y(self.nguong)
        ve.setPen(QPen(QColor(DO), 1, Qt.DashLine))
        ve.drawLine(QPointF(trai, y_nguong), QPointF(phai, y_nguong))
        viet(ve, (phai + 8, y_nguong - 8, 32, 16), str(self.nguong), 12, DO)

        cuoi = len(self.du_lieu) - 1
        cac_diem = [QPointF(phai - (cuoi - i) * (phai - trai) / 59, toa_do_y(v))
                    for i, v in enumerate(self.du_lieu)]
        ve.setPen(QPen(QColor(mau), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        ve.setBrush(Qt.NoBrush)
        ve.drawPolyline(QPolygonF(cac_diem))
        to_mau(ve, mau)
        ve.drawEllipse(cac_diem[-1], 3.5, 3.5)


class CuaSoChinh(QWidget):
    LE = 706  # mép trái của cột điều khiển

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Điều khiển phòng trọ 2.5D")
        self.setFixedSize(1080, 700)
        self.phong = CanPhong(self, lambda ten: self.cong_tac[ten].toggle())

        # 4 công tắc nằm trên ổ cắm điện
        self.cong_tac = {}
        for i, ten in enumerate(THIET_BI):
            nut = CongTac(ten, self)
            nut.move(self.LE + 5 + i * 84, 112)
            nut.toggled.connect(lambda bat, ten=ten: self.khi_bat_tat(ten, bat))
            self.cong_tac[ten] = nut
        for i, (chu, bat) in enumerate((("Bật tất cả", True), ("Tắt tất cả", False))):
            nut = QPushButton(chu, self)
            nut.setGeometry(self.LE + i * 178, 290, 168, 36)
            nut.setCursor(Qt.PointingHandCursor)
            nut.clicked.connect(lambda _, bat=bat: self.dat_tat_ca(bat))
            nut.setStyleSheet(
                f"QPushButton {{ color: {MUC}; background: transparent; font-size: 15px;"
                f" font-family: 'Avenir Next', 'Segoe UI', 'Helvetica Neue';"
                f" font-weight: 600; border: 2px solid {MUC}; }}"
                f"QPushButton:hover, QPushButton:focus {{ color: {NEN}; background: {MUC}; }}")

        # 3 đồng hồ đo
        self.dong_ho_do = [
            DongHoDo("Nhiệt độ", "°C", 1, (24, 38), 33, "Nóng quá, bật quạt đi", True, self),
            DongHoDo("Độ ẩm", "%", 1, (40, 80), 55, "Khô quá, bật phun sương", False, self),
            DongHoDo("Khí gas", "ppm", 0, (150, 350), 300, "Gas cao, bật còi báo", True, self),
        ]
        for i, o in enumerate(self.dong_ho_do):
            o.move(self.LE, 362 + i * 94)

        self.setFocusPolicy(Qt.ClickFocus)
        self.setFocus()  # lúc mới mở chưa chọn công tắc nào
        self.cam_bien = CamBienMoPhong()
        self.doc_cam_bien()
        self.dong_ho = QTimer(self)
        self.dong_ho.timeout.connect(self.doc_cam_bien)
        self.dong_ho.start(1000)

    def khi_bat_tat(self, ten, bat):
        # Có phần cứng thật (ESP32...) thì gửi lệnh Serial / MQTT tại đây
        print(f"{ten}: {'ON' if bat else 'OFF'}")
        self.phong.dat_thiet_bi(ten, bat)

    def dat_tat_ca(self, bat):
        for nut in self.cong_tac.values():
            nut.setChecked(bat)

    def doc_cam_bien(self):
        so_lieu = self.cam_bien.doc(self.cong_tac[QUAT].isChecked(),
                                    self.cong_tac[PHUN_SUONG].isChecked())
        for o, gia_tri in zip(self.dong_ho_do, so_lieu):
            o.cap_nhat(gia_tri)

    def paintEvent(self, _):
        ve = QPainter(self)
        ve.setRenderHint(QPainter.Antialiasing)
        ve.fillRect(self.rect(), QColor(NEN))
        viet(ve, (self.LE, 20, 366, 48), "Điều khiển phòng trọ", 29, MUC, True, font=FONT_TIEU_DE)
        viet(ve, (self.LE, 66, 366, 22), SINH_VIEN, 15, MUC)
        # Dây điện chạy từ ổ cắm vào phòng, rồi tới thân ổ cắm
        day_dien = QPainterPath(QPointF(self.LE + 4, 168))
        day_dien.cubicTo(640, 168, 716, 470, p(DAI, 40, -8).x() - 6, p(DAI, 40, -8).y())
        ve.setBrush(Qt.NoBrush)
        ve.setPen(QPen(QColor(MUC), 4, Qt.SolidLine, Qt.RoundCap))
        ve.drawPath(day_dien)
        to_mau(ve, "#d9d6cb")
        ve.drawRoundedRect(QRectF(self.LE, 116, 346, 112), 14, 14)
        to_mau(ve, "#fbfaf6")
        ve.drawRoundedRect(QRectF(self.LE, 112, 346, 111), 14, 14)
        viet(ve, (self.LE, 662, 366, 18), "Cảm biến: số liệu mô phỏng, 60 giây gần nhất", 13, CHU_MO)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    cua_so = CuaSoChinh()
    cua_so.show()
    sys.exit(app.exec_())
