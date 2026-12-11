# TK-1 · Box ma trên bụi cây, hàng rào và thân cây ở cả 5 lô PointPillars

- **Mã:** TK-1
- **Batch:** lo1, lo3, lo4, lo5, lo6
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E6
- **Hiện tượng:** Model PointPillars sinh hàng loạt box `Car` và `Cyclist`/`Pedestrian` giả trên hàng rào, bụi cây dải phân cách và thân cây dọc vỉa hè, chiếm 30–50% số lỗi trong mẫu QC ở `lo1` (4/10), `lo3` (2/8), `lo5` (4/10) và `lo6` (4/13).
- **Bằng chứng:** `ket-qua/qc.csv` (các dòng `E6` ở `lo1, lo3, lo4, lo5, lo6`); `ket-qua/audit_log.csv` dòng `lo1 s01f59:p32`, `lo5 s01f40:p29`, `lo5 s02f33:p18`; ảnh camera `cam01`/`cam07`/`cam08` cho thấy chỉ có bụi cây/rào trắng, không có phương tiện hay người.
- **Ví dụ:** `lo5 s04f13:p6` (`Car`, `r=9,6 m`, `npts=223` trên rào công trình); `lo5 s01f18:p21` (`Pedestrian`, `r=14,2 m`, `npts=122` trên thân cây, `base-gz=+0,74 m`); `lo1 s01f59:p33` (`Cyclist`, `r=15,3 m`, `npts=314` trên dải cây).
- **Tác động:** Làm tăng mạnh chi phí xóa box (`0,3`/box) và khiến `qc_sample.py summary` cảnh báo vượt `30%` lỗi lặp ở `lo1`, `lo3`, `lo5` dù không phải lỗi cả lô. Vì cụm cây có `100–350` điểm LiDAR, rule `npts < 5` không lọc được.
- **Đề nghị:** Đội model cần bổ sung dữ liệu negative mining trên bụi cây/hàng rào/cột đèn và lọc post-processing bằng điểm phản xạ/ngữ cảnh chiều cao mặt đường hoặc chiếu chéo camera.
- **Đã làm:** Không sửa/xóa hàng loạt bằng `fix_lot.py` vì đây là lỗi lẻ của model trên mọi lô PointPillars; giữ nguyên và ghi nhận vào phiếu lỗi để Release lô.
