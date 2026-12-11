# TK-2 · Dương tính giả ngay trên nóc xe ego (r < 2,5 m)

- **Mã:** TK-2
- **Batch:** lo1, lo2, lo3, lo4, lo5, lo6
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** E6
- **Hiện tượng:** Cả 6 lô đều xuất hiện box `Car` (hoặc `Truck` ở `lo2`) nằm chồng ngay lên gốc tọa độ cảm biến (`r < 2,5 m`, `200–650` điểm từ mui/nóc chính xe thu dữ liệu): tổng `31` box trên 36 frame (`lo1`: 6, `lo2`: 1, `lo3`: 7, `lo4`: 5, `lo5`: 5, `lo6`: 7).
- **Bằng chứng:** Thống kê `r < 2,5 m` trên `data/lo1..lo6/prelabel.json`; `ket-qua/audit_log.csv` (`lo2 s05f28:p26`, `lo4 s02f27:p12`, `lo5 s01f40:p18`); `ket-qua/qc.csv` (`lo3 s01f33:p8`, `lo5 s01f18:p16`, `lo6 s01f56:p28`).
- **Ví dụ:** `lo5 s01f40:p18` (`Car`, `xy=(0,26; 0,41)`, `npts=472`); `lo3 s01f33:p8` (`Car`, `xy=(1,20; 0,00)`, `npts=237`); `lo2 s05f28:p26` (`Truck`, `xy=(0,0; -0,2)`, `npts=651`).
- **Tác động:** Che khuất tầm nhìn phía trước trong CVAT 3D (chiếm toàn bộ khung hình gần ở `cam01`/`cam03`) và chắc chắn bị tính là dương tính giả nếu đưa vào huấn luyện/đánh giá.
- **Đề nghị:** Thêm bước lọc cứng loại bỏ các điểm LiDAR và/hoặc box dự đoán nằm trong hộp bao vật lý của chính xe ego (`|x| < 2,5 m, |y| < 1,2 m`).
- **Đã làm:** Ghi nhận đầy đủ ở `audit_log.csv` và `qc.csv`; giữ nguyên chỉ số đếm `box_id` gốc theo quy ước không xóa box đơn lẻ bằng `fix_lot.py` trước khi chấm QC.
