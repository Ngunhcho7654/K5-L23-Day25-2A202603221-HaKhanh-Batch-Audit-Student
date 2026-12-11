# Báo cáo lỗi model · Nhóm 2A202603221 (Cá nhân)

## 1. Tóm tắt

Trong 6 lô pre-label (`lo1`–`lo6`, mỗi lô 6 frame), phát hiện **4 lô bị lỗi cả lô** (`lo1: L-XY` dịch ngang `(+0,38; -0,34)` m; `lo3: L-YAW` đảo ngược `180°` toàn bộ `Cyclist`; `lo4: L-SIZE` co nhỏ `Car` còn ~`0,86×`; `lo6: L-Z` nâng độ cao `+0,50` m toàn lô) và **2 lô sạch ở cấp độ lô** (`lo2: L-NONE`, `lo5: L-NONE`). Cả 4 lô lỗi đã được sửa bằng một phép biến đổi toàn lô/class với `scripts/fix_lot.py`, đưa toàn bộ 6 lô về `L-NONE` trong `ket-qua/batch_report_sau_sua.json`. Ngoài lỗi cả lô, model PointPillars (trên cả 5 lô `lo1, lo3, lo4, lo5, lo6`) còn bộc lộ hai lỗi hệ thống của bản thân model: sinh nhiều box ma `E6` trên bụi cây/hàng rào/xe ego và bỏ sót/gán nhầm `Bus`/`Truck` thành `Car` (`E4`/`E5`).

## 2. Lỗi theo class × khoảng cách × batch

Tỷ lệ box bị gắn cờ lỗi box (`E2`, `E3`, `E6`) trong `ket-qua/flags.csv` trên dữ liệu pre-label gốc (tổng `516` cờ):

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 10/29 (34%) | 22/55 (40%) | 24/57 (42%) | `flags.csv` + `lo1/prelabel.json` |
| lo1 | Cyclist | 7/9 (78%) | 23/35 (66%) | 8/25 (32%) | `flags.csv` + `lo1/prelabel.json` |
| lo1 | Pedestrian | 0/1 (0%) | 2/3 (67%) | 4/5 (80%) | `flags.csv` + `lo1/prelabel.json` |
| lo2 | Car | 1/17 (6%) | 3/17 (18%) | 4/27 (15%) | `flags.csv` + `lo2/prelabel.json` |
| lo2 | Truck | 0/3 (0%) | 1/3 (33%) | 0/2 (0%) | `flags.csv` + `lo2/prelabel.json` |
| lo2 | Bus | 0/0 (0%) | 0/0 (0%) | 1/2 (50%) | `flags.csv` + `lo2/prelabel.json` |
| lo2 | Cyclist | 0/3 (0%) | 5/16 (31%) | 4/11 (36%) | `flags.csv` + `lo2/prelabel.json` |
| lo2 | Pedestrian | 1/3 (33%) | 0/5 (0%) | 1/5 (20%) | `flags.csv` + `lo2/prelabel.json` |
| lo3 | Car | 4/31 (13%) | 6/43 (14%) | 23/64 (36%) | `flags.csv` + `lo3/prelabel.json` |
| lo3 | Cyclist | 4/9 (44%) | 5/15 (33%) | 6/14 (43%) | `flags.csv` + `lo3/prelabel.json` |
| lo3 | Pedestrian | 0/0 (0%) | 1/3 (33%) | 2/4 (50%) | `flags.csv` + `lo3/prelabel.json` |
| lo4 | Car | 17/28 (61%) | 24/51 (47%) | 24/56 (43%) | `flags.csv` + `lo4/prelabel.json` |
| lo4 | Cyclist | 3/4 (75%) | 10/16 (62%) | 1/10 (10%) | `flags.csv` + `lo4/prelabel.json` |
| lo4 | Pedestrian | 0/0 (0%) | 0/2 (0%) | 2/3 (67%) | `flags.csv` + `lo4/prelabel.json` |
| lo5 | Car | 8/29 (28%) | 17/36 (47%) | 16/58 (28%) | `flags.csv` + `lo5/prelabel.json` |
| lo5 | Cyclist | 3/4 (75%) | 9/24 (38%) | 6/21 (29%) | `flags.csv` + `lo5/prelabel.json` |
| lo5 | Pedestrian | 2/2 (100%) | 3/6 (50%) | 2/2 (100%) | `flags.csv` + `lo5/prelabel.json` |
| lo6 | Car | 29/32 (91%) | 32/51 (63%) | 32/45 (71%) | `flags.csv` + `lo6/prelabel.json` |
| lo6 | Cyclist | 9/9 (100%) | 25/31 (81%) | 6/19 (32%) | `flags.csv` + `lo6/prelabel.json` |
| lo6 | Pedestrian | 0/0 (0%) | 2/3 (67%) | 2/2 (100%) | `flags.csv` + `lo6/prelabel.json` |

