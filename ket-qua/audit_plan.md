# Kế hoạch kiểm định · Nhóm 2A202603221 (Cá nhân)

> Ghi chú làm cá nhân: toàn bộ quy trình 40 lượt soi và 6 lô (`lo1`–`lo6`, mỗi lô 6 frame) do một người (`P1`, MSSV `202603221`) thực hiện tuần tự, không tách máy hay đổi người giữa các vòng.

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

Từ thống kê ban đầu `python check_setup.py --data data --counts`:
- `lo1`: 6 frame, `{'Car': 142, 'Cyclist': 69, 'Pedestrian': 9}` (tổng 220)
- `lo2`: 6 frame, `{'Bus': 4, 'Car': 82, 'Cyclist': 34, 'Pedestrian': 14, 'Truck': 11}` (tổng 145)
- `lo3`: 6 frame, `{'Car': 138, 'Cyclist': 38, 'Pedestrian': 7}` (tổng 183)
- `lo4`: 6 frame, `{'Car': 135, 'Cyclist': 30, 'Pedestrian': 5}` (tổng 170)
- `lo5`: 6 frame, `{'Car': 123, 'Cyclist': 49, 'Pedestrian': 10}` (tổng 182)
- `lo6`: 6 frame, `{'Car': 128, 'Cyclist': 59, 'Pedestrian': 5}` (tổng 192)

Các giả thuyết trước khi soi box:

- **H1 (Lỗi độ cao `L-Z` do sai chuẩn trục z hoặc ground offset):** Một hoặc nhiều lô trong `lo1`–`lo6` có độ cao đáy box (`z - h/2`) bị dịch hệ thống so với mặt đất địa phương `ground_z` và so với mức tham chiếu VF (`Car: -1,74 m`, `Cyclist: -1,56 m`). **Bác bỏ nếu** `|median(base - ground_z)| <= 0,15 m` và `|median(base) - REF_BASE| <= 0,20 m` trên mọi class có `n >= 5` của lô đó.
- **H2 (Lỗi kích thước `L-SIZE` trên cả một class hoặc toàn lô):** Do sai scale hoặc hậu xử lý kích thước, một lô sẽ có phân bố `(l, w, h)` lệch hẳn khỏi Bảng 4.3 và khỏi các lô còn lại. **Bác bỏ nếu** tỷ lệ box nằm trong Bảng 4.3 của `Car` đạt `>= 40%` và trung vị `(l, w, h)` của `Car` nằm trong khoảng `3,8–5,3 × 1,7–2,1 × 1,4–2,1 m` (lệch dưới `10%` so với trung vị các lô còn lại).
- **H3 (Lỗi ngược hướng `L-YAW` trên `Cyclist` hoặc phương tiện):** Các lô có mật độ `Cyclist` cao bất thường (`lo1`: 69, `lo6`: 59, `lo5`: 49) hoặc model 3-class dễ bị lật hướng `180°` trên lớp đối xứng gần như `Cyclist` hoặc `Car`. **Bác bỏ nếu** tỷ lệ `Cyclist` có `yaw` ngược chiều (`> 135°`) so với `Car` lân cận trong bán kính `8 m` dưới `30%`, VÀ khi mở xem camera `>= 2` box nghi ngờ vẫn đúng hướng đầu–đuôi.
- **H4 (Lỗi dịch vị trí ngang `L-XY` hoặc lệch nguồn sinh dữ liệu ở `lo2`):** `lo2` là lô duy nhất có `Bus` (4) và `Truck` (11) và tổng số box ít hơn hẳn (`145` vs `170–220`), có thể thuộc nguồn/model khác hoặc có độ lệch tâm ngang giữa box và cụm điểm LiDAR bên trong. **Bác bỏ nếu** độ lệch trung vị giữa tâm box `(x, y)` và trọng tâm cụm điểm bên trong `points_in` (sau khi xét vùng gần `< 20 m`) nhỏ hơn `0,35 m` và kiểm tra camera trên mẫu đại diện không thấy dịch chuyển hệ thống theo trục `x` hoặc `y`.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (`z - h/2`) và `median(base - ground_z)` | `Car`, `Truck`, `Bus`, `Cyclist`, `Pedestrian` (`n >= 5`) | `REF_BASE` trong README và `ctx.ground_z` | `|median(base - ground_z)| > 0,20 m` hoặc lệch `REF_BASE` > `0,25 m` (kèm đối chiếu `ground_z` để tránh báo nhầm do dốc/vỉa hè) |
| Trung vị `(l, w, h)` và tỷ lệ nằm trong Bảng 4.3 | Từng class (`n >= 5`) | Bảng 4.3 và trung vị các lô khác | Tỷ lệ trong Bảng 4.3 của `Car < 0,30` hoặc trung vị `l, w, h` lệch `> 12%` so với trung vị liên lô |
| Độ lệch ngang `(dx, dy)` và khoảng cách `hypot(dx, dy)` giữa tâm box và tâm cụm `points_in` | `Car`, `Cyclist` (box có `>= 20` điểm, tầm `< 25 m`) | Trọng tâm cụm điểm LiDAR bên trong box | Độ lệch trung vị có hướng `|med(dx)| > 0,30 m` hoặc `|med(dy)| > 0,30 m` (dấu hiệu `L-XY`) |
| Tỷ lệ `Cyclist` lệch `yaw > 135°` so với `Car` gần nhất trong `8 m` | `Cyclist` (có `Car` lân cận `<= 8 m`, `n >= 5` cặp) | Hướng các `Car` lân cận (và xác nhận trên camera) | Tỷ lệ ngược hướng `> 0,40` trên `>= 5` cặp |
| Tỷ lệ box bị cảnh báo theo từng mã `E2`, `E3`, `E6` | Từng class và toàn lô | Ngưỡng nền của các lô sạch | Tỷ lệ `E2 > 0,35` hoặc `E3 > 0,50` hoặc `E6 > 0,30` |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 (Xác nhận) | Vòng 3 (Xác minh sau sửa) | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 4 | 2 | 1 | 7 |
| lo2 | 0 | 4 | 2 | 1 | 7 |
| lo3 | 0 | 4 | 2 | 0 | 6 |
| lo4 | 0 | 4 | 2 | 1 | 7 |
| lo5 | 0 | 4 | 2 | 0 | 6 |
| lo6 | 0 | 4 | 2 | 1 | 7 |
| **Cộng** | **0** | **24** | **12** | **4** | **40** |

