# Pre-label có tiết kiệm công không · Nhóm 2A202603221 (Cá nhân)

Frame Day 24/14 đã đo: `s02f10` (từ tập `D14-2A202603221-B`) · bản CSV sau khi sửa 10 box đầu (`pp_id` 0–9): `local/t1_final.csv` · lệnh: `python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s02f10` (và đối chiếu `local/day24_v1.csv`).

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa | 15 | 1 | 0 | 0 | 0,5 |
| pre-label → Day 24 v1 | 13 | 2 | 1 | 1 | 2,3 |
| bản bạn sửa → Day 24 v1 | 14 | 1 | 1 | 1 | 1,8 |

Vẽ mới toàn bộ tốn `1 × 16 = 16,0`. Sửa pre-label hoàn chỉnh đến `day24_v1.csv` chỉ tốn `2,3` công, tiết kiệm được **85,6%** (`13,7 / 16,0`) so với vẽ tay từ đầu. Sau khi xử lý 10 box đầu theo `pp_id` (`0–9`, sửa `pp_id=2` từ `Car` sang `Truck` kích thước `4,25 × 1,75 × 1,92 m`), công sửa còn lại so với `day24_v1.csv` là `1,8` (gồm 1 box ở phần sau `pp_id=10` cần hạ `z`, 1 box ma `pp_id=13` cần xóa và 1 `Bus` bị sót cần thêm).

Một lỗi `checks.py` (bộ quy tắc box trong `src/batch_checks.py`) bắt được: **`E2` (đáy box lệch mặt đất > 0,3 m)** ở `p11` (`pp_id=10`, `Car`, `base=-1,23 m` vs `ground_z=-1,89 m`, lệch `0,66 m`) và `p14` (`pp_id=13`, `Pedestrian`, `base=-2,08 m` vs `ground_z=-1,46 m`, lệch `0,62 m`). · Một lỗi nó bỏ sót: **`E4` (sai class) ở `p3` (`pp_id=2`, gán `Car` thay vì `Truck`)** và **`E5` (sót hẳn `Bus` dài `11,00 m` ở `(11,25; 15,40)`)** vì quy tắc box chỉ kiểm tra các box có sẵn và không có rule phân loại/đối chiếu ảnh; ngoài ra `p14` có `21` điểm nhiễu bên trong nên vượt ngưỡng `< 5` điểm của `rule_points`, bỏ sót `E6`.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| `s02f10` | `p1` (`pp_id=0`) | `Car` | 0,9518 | Khoảng cách gần (`11,0 m`), `786` điểm LiDAR trong box, kích thước `4,23 × 1,86 × 1,42 m` nằm gọn trong Bảng 4.3 và khớp đáy `-1,67 m` vs `ground_z=-1,84 m`. |
| `s02f10` | `p8` (`pp_id=7`) | `Car` | 0,8595 | `1259` điểm LiDAR bám rõ hình chữ L thân xe ở `11,3 m`, kích thước `4,46 × 1,82 × 1,48 m` rất sát Car điển hình (`4,42 × 1,80 × 1,55 m`). |
| `s02f10` | `p13` (`pp_id=12`) | `Cyclist` | 0,6169 | Ở gần `8,5 m`, `314` điểm trong box, đáy `-1,68 m` sát mặt đường (`ground_z=-1,78 m`), kích thước `2,09 × 0,68 × 1,67 m` chuẩn xe hai bánh có người lái. |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| `s02f10` | `p3` (`pp_id=2`) | `Car` | 0,9011 | Dù `score=0,9011` cao và có `1055` điểm, chiều dài chỉ `3,67 m` (nhỏ hơn ngưỡng `3,8 m` của Bảng 4.3) và `base=-1,52 m` lệch `ground_z=-1,87 m` (`0,35 m`); thực tế là `Truck` (`4,25 × 1,75 × 1,92 m`). |
| `s02f10` | `p11` (`pp_id=10`) | `Car` | 0,7623 | Kích thước ngắn/hẹp bất thường (`3,46 × 1,58 × 1,35 m`, dưới cận dưới Bảng 4.3) và `base=-1,23 m` bay cao hơn `ground_z=-1,89 m` tới `0,66 m`. |
| `s02f10` | `p14` (`pp_id=13`) | `Pedestrian` | 0,6017 | Ở khoảng `24,6 m` nhưng chỉ có `21` điểm, `base=-2,08 m` chìm sâu dưới `ground_z=-1,46 m` (`0,62 m`), thực tế là box ma (`E6`) trên cụm bụi cây/vỉa hè. |

Tôi tin model ở **lớp `Car` và `Cyclist` trong phạm vi `< 25 m` khi `score >= 0,80` và đáy khớp mặt đất địa phương**, vì số điểm LiDAR dày (`> 200` điểm) giúp kích thước và vị trí ổn định; ngược lại không tin ở lớp xe lớn (`Truck`/`Bus`) hay box có `score < 0,75` hoặc `|base - ground_z| > 0,3 m`.