Ghi chú: sau khi sửa toàn lô, số cờ box giảm từ `516` xuống `396` (riêng `lo4` `E3` giảm `49 -> 2`; `lo6` `E2` giảm `135 -> 76`; `lo1` `E6` giảm `18 -> 5`; `lo3` `Cyclist` ngược hướng `Car` giảm `41,2% -> 17,6%`).

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | `quy trình` (sai lệch dịch chuyển ngoại chuẩn / xuất tọa độ ngang `dx=+0,38; dy=-0,34 m`) | Toàn bộ 3 class dịch cùng hướng; sau `--dx -0.38 --dy 0.34`, điểm LiDAR trong box tăng `+60,1%` (`23.508 -> 37.625`). |
| lo2 | `nhãn` / `model` (chỉ có lỗi lẻ `E4`/`E6`, không lỗi cả lô) | Không có chỉ số `batch_rule_*` vượt ngưỡng; QC chỉ có `1/9` lỗi chính (`s05f28:p3` gán nhầm đuôi xe con thành `Cyclist`). |
| lo3 | `quy trình` (lỗi hậu xử lý / đổi hệ trục góc `yaw` `+180°` riêng cho `Cyclist`) | Trên cùng cảnh `s03`, các `Cyclist` ở `lo3` lệch đúng `180°` so với `lo4` và `lo6`, trong khi `Car` khớp `100%`. |
| lo4 | `quy trình` (lỗi hệ số scale `~0,86×` khi xuất kích thước class `Car`) | Trung vị `Car` là `3,54 × 1,49 × 1,27 m` (`0,0%` trong Bảng 4.3), `Cyclist`/`Pedestrian` giữ nguyên kích thước chuẩn. |
| lo5 | `model` (PointPillars gốc không cài lỗi cả lô, nhưng nhiều box ma trên cây/rào/ego) | `5/10` mẫu QC bị `E6` (`s01f18:p16` trên xe ego, `s04f13:p6` trên hàng rào, `s01f18:p21` trên thân cây), lặp lại tương tự ở `lo1, lo3, lo4, lo6`. |
| lo6 | `cảm biến` / `quy trình` (lệch hiệu chuẩn độ cao `dz=+0,50 m` toàn bộ point cloud/nhãn) | Cả 3 class đều bay cao `+0,50 m`: `median(base - ground_z)` là `+0,518 m` (`Car`) và `+0,555 m` (`Cyclist`); sau `--dz -0.5` về `+0,018` và `+0,055 m`. |

## 4. So với Day 24 (và các điểm yếu từ Day 13–14)

Đối chiếu trực tiếp với các điểm yếu ghi nhận ở bài làm cá nhân trước đây (Day 13/14 trên cùng bộ dữ liệu VF):
1. **Điểm yếu ở Day 13/14 #1 — Chạm đường (`z_bottom`) và vật ở xa `30–50 m` bị che khuất:** Ở Day 13 có `5/98` box tự gán bị lơ lửng phải hạ đáy, và dễ ước lượng thiếu chiều dài xe bị che ở tầm `30–41 m`. Trên dữ liệu Day 25, lỗi lơ lửng không chỉ xảy ra lẻ tẻ mà còn có thể bùng phát thành lỗi hệ thống toàn lô (`lo6` nâng toàn bộ `+0,50 m` khiến `91%` `Car < 15 m` bị cờ `E2`), nhưng lại dễ phát hiện và sửa hàng loạt bằng `batch_rule_base` + `fix_lot.py --dz -0.5` so với sửa từng box.
2. **Điểm yếu ở Day 13/14 #2 — Phân biệt lớp xe cỡ lớn (`Bus`/`Truck` vs `Car`) và box ma trên dải cây/vỉa hè:** Ở Day 13/14 đã ghi nhận khó khăn phân biệt xe van/chuyên dụng và đặc trưng PointPillars (train trên KITTI 3-class `Car`/`Cyclist`/`Pedestrian`) bỏ sót hoặc cắt nhỏ `Bus`/`Truck` thành `Car` (`s02f10:p3` ở T1, `lo4 s03f52:p29`, `lo6 s03f57:p34` ở QC) đồng thời sinh hàng loạt dương tính giả trên bụi cây/hàng rào/nóc xe ego (`E6`). Điểm khác biệt lớn nhất: người gán nhãn không bao giờ vẽ nhầm `Car` ngay trên nóc xe ego (`r < 2,5 m`) hay quay ngược toàn bộ `Cyclist` một lô (`lo3`), nhưng model lại tạo ra các lỗi lẻ `E6` có mật độ điểm rất cao (`200–500` điểm từ tán cây/hàng rào), khiến quy tắc lọc thô `npts < 5` ở Day 24 bỏ sót hoàn toàn.

## 5. Chưa xem

- **Các box ngoài bán kính `50 m`:** Toàn bộ `batch_checks.py` và `qc_sample.py` chỉ xét trong `50 m`, nên các box xa hơn (ví dụ `2` `Bus` ngoài `50 m` ở `lo2` và vài xe con ở cuối đường) chưa được kiểm định hình học.
- **Tỷ lệ bỏ sót vật thật (`E5`) trên toàn bộ 36 frame:** Do ngân sách mở box giới hạn `40` lượt và quy trình `qc.csv` chỉ rút từ các box đã có sẵn trong file JSON, chưa rà soát toàn diện các vật bị model bỏ sót (nhất là `Pedestrian` và `Bus`/`Truck` trong các lô PointPillars `lo1, lo3, lo4, lo5, lo6`).
- **Lớp `Pedestrian` có mẫu nhỏ (`n = 5–10` ở `lo1, lo3, lo4, lo5, lo6`):** Không đủ cỡ mẫu `n >= 10` cho các quy tắc thống kê cả lô nên chủ yếu mới đánh giá bằng ảnh camera kết hợp với `lo2`.
