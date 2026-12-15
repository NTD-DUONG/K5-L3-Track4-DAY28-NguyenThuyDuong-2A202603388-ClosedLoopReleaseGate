# Phần mở rộng · Lab Day 28

**Nguyễn Thùy Dương · 2A202603388 · L3**

## ST1 · Độ rộng khoảng tin cậy khi lấy mẫu theo cảnh

Trên cùng 60 lượt của `v1`, khoảng tin cậy 95% rộng thêm **6,67 điểm phần trăm** khi lấy mẫu theo cảnh. Hai cấu hình còn lại cho kết quả khác.

| Cấu hình | Thành công | CI 95% từng lượt | CI 95% theo cảnh | Độ rộng từng lượt → theo cảnh (điểm %) |
|---|---:|---:|---:|---:|
| `v1` | 51/60 | 75,00–93,33% | 70,00–95,00% | 18,33 → 25,00 |
| `v2_monolith` | 4/60 | 1,67–13,33% | 1,67–11,67% | 11,67 → 10,00 |
| `v2_staged_patch` | 59/60 | 95,00–100,00% | 95,00–100,00% | 5,00 → 5,00 |

![So sánh độ rộng khoảng tin cậy của ba cấu hình](../stretch/bootstrap.png)

### Cách lấy mẫu

Mỗi cấu hình chạy lại 60 kịch bản với planner, độ trễ nhận diện và cờ bỏ sót như CP4. Mã `cluster_id` xác định 15 cảnh, mỗi cảnh có 4 lượt. Hai phương pháp cùng dùng seed 13 và 10.000 lần lấy mẫu có hoàn lại. Mỗi lần lấy mẫu theo lượt chọn 60 kết quả riêng lẻ. Mỗi lần lấy mẫu theo cảnh chọn 15 mã cảnh và giữ cả 4 kết quả mỗi khi một mã được chọn. Hai đầu khoảng là phân vị 2,5% và 97,5% của tỷ lệ thành công. Cả hai cột đều dùng bootstrap, khác với khoảng Wilson ở CP4.

### Vì sao độ rộng thay đổi khác nhau?

- Với `v1`, riêng cảnh số 6 (đếm từ 0) chiếm 4 trong 9 lượt thất bại. Khi cảnh này xuất hiện hai lần trong một mẫu, cả 8 lượt tương ứng đều trượt. Lấy mẫu từng lượt làm mất sự tập trung lỗi theo cảnh này.
- Với `v2_monolith`, 4 lượt đạt nằm ở 4 cảnh riêng biệt. Mỗi cảnh được chọn đóng góp tối đa một lượt đạt cho mỗi lần xuất hiện. Khoảng theo cảnh hẹp hơn 1,67 điểm phần trăm trên bộ dữ liệu này.
- Với `v2_staged_patch`, chỉ có 1 lượt trượt. Hai phương pháp cùng cho khoảng 95–100% sau khi lấy phân vị. Kết quả bằng nhau chưa chứng minh các lượt độc lập. Chỉ có 15 cảnh để ước lượng mức biến động giữa các cảnh.

Có thể kiểm tra số lượt đạt của từng cảnh trong [bootstrap.json](../stretch/bootstrap.json).

## ST2 · Tìm tình huống nguy hiểm cho PercMLP_plus

**CEM tìm được 111 lượt nguy hiểm trong 120 lượt mô phỏng**, gấp 3 lần Monte Carlo và khoảng 2,58 lần lưới đều. Cả ba phương pháp đều tìm thấy va chạm đầu tiên ở lượt 2. Thử nghiệm này chưa cho thấy CEM phát hiện lỗi đầu tiên nhanh gấp 5 lần.

| Phương pháp | Lượt gọi | Va chạm | TTC < 0,4 s nhưng chưa va chạm | Tổng nguy hiểm | Tỷ lệ | TTC nhỏ nhất |
|---|---:|---:|---:|---:|---:|---:|
| CEM | 120 | 105 | 6 | 111 | 92,50% | 0 s |
| Monte Carlo đều | 120 | 25 | 12 | 37 | 30,83% | 0 s |
| Lưới đều | 120 | 31 | 12 | 43 | 35,83% | 0 s |

