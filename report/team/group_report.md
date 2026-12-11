# Báo cáo nhóm · Day 25 (Làm cá nhân)

- **Mã nhóm và level:** `2A202603221` (làm cá nhân), Level `K5-L23`
- **Phân công trong [TEAM.md](../../TEAM.md):** MSSV `202603221` — Hà Khánh (`2A202603221`), mã vai `P1`, thực hiện toàn bộ T1–T8 trên cả 6 lô `lo1`–`lo6` (bỏ qua chia vòng nhiều người).

## Tổng hợp 6 batch

| Batch | Chẩn đoán ban đầu | Phép sửa giữ lại (`fix_lot.py`) | Kết quả QC (`qc.csv`) | Quyết định cuối |
|---|---|---|---|---|
| lo1 | `L-XY` (toàn lô lệch ngang `+0,38; -0,34 m`, `gain_ratio=0,530`) | `--dx -0.38 --dy 0.34` (`lo1_fixed.json`) | 10 box: 3 `OK`, 3 `chinh`, 1 `nang`, 3 `nhe` (đều là `E6` model FP; 0 lỗi `E7`) | **Release** |
| lo2 | `L-NONE` (lô sạch, nguồn khác PP 3-class có `Bus`/`Truck`) | Không sửa (giữ `prelabel.json`) | 9 box: 6 `OK`, 1 `chinh` (`E4`), 2 `nhe` | **Release** |
| lo3 | `L-YAW` (`Cyclist` quay ngược `180°`, `7/17 = 41,2%` ngược `Car`) | `--class Cyclist --dyaw 3.14159` (`lo3_fixed.json`) | 8 box: 5 `OK`, 2 `chinh`, 1 `nang` (đều là `E6` model FP; 0 lỗi `E1`) | **Release** |
| lo4 | `L-SIZE` (`Car` co nhỏ `~0,86×`: `3,54×1,49×1,27 m`, `0%` Bảng 4.3) | `--class Car --scale-l 1.16 --scale-w 1.16 --scale-h 1.17 --keep-base` (`lo4_fixed.json`) | 10 box: 6 `OK`, 2 `chinh` (`E4`, `E6`), 2 `nhe` (`E6`); 0 lỗi `E3` | **Release** |
| lo5 | `L-NONE` (lô sạch, chỉ có lỗi `E6` model FP trên cây/rào/ego) | Không sửa (giữ `prelabel.json`) | 10 box: 3 `OK`, 3 `chinh`, 2 `nang`, 2 `nhe` (đều là `E6`/`E4` model FP) | **Release** |
| lo6 | `L-Z` (toàn lô bay cao `+0,50 m`: `base-gz` `+0,518 m` Car, `+0,555 m` Cyclist) | `--dz -0.5` (`lo6_fixed.json`) | 13 box: 6 `OK`, 3 `chinh`, 1 `nang`, 3 `nhe` (0 lỗi `E2` trên xe thật) | **Release** |

## Dẫn chứng trong [thư mục bài nộp](../../ket-qua/)

- T1 (đo mốc đối chiếu trên `s02f10`): [prelabel_report.md](../../ket-qua/prelabel_report.md) — chi phí sửa pre-label `2,3` vs vẽ tay `16,0` (tiết kiệm `85,6%`).
- T2 (kế hoạch & ngân sách): [audit_plan.md](../../ket-qua/audit_plan.md) — dự kiến 40 lượt soi, 4 giả thuyết bác bỏ được.
- T3 (script đo cả lô): [src/batch_checks.py](../../src/batch_checks.py), [batch_report.json](../../ket-qua/batch_report.json), [flags.csv](../../ket-qua/flags.csv), [script_note.md](../../ket-qua/script_note.md).
- T4 (mở box, sửa & xác minh): [audit_log.csv](../../ket-qua/audit_log.csv) (`36/40` lượt `opened=Y`, dư `4`), [fix_log.csv](../../ket-qua/fix_log.csv), [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json) (6/6 lô `L-NONE`).
- T5 (báo cáo lỗi model & phiếu lỗi): [model_defect_report.md](../../ket-qua/model_defect_report.md) và 4 phiếu [TK-1.md](../../ket-qua/tickets/TK-1.md)–[TK-4.md](../../ket-qua/tickets/TK-4.md).
- T6 (QC & quyết định): [qc.csv](../../ket-qua/qc.csv) (`60` box, `random.seed("2A202603221")`), [decision.md](../../ket-qua/decision.md), [diagnosis.json](../../ket-qua/diagnosis.json).
- T7–T8 (slide 5 trang): [present.pdf](../../ket-qua/present.pdf).

## Kết luận và điều bỏ sót

- Không có lô nào phải đổi quyết định so với bản khóa `lock-d25`: cả 4 lô bị cài lỗi (`lo1: L-XY`, `lo3: L-YAW`, `lo4: L-SIZE`, `lo6: L-Z`) đều đã được khắc phục bằng đúng một phép biến đổi toàn lô/class và xác minh trên ảnh camera + LiDAR, còn `lo2` và `lo5` là lô sạch `L-NONE`.
- **Điều bỏ sót:** Giữ nguyên các box ma trên nóc xe ego (`31` box ở `r < 2,5 m`) và trên bụi cây/hàng rào để không phá vỡ chỉ số `p<n>` và bản chất lỗi của model; chưa rà soát hết lỗi sót vật (`E5`) và lớp `Pedestrian` có cỡ mẫu nhỏ (`n = 5–10` ở các lô PointPillars).
