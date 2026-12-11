# Ghi chú script · Nhóm 2A202603221 (Cá nhân)

1. Quy tắc đo cả batch bắt được gì, với ngưỡng nào:
   - `batch_rule_base` (`L-Z`): kiểm tra đồng thời độ lệch đáy trung vị so với mặt đất địa phương `|median(base - ground_z)| > 0,28 m` và so với `REF_BASE` `|median(base) - REF_BASE| > 0,25 m` trên class có `n >= 10` (yêu cầu đủ `10` box có `ground_z`). Bắt đúng **`lo6: L-Z`** (`Car` `median_base = -1,23 m`, `median(base - ground_z) = +0,518 m`, `n=128`; `Cyclist` `median_base = -0,89 m`, `median(base - ground_z) = +0,555 m`, `n=59`).
   - `batch_rule_size` (`L-SIZE`): tính trung vị `(l, w, h)` và tỷ lệ nằm trong Bảng 4.3 cho class có `n >= 10`, cảnh báo khi `inside_4_3 < 0,25` và có `>= 2` chiều trung vị nằm ngoài Bảng 4.3. Bắt đúng **`lo4: L-SIZE`** (`Car`: `3,54 × 1,486 × 1,274 m`, `0,0%` trong Bảng 4.3, `3/3` chiều thấp hơn cận dưới, `n=135`).
   - `batch_rule_xy_offset` (`L-XY`): tính độ lệch tâm `points_in` và kiểm tra dịch chuyển đồng loạt `(dx, dy)` trên lưới `[-0,8; 0,8] m` (bước `0,2 m`) đối với `Car` (`3 < r < 35 m`, `n=93` mẫu). Cảnh báo khi mức tăng điểm LiDAR lọt vào box `gain_ratio > 0,25` và `hypot(dx, dy) >= 0,25 m`. Bắt đúng **`lo1: L-XY`** (`pts_in` tăng `+53,0%` từ `18.568` lên `28.411` điểm khi dịch `(-0,4; +0,4) m`).
   - `batch_rule_cyclist_yaw` (`L-YAW`): đo tỷ lệ `Cyclist` quay ngược (`> 135°`) so với `Car` gần nhất trong `8 m` (`n_pairs >= 10`, ngưỡng `> 0,38`). Bắt đúng **`lo3: L-YAW`** (`7/17 = 41,2%` cặp quay ngược).
   - `batch_rule_error_rates`: tổng hợp tỷ lệ cờ box `E2`, `E3`, `E6` theo lô để định hướng chọn box mở ở T4.

2. Cảnh báo nhầm đã thấy (batch nào, vì sao):
   - Bản starter `batch_rule_base` (chỉ so `median(base)` với `REF_BASE` ở ngưỡng `0,25 m` và `n >= 5`) đã **cảnh báo nhầm `L-Z` ở `lo1`, `lo3`, `lo4`**:
     - `lo1` (`Cyclist` `-1,183` vs `-1,56`) và `lo4` (`Cyclist` `-1,139` vs `-1,56`): do làn xe đạp/vỉa hè nằm cao hơn mặt đường nhựa ~`0,2 m` (`base - ground_z` chỉ là `+0,209 m` và `+0,213 m`), và nhiều box ma trên bụi cây cao.
     - `lo3` (`Pedestrian` `-1,73` vs `-1,46`): mẫu quá nhỏ (`n=7`) và `base - ground_z = +0,005 m` hoàn toàn bình thường.
   - Sau khi kết hợp điều kiện kép (`|median(base - ground_z)| > 0,28` và `n >= 10`), cả 3 cảnh báo nhầm này được loại bỏ hoàn toàn.
   - Với `L-YAW`: `lo6` có `10/27 = 37,0%` `Cyclist` ngược hướng `Car` gần nhất do đường xe đạp đi hai chiều và một số lỗi `E1` lẻ; ngưỡng `> 0,38` giúp tránh báo nhầm `lo6` thành `L-YAW`, nhưng vẫn phải xác minh bằng camera ở T4.

3. Thứ script không bắt được và cách nhóm bù bằng cách mở box:
   - **Ngược hướng `180°` trên `Car`** hoặc **xoay trên `Cyclist` đứng một mình** (không có `Car` trong `8 m`): script không nhận biết được đầu–đuôi xe từ LiDAR đơn thuần. Bù bằng cách mở camera chiếu 3D (xem vạch xanh `+X` đầu xe) ở mỗi lô.
   - **Box ma (`E6`) có `>= 5` điểm LiDAR** (trên hàng rào, dải cây, cột đèn, hoặc box vẽ trên chính xe ego tại `r < 2,5 m`) và **sót vật (`E5`)** / **sai class (`E4`)**: quy tắc box chỉ đo `npts < 5`, bỏ sót hàng chục box ma trên bụi cây/cột đèn và không biết vật nào bị thiếu. Bù bằng cách mở các box có `score` thấp / gắn cờ `E2`/`E3`/`E6` và quan sát đồng thời các camera `cam01`, `cam05`–`cam09`.
   - **Lỗi `L-OTHER`** hoặc lỗi chỉ xuất hiện ở `Truck`/`Bus` ít mẫu (`lo2` có `2` `Bus`, `8` `Truck` trong `50 m`): dưới ngưỡng `n >= 10`, script không đánh giá được độ lệch hệ thống nên phải kiểm tra thủ công các `Bus`/`Truck` ở `lo2`.