Cách rút box: Với mỗi lô, mở tối đa 3–4 box có dấu hiệu mạnh nhất từ `flags.csv` / `batch_report.json` (ưu tiên `Car` tầm gần `< 25 m` có nhiều điểm LiDAR và `Cyclist` bị nghi `L-YAW`/`L-Z`, cộng 1 box chọn ngẫu nhiên có seed nếu lô không bị cảnh báo). Nếu lô có phép sửa toàn lô, dành ít nhất 2 lượt mở box **khác** ở vòng 3 để xác minh sau sửa. Tổng cộng luôn `<= 40` lượt (`opened=Y`).

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một batch: mở tối đa `3–4` box đại diện (gồm góc nhìn bên/top LiDAR và ảnh camera chiếu 3D) để xác nhận trước khi sửa cả batch; nếu mâu thuẫn với ảnh camera hoặc chỉ do `n` nhỏ (`< 5` box) thì dừng sửa và chuyển sang điều tra lại.
- Coi batch không có lỗi hàng loạt khi không có quy tắc `batch_rule_*` nào vượt ngưỡng trên class có `n >= 10` (sau khi kiểm soát dốc mặt đường `ground_z`), vẫn mở ngẫu nhiên `2–4` box tầm gần/vừa để tránh bỏ sót lỗi không nằm trong script (như lật đầu–đuôi `180°` trên `Car` hoặc lỗi lẻ `E4`/`E5`/`E6`).
- Kết luận là lỗi hàng loạt (`L-*`) khi vừa có **chỉ số thống kê cả lô** lệch rõ rệt so với các lô còn lại / Bảng 4.3 / `ground_z` trên `>= 10` box cùng class (hoặc toàn lô), vừa có **ít nhất 2–3 box mở thực tế** xác nhận cùng một hướng/độ lớn sai lệch trên point cloud và camera.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- Không thay đổi trước khi chạy script T3.
