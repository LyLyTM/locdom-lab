# locdom-lab

Mô phỏng bài báo **"Local locating-domination on the triangular grid
and its finite quotients"** (Yuta Kawakami, arXiv:2612.23312,
nộp 14/12/2026). Một tập sensor `C` trên lưới tam giác là
*locally locating-dominating code* nếu mọi đỉnh được bao phủ
(`I(z) = C ∩ N[z]` khác rỗng) và hai đỉnh kề nhau ngoài `C` có
`I(x) ≠ I(y)`. Bài báo xác định mật độ tối thiểu trên mặt phẳng là
đúng **21/95 ≈ 0,2211**, khép khoảng `[2/11, 2/9]` trước đó; đúng hai
mẫu tuần hoàn tối ưu (sai khác đẳng cấu lưới) với ô nguyên thủy 95 và
190 đỉnh; trên torus `m×n` phần dư so `21N/95` bằng 0 đúng khi cả hai
cạnh chia hết cho 95, ngược lại là `Θ(D)` với
`D = n·[95∤m] + m·[95∤n]`, cận trên `2D` bằng xây dựng cắt seam.

> English summary: a toy-scale simulation of the exact minimum density
> 21/95 for locally locating-dominating codes on the triangular grid.
> Reproduces the paper's two explicit periodic minimizers S95/S190
> (histograms, period orders, 570+1140 phase words on B7, the
> index-285 joint obstruction), an exact hitting-set branch-and-bound
> oracle for small tori, the seam construction, and heuristics
> (greedy / pattern projection + repair / simulated annealing) that
> show how far practice sits from the Theta(D) excess bounds.

## Cài đặt những gì

- **Hai mẫu tối ưu tường minh** `h_d(x,y) = x − 44y (mod d) ∈ S_d`,
  `d = 95, 190`: kiểm chứng hợp lệ bằng histogram `|I(z)|` và
  `|I(z) △ I(z+a)|` đúng phương pháp mục 2 của bài báo; cấp của các
  bước `e/f/e+f` modulo lưới chu kỳ; stabilizer tầm thường; đếm
  *phase words* trên bóng `B_7` dưới tác động nhóm điểm 12 phần tử;
  ví dụ joint obstruction chỉ số 285 (hai vector mỗi cái là chu kỳ
  của một pha tối ưu nào đó nhưng không của pha chung nào).
- **Formulation hitting-set** (mục 3 bài báo): code = tập hitting của
  họ constraint `N[z]` và `{x,y} ∪ (N[x] △ N[y])` cho cạnh `x~y`.
  Đối chiếu exhaustive với định nghĩa gốc trên torus 4×4 cho cả 4
  mode: domination / local locating (lld) / locating (ld, mọi cặp
  ngoài code) / identifying (id, mọi cặp). Ca biên: đỉnh sinh đôi
  thật làm identifying code không tồn tại — constraint rỗng được giữ
  lại để tính hợp lệ đúng là không thể.
- **Oracle exact** branch-and-bound trên họ hitting-set (rẽ nhánh theo
  constraint chưa phủ, cận dưới packing rời nhau, memo mask, cố định
  sensor tại đỉnh 0 nhờ tịnh tiến): `M(m,n)` chính xác cho torus
  3..7 × 3..7, theo mode, lưới vuông và patch biên tự do.
- **Xây dựng seam** của bài báo (đánh dấu hai cột/hai hàng kề đường
  cắt khi cạnh không chia hết cho 95, còn lại mẫu `P_95` tịnh tiến
  tốt nhất) và **heuristic**: greedy set cover, chiếu mẫu + repair/
  prune trên cả 95 tịnh tiến, simulated annealing theo số constraint
  vi phạm, local search gỡ-rồi-sửa.

## Phát hiện chính (benchmark 15 bảng, ~128 giây)

- **Tái lập tuyệt đối các số của bài báo**: histogram `|I|` =
  {1:51, 2:36, 3:8} và `|symdiff|` = {1:78, 2:63, 3:18} cho `d=95`
  (190: {1:100, 2:76, 3:14} / {1:148, 2:138, 3:32}); cấp bước
  95/95/95 và 190/95/190; phase words trên `B_7` đúng 570 + 1140 =
  1710, rời nhau; joint obstruction: khi `h(g·a)=0` thì
  `h(g·b) ∈ {38,57}`, khi `h(g·b)=0` thì `h(g·a) ∈ {30,45,50,65}` —
  không hướng nào nhận cả hai, nên `M ≥ 64 > 63 = 21·285/95`.
