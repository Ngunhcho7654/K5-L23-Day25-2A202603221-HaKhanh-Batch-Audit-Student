# TK-3 · Sót và gán nhầm nhãn xe cỡ lớn (Bus/Truck thành Car) do lệch miền 3-class

- **Mã:** TK-3
- **Batch:** lo4, lo6 (và mọi lô PointPillars `lo1, lo3, lo4, lo5, lo6`)
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E4
- **Hiện tượng:** Khác với `lo2` (`4 Bus`, `11 Truck`), toàn bộ 5 lô PointPillars (`lo1, lo3, lo4, lo5, lo6`, tổng `947` box) có **0 `Bus` và 0 `Truck`**; các xe buýt/tải thật trong cảnh bị gán nhầm thành `Car` hoặc bị cắt ngắn, hoặc bỏ sót (`E5`).
- **Bằng chứng:** Thống kê `check_setup.py --counts`; đối chiếu T1 `s02f10:p3` (`Truck` bị gán `Car`, `s02f10` sót `Bus` `11,0 m`); `ket-qua/qc.csv` tại `lo4 s03f52:p29` (`cam09`) và `lo6 s03f57:p34` (`cam09`), ảnh camera cho thấy rõ xe buýt nhưng box mang nhãn `Car`.
- **Ví dụ:** `lo4 s03f52:p29` (`Car`, `r=46,2 m`, thực tế là xe buýt trên `cam09`); `lo6 s03f57:p34` (`Car`, `r=15,2 m`, thực tế là xe buýt sau dải cây trên `cam09`).
- **Tác động:** Gây sai lệch class nghiêm trọng với phương tiện cỡ lớn (chi phí sửa `0,5`/box nếu bắt được đầu xe, `1,0`/box nếu sót hoàn toàn) và làm giảm an toàn nếu hệ thống ước lượng kích thước xe buýt bằng hộp `Car` (`~4,1 m` thay vì `~11–12 m`).
- **Đề nghị:** Đội model cần fine-tune PointPillars trên đủ 5 class của tập VF (bổ sung `Bus`, `Truck`) thay vì dùng trực tiếp trọng số pre-train 3 class từ KITTI.
- **Đã làm:** Ghi nhận các trường hợp quan sát được vào `qc.csv` và `model_defect_report.md`; không thể sửa bằng phép biến đổi hình học toàn lô.