![Số lượt nguy hiểm tích lũy theo ngân sách mô phỏng](../stretch/cem.png)

### Thiết kế thí nghiệm

- Miền tìm kiếm gồm vận tốc ban đầu 1,5–2,5 m/s, khoảng hở 1,0–3,5 m và độ trễ bổ sung 0–0,8 s. Vật cản xuất hiện ở giây thứ 2 với vận tốc 0,05 m/s. Xe sau phản ứng với robot và có khoảng hở ban đầu 2,6 m. Một lượt được tính đúng một lần nếu có va chạm hoặc TTC nhỏ nhất dưới 0,4 s.
- CEM dùng 6 vòng × 20 lượt. Vòng đầu lấy mẫu đều. Mỗi vòng ưu tiên va chạm, dùng tốc độ áp sát khi chạm phía trước để phân hạng các ca cùng TTC bằng 0, sau đó ưu tiên TTC thấp. Bốn điểm nguy hiểm nhất quyết định trung bình và độ lệch chuẩn theo từng trục của phân phối chuẩn vòng sau. Độ lệch chuẩn tối thiểu bằng 5% độ dài mỗi trục. Các giá trị vượt miền được đưa về biên gần nhất.
- Monte Carlo lấy mẫu đều độc lập. Cả hai cùng seed 28 nên có chung 20 điểm khởi đầu và cùng tìm được 11 lượt nguy hiểm ở vòng đầu. Từ vòng 2, CEM tìm được 20/20 lượt nguy hiểm trong từng vòng. Lưới đối chứng có 5 tốc độ × 6 khoảng hở × 4 mức trễ, duyệt theo thứ tự xáo trộn.
- CEM chỉ dùng 120 lần gọi `run_episode`. Hai đối chứng dùng riêng 120 lượt mỗi phương pháp, tổng cộng 360 lượt cho ST2. CEM không nhận kết quả của đối chứng. Mỗi phương pháp đã thử 120 bộ tham số khác nhau.

### Kịch bản nguy hiểm và vai trò của độ trễ

Trong các ca CEM tìm được, ca va chạm có tốc độ áp sát lớn nhất đạt **1,587 m/s** với vận tốc đầu 1,8964 m/s, khoảng hở 1,0707 m và trễ bổ sung 0,5659 s. Trên cả ba phương pháp, lưới đều ghi nhận mức cao hơn là 1,631 m/s tại (1,5 m/s, 1,5 m, 0,8 s). CEM tập trung được nhiều lỗi nhưng chưa tìm được ca có tốc độ áp sát cực đại của toàn thí nghiệm.

Lưới đều cho phép giữ nguyên 30 cặp vận tốc và khoảng hở ở mỗi mức trễ. Cột cuối theo dõi riêng cặp vận tốc đầu 2 m/s, khoảng hở 2 m.

| Trễ bổ sung | Lượt nguy hiểm | Va chạm | TTC nhỏ nhất ở cặp đã chọn |
|---:|---:|---:|---:|
| 0 ms | 3/30 | 0/30 | 1,041 s |
| 267 ms | 5/30 | 5/30 | 0,775 s |
| 533 ms | 13/30 | 10/30 | 0,394 s |
| 800 ms | 22/30 | 16/30 | 0 s, va chạm |

Ở cặp trên, trễ 533 ms đã đưa TTC xuống dưới ngưỡng nguy hiểm trước khi xảy ra va chạm ở mức 800 ms. Lệnh phanh còn chờ trong hàng đợi khi robot tiếp tục tiến gần vật cản. CP5 chỉ thử tới 200 ms trên tập kịch bản khác và đo tỷ lệ thành công. Vì vậy đường cong phẳng ở CP5 vẫn phù hợp với quan sát này.

Tỷ lệ 92,50% phản ánh khả năng tập trung tìm lỗi trong miền đã chọn. Không thể dùng nó để ước lượng xác suất va chạm ngoài thực tế. Kết quả dựa trên một seed và miền mở rộng có khá nhiều lỗi ngay cả với lấy mẫu đều. Để đánh giá độ ổn định cần lặp lại với nhiều seed và so sánh phân bố số lượt tới lỗi đầu tiên.