- **Exact torus nhỏ bám sát 21/95 một cách đáng ngạc nhiên**:
  `M(6,6)=8` mật độ 0,2222 (đúng cận trên cũ 2/9) excess chỉ +0,04;
  `M(3,3)=M(3,6)=2/4` cùng mật độ 0,2222; `M(7,7)=11` (0,2245,
  excess +0,17); nhưng mọi `4×n` kẹt đúng 0,25 và `5×7` vọt 0,2571
  (excess +1,26) — tính tương thích chu kỳ, không phải kích thước,
  quyết định excess ở quy mô đồ chơi.
- **Greedy là bẫy 0,25**: greedy set cover (20 restart) cho mật độ
  0,2500–0,2556 ở mọi `s=8..40` — đúng mật độ identifying-code mặt
  phẳng 1/4, không bao giờ xuống gần 0,2211. SA còn tệ hơn
  (0,25–0,2733) trừ `8×8` tìm được 15 (0,2344) thắng cả greedy lẫn
  pattern (16). **Chiếu mẫu + repair** tốt nhất và tiến về mốc:
  0,2431 (12×12) → 0,2350 (20×20) → 0,2275 (40×40), excess chỉ
  +10,3 so `D=80` (excess/D ≈ 0,13–0,19 ở hình chữ nhật lớn) —
  hằng số thực hành nhỏ hơn hẳn cận `2D` của seam.
- **Seam đúng tiệm cận lý thuyết**: excess/D tăng 1,345 (L=10) →
  1,541 (L=96), tiến về `148/95 ≈ 1,558 = 2(1−21/95)`; excess bằng
  đúng 0 tại L=95, 190 và 190×95, nhảy vọt +148,0 tại 96×95 và
  10×95 — một cạnh lệch 1 khỏi bội 95 tốn `Θ(cạnh còn lại)` sensor,
  đúng Corollary 3.
- **Mẫu tối ưu cứng tuyệt đối**: trên torus 95×95 cả 1995/1995 sensor
  đều thiết yếu (bỏ bất kỳ cái nào cũng vỡ), 15.105/36.100 constraint
  chat đúng một sensor, và **0/1200** lần swap một sensor sang ô kề
  còn hợp lệ — tính cứng địa phương (local rigidity) mà chứng minh
  dựa vào hiện rõ ở quy mô hữu hạn. Code ngẫu nhiên thì vô vọng:
  `p=0,40` vẫn 0/200 hợp lệ trên 20×20, `p=0,50` chỉ 3/200 — cấu
  trúc, không phải mật độ thô, là thứ quyết định.
- **Các mode tách nhau chậm ở quy mô nhỏ**: exact 6×6 dom=6 (0,167),
  lld=8 (0,222), ld=id=9 (0,250) — ld và id trùng nhau dù mật độ mặt
  phẳng 13/57≈0,228 vs 1/4; lưới vuông 5×5 đạt 0,2000 thắng tam giác
  0,2400 (hiệu ứng hữu hạn), nhưng 7×7 thua ngược 0,2449 vs 0,2245.
  Biên tự do tốn thật: patch exact 7×7 = 0,2653 vs torus 0,2245.
- **Cận dưới rẻ rất yếu**: fractional packing (dual ascent tham lam)
  chỉ cho ~N/9 (6×6: 4,0 vs exact 8; 20×20: 44,0 vs mốc 88,4) —
  đúng một nửa đáp án, cho thấy vì sao cần chứng chỉ discharging
  cửa sổ 70 đỉnh của bài báo. Oracle B&B nổ ở 7×7 (393.775 node so
  6.182 node ở 6×6).

## Chạy

```bash
python3 -m unittest discover -s tests   # 24 test
python3 benchmarks/bench_locdom.py      # 15 bảng, ~128 giây
```

Chỉ dùng thư viện chuẩn Python ≥ 3.10.

## Nguồn

- Yuta Kawakami, *Local locating-domination on the triangular grid
  and its finite quotients*, arXiv:2612.23312 (2026-12-14),
  https://arxiv.org/abs/2612.23312 — abstract và full text HTML đã
  đọc trực tiếp; các hằng số 21/95, S95/S190, histogram, 570/1140
  phase, joint obstruction 285 lấy từ bài báo và được kiểm chứng lại
  độc lập trong repo này. Chứng chỉ discharging cửa sổ 70 đỉnh và
  phân loại pha đầy đủ nằm ngoài phạm vi mô phỏng đồ chơi.
