# Quyết định cho 6 batch · Nhóm 2A202603221 (Cá nhân)

Seed QC: `random.seed("2A202603221")` · lệnh: `python scripts/qc_sample.py draw data --group 2A202603221 --fixed ket-qua --out ket-qua/qc.csv` · số box: `60` (`lo1`: 10, `lo2`: 9, `lo3`: 8, `lo4`: 10, `lo5`: 10, `lo6`: 13).

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---:|---:|---|---|
| lo1 | Release | `L-XY` (đã sửa `--dx -0.38 --dy 0.34`) | 3/10 | 1/10 | quy trình (đã khắc phục) | Trước sửa `gain_ratio=0,530`; sau sửa `pts_all` `23.508->37.625`, `0` lỗi `E7` còn lại trong QC, `4/10` là `E6` model FP |
| lo2 | Release | `L-NONE` | 1/9 | 0/9 | — | `8/9` (`88,9%`) sạch/lỗi nhẹ; `0` chỉ số `batch_rule_*` vượt ngưỡng; `1/9` `E4` (`s05f28:p3`) ghi phiếu lỗi |
| lo3 | Release | `L-YAW` (`Cyclist`, đã sửa `--dyaw 3.14159`) | 2/8 | 1/8 | quy trình (đã khắc phục) | `cyc_opp` giảm `41,2% -> 17,6%`; `0` lỗi `E1` còn lại trong QC (`s05f12:p17` `OK`), `3/8` là `E6` model FP |
| lo4 | Release | `L-SIZE` (`Car`, đã sửa `--scale-l 1.16 --scale-w 1.16 --scale-h 1.17 --keep-base`) | 2/10 | 0/10 | quy trình (đã khắc phục) | `Car` `lwh` `3,54×1,49×1,27 -> 4,11×1,72×1,49 m`, `in43` `0,0% -> 54,8%`, `E3` `49->2`, `0` `E3` trong QC |
| lo5 | Release | `L-NONE` | 3/10 | 2/10 | — | Không có lỗi cả lô (`batch_report` = `L-NONE`); toàn bộ `5/10` lỗi chính/nặng đều là `E6` model FP trên cây/rào/ego |
| lo6 | Release | `L-Z` (đã sửa `--dz -0.5`) | 3/13 | 1/13 | cảm biến/quy trình (đã khắc phục) | `base-gz` `Car` `+0,518 -> +0,018 m`, `Cyclist` `+0,555 -> +0,055 m`, `E2` `135->76`, `0` `E2` còn lại trên xe thật trong QC |

Luật quyết định nhóm dùng: Giữ đúng luật trong `README.md` và `RUBRIC.md` (áp dụng trên **tệp cuối sau sửa**). Cụ thể, dù `qc_sample.py summary` gợi ý `Rework` cho `lo1` (`E6 4/10`), `lo3` (`E6 3/8`) và `lo5` (`E6 5/10`), toàn bộ các lỗi lặp trên 30% đó đều là **dương tính giả lẻ `E6` trên bụi cây/hàng rào/xe ego** xuất hiện đồng đều trên cả 5 lô PointPillars (`lo1, lo3, lo4, lo5, lo6`), **không phải lỗi cả lô do phép sửa bỏ sót** và `batch_report_sau_sua.json` đã trả về `L-NONE` cho cả 6 lô. Theo đúng quy tắc *"Các lô khác của cùng model cũng lệch y như vậy → Đó là lỗi của model: ghi vào báo cáo lỗi model, lô vẫn Release"*, cả 6 lô đều được quyết định **Release** kèm phiếu lỗi `TK-1`–`TK-4`.
