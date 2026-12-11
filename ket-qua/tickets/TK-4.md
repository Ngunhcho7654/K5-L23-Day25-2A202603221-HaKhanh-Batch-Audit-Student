# TK-4 · Sai lệch độ cao đáy (E2) và ngược hướng (E1) cục bộ trên làn xe đạp/vỉa hè nâng cao

- **Mã:** TK-4
- **Batch:** lo1, lo4, lo6 (tổng quát mọi lô PointPillars)
- **Mức:** nhe (nhỏ)
- **Trạng thái:** mở
- **Kiểu:** E1
- **Hiện tượng:** Ngay cả ở các lô không bị lỗi `L-YAW` hay `L-Z`, một số `Cyclist` trên làn đường hai chiều vẫn bị model dự đoán ngược hướng `180°` (`E1`), tiêu biểu `lo6` có `10/27 (37,0%)` cặp `Cyclist` ngược hướng `Car` lân cận; đồng thời các box `Cyclist` trên vỉa hè/làn xe đạp nâng cao khiến `base - ground_z` lệch `+0,21` đến `+0,31 m` (`lo1`, `lo4`) dù box bám đúng mặt vỉa hè.
- **Bằng chứng:** `ket-qua/batch_report.json` (`lo1`, `lo4`, `lo6`); `ket-qua/audit_log.csv` dòng `lo6 s01f43:p23`; ảnh camera `cam07` ở `lo6 s01f43` (`p5` `yaw=178°` và `p23` `yaw=4°` đều ngược đầu xe trên làn xe đạp hai chiều, trong khi `lo6 s02f34:p28`, `s03f57:p22`, `s05f41:p27` vẫn đúng hướng).
- **Ví dụ:** `lo6 s01f43:p23` (`Cyclist`, `xy=(-0,08; -9,47)`, `yaw=4°` ngược hướng người đạp xe trên `cam07`); `lo6 s01f43:p5` (`Cyclist`, `xy=(1,75; -10,69)`, `yaw=178°` ngược hướng xe máy điện trên `cam07`).
- **Tác động:** Làm tỷ lệ cảnh báo giả `E2` ở lớp `Cyclist` tăng cao khi đánh giá bằng ngưỡng mặt đường phẳng, và đòi hỏi người gán kiểm tra hướng đầu–đuôi xe hai bánh trên camera.
- **Đề nghị:** Bổ sung dữ liệu xe hai bánh đi hai chiều khi huấn luyện hướng `yaw` của PointPillars và dùng ước lượng mặt đất cục bộ bán kính hẹp hơn hoặc phân đoạn mặt vỉa hè cho `ground_z`.
- **Đã làm:** Phân biệt rõ lỗi `L-YAW` hệ thống ở `lo3` (đã sửa) với lỗi `E1` cục bộ ở `lo6` (không xoay cả lô để tránh làm hỏng các xe đúng hướng).