### Thí nghiệm bổ sung · Mất bao nhiêu lượt để khoanh vùng biên va chạm?

Một lượt va chạm chưa cho biết tăng khoảng hở bao nhiêu thì tránh được va chạm. Thí nghiệm này dừng khi tìm thấy hai điểm có cùng vận tốc đầu và độ trễ, cách nhau 0,3 m theo khoảng hở. Điểm gần phải va chạm, điểm xa phải tránh được va chạm. Đây là biên cục bộ theo tiêu chí va chạm, chưa bảo đảm TTC ở điểm xa đạt 0,4 s.

Lưới bổ sung gồm 3 vận tốc từ 1,5 đến 2,5 m/s, 10 khoảng hở từ 1,6 đến 4,3 m và 4 mức trễ từ 0 đến 0,8 s. Việc nâng khoảng hở tối thiểu từ 1 lên 1,6 m loại bớt các ca va chạm dễ tìm. Mỗi lần chạy có tối đa 120 lượt, không thử lại điểm đã đo. Đây là các lần chạy riêng để kiểm tra độ ổn định, không dùng kết quả của chúng để chọn ca xấu nhất trong thí nghiệm chính.

| Cách chọn điểm | Trung vị số lượt tới biên | Ít nhất – nhiều nhất |
|---|---:|---:|
| Lưới xáo trộn | 40,5 | 7–86 |
| CEM rời rạc | 20,5 | 12–54 |
| Lấy mẫu đều và dò ô liền kề | 11 | 9–35 |
| CEM và dò ô liền kề | 11 | 9–54 |
| Quét theo thứ tự cố định | 7 | 7 (một lần) |

Mỗi cách ngẫu nhiên chạy với 20 seed từ 0 đến 19. CEM rời rạc chọn 8 điểm mỗi vòng, dùng 2 điểm nguy hiểm nhất để cập nhật trung bình và độ lệch chuẩn theo chỉ số ô. Từ vòng sau, 90% trọng số lấy mẫu đến từ phân phối Gauss và 10% từ phân phối đều. Ở hai biến thể dò liền kề, nếu điểm ưu tiên va chạm, thuật toán tăng khoảng hở từng ô cho đến khi hết va chạm hoặc hết hàng. Tất cả lần dò đều tính vào ngân sách.

Ví dụ, với seed 0, CEM kết hợp dò liền kề mất 19 lượt để xác định ở 1,5 m/s và trễ bổ sung 0,8 s, robot va chạm tại 2,5 m nhưng tránh được va chạm tại 2,8 m. Tỷ số trung vị giữa lưới xáo trộn và CEM thuần là 40,5/20,5 ≈ 1,98. Dò liền kề giúp cả hai cách chọn điểm đạt cùng trung vị. Quét cố định theo vận tốc, khoảng hở rồi độ trễ bắt đầu ngay ở khoảng hở nhỏ nên gặp biên sớm. **Chưa có bằng chứng cho mức nhanh gấp 5 lần** và kết quả phụ thuộc vào thứ tự quét.

Xem [mã đối chứng](../stretch/boundary.py), [kết quả từng seed](../stretch/boundary.csv) và [nhật ký truy vấn](../stretch/boundary_trials.csv).

## Tái hiện kết quả

Từ thư mục gốc, dùng môi trường Python của lab và bộ dữ liệu đã tạo theo MSHV.

```powershell
.\.venv\Scripts\python.exe -m stretch.cluster_bootstrap
.\.venv\Scripts\python.exe -m stretch.cem_hunter
.\.venv\Scripts\python.exe -m stretch.boundary
```

[Mã ST1](../stretch/cluster_bootstrap.py) tạo bảng JSON và biểu đồ độ rộng. [Mã ST2](../stretch/cem_hunter.py) tạo biểu đồ tích lũy và [nhật ký từng lượt](../stretch/trials.csv). Cột `call` đếm riêng từ 1 cho mỗi phương pháp. Cột `impact` ghi tốc độ áp sát khi va chạm phía trước, bằng 0 nếu không xảy ra va chạm phía trước.

OpenAI Codex hỗ trợ viết mã, chạy thí nghiệm và soạn báo cáo phần mở rộng.
