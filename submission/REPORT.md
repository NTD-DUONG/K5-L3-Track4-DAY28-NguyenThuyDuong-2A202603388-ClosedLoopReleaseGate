# Báo cáo & Phiếu phát hành v2 · Lab Day 28 (Buổi 13)

- **MSHV:** 2A202603388
- **Họ và tên:** Nguyễn Thùy Dương
- **Lớp (L3/L4):** L3

## 1. Dự đoán

Điền 5 dự đoán **trước khi** chạy `python run.py all` (kiểm tra bằng `python run.py check CP0`):

| #   | Câu hỏi                                                                                                                                                                                  | Dự đoán  |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| 1   | Bộ nhận thức `det-v2` có độ trễ trung bình ~27 ms (nhỏ hơn ngân sách 33,3 ms ở 30 Hz). Khi phát lại theo thời gian thực trên cảnh đông người, tỷ lệ rớt khung có bằng 0 % không?         | Em dự đoán tỷ lệ rớt khung lớn hơn 0%. Trong cảnh đông người, một số khung hình có thể mất hơn 33,3 ms để xử lý dù độ trễ trung bình chỉ khoảng 27 ms. |
| 2   | Planner `EgoMLP` chỉ đọc lịch sử tốc độ 1,5 s qua của chính robot (không nhìn vật cản) sẽ xếp hạng cao hay thấp trên sai số L2 vòng hở? Và chuyện gì xảy ra khi cho tự cầm lái vòng kín? | Em dự đoán `EgoMLP` xếp hạng cao ở vòng hở vì tốc độ gần đây giúp dự đoán khá sát chuyển động ngắn hạn. Ở vòng kín, robot dễ va chạm vì không quan sát được vật cản để phanh kịp thời. |
| 3   | Nếu giữ nguyên chuyển động đã ghi của xe bám đuôi trong log (phát lại không phản ứng), planner an toàn phanh sớm trước người đi bộ sẽ gặp hiện tượng gì?                                 | Xe phía sau có thể đâm vào đuôi robot vì vẫn đi theo quỹ đạo đã ghi khi robot phanh sớm. Mô phỏng có thể vì thế đánh giá sai một quyết định phanh an toàn. |
| 4   | Chạy thử 30 lượt đêm mưa không xảy ra va chạm nào (`0/30`): có đủ bằng chứng kết luận xác suất va chạm dưới 1 % ở mức tin cậy 95 % không?                                                | Chưa đủ bằng chứng. Theo quy tắc ba, cận trên xấp xỉ ở mức tin cậy 95% là 3/30 = 10%, cao hơn ngưỡng 1%. |
| 5   | Khi huấn luyện bù dữ liệu vòng kín bằng thuật toán DAgger (`PercMLP_plus`), sai số L2 vòng hở so với nhật ký người lái sẽ giảm (tốt hơn) hay tăng (kém hơn) so với `PercMLP`?            | Em dự đoán sai số L2 vòng hở của `PercMLP_plus` sẽ tăng so với `PercMLP`. DAgger giúp robot học cách quay lại quỹ đạo sau khi đi lệch, nên các thao tác điều chỉnh có thể khác với thao tác của người lái trong nhật ký. |

## 2. Phát lại nhật ký và kiểm toán lát cắt (CP1 · Chặng 1 của Phiếu phát hành)

- Thẻ `incomplete_manifest` thiếu `calib_id`. Khi phát lại, em không thể xác nhận hai lần chạy dùng cùng cấu hình hiệu chuẩn cảm biến, nên khó xác định sai khác có đến từ mô hình hay không.
- Độ trễ trung bình của `det-v2` là 27,57 ms, nhưng 16,67% số khung hình vượt ngân sách 33,3 ms (`v2_frame_drop_rate` ≈ 0,1667).
- Trên `day_occluded` (ban ngày, có che khuất), Recall giảm 6,3 điểm phần trăm (Δ = −0,063), vượt ngưỡng cho phép 2 điểm phần trăm. Trên `day_clear`, Recall chỉ giảm 0,4 điểm phần trăm, vẫn trong ngưỡng.

## 3. Vòng hở so với Vòng kín (CP2 · Chặng 2)

- `EgoMLP` đứng đầu vòng hở với ADE = 0,031647 m. `PercMLP_plus` đứng đầu vòng kín với điểm trung bình 0,965 và không va chạm trong các lượt thử.
- Hệ số tương quan hạng Spearman `spearman_goodness_corr` = −0,6. [Biểu đồ CP2](../results/fig_cp2_open_vs_closed.png) cho thấy `EgoMLP` từ hạng 1 vòng hở xuống hạng 4 vòng kín. Mô hình tận dụng tính liên tục của tốc độ trong 1,5 giây vừa qua để dự đoán sát quỹ đạo đã ghi. Cách dự đoán này bỏ qua vật cản nên khi tự lái, robot va chạm trong 98,33% số lượt.
- Với `PercMLP`, một lần phanh muộn có thể khiến robot tiến gần xe trước hơn mức thường gặp trong dữ liệu huấn luyện. Quyết định tiếp theo dựa trên trạng thái ít gặp này có thể làm sai lệch tích lũy. Đó là cơ chế lệch phân phối trạng thái (_covariate shift_). Trong thử nghiệm vòng kín, `PercMLP` va chạm ở 80% số lượt và đạt điểm trung bình 0,16.

## 4. Kịch bản và Tác nhân phản ứng (CP3 · Chặng 4–5)

- Với `SafeRule`, số lượt va chạm đuôi giảm từ 60/60 khi xe sau phát lại quỹ đạo cũ (`replay`) xuống 0/60 khi xe sau có thể phản ứng (`reactive`). Như vậy, mô phỏng loại bỏ được 60 lượt va chạm đuôi giả.
- 90 đoạn log tự nhiên chỉ phủ 9/20 ô khoảng hở và tốc độ (`coverage_ratio` = 0,45). Còn 11 ô chưa có dữ liệu.
- Trên [lưới 30 kịch bản cắt ngang](../results/fig_cp3_cutin_grid.png), `PercMLP` va chạm ở 30/30 ô (100%), còn `PercMLP_plus` ở 0/30 ô (0%). Với cả 5 mức trễ từ 0 đến 300 ms, `PercMLP_plus` tránh được va chạm ngay ở khoảng hở nhỏ nhất đã thử là 1,4 m. Chưa có dữ liệu để kết luận về khoảng hở nhỏ hơn.

## 5. Thống kê Wilson, Oracle Substitution và Cổng phát hành (CP4–CP5 · Chặng 3, 6 và 7)

- Trên 60 kịch bản ghép cặp, khoảng tin cậy Wilson 95% cho tỷ lệ thành công của `v1` là 73,89–91,90%, của `v2_monolith` là 2,62–15,93% và của `v2_staged_patch` là 91,14–99,71%. Khi lấy mẫu lại theo cụm cảnh để giữ các lượt cùng cảnh đi chung với nhau, khoảng **Scene-Cluster Bootstrap 95%** của bản vá là 95–100%.
- Có 10 cặp bất đồng (`discordant_pairs`) giữa `v1` và `v2_staged_patch`. Bản vá giúp 9 kịch bản chuyển từ trượt sang đạt, nhưng có 1 kịch bản chuyển từ đạt sang trượt cần kiểm tra lại. Tỷ lệ thành công tăng ròng 8/60, tương đương 13,33 điểm phần trăm.
- Với 0 va chạm trong 30 lượt độc lập, `rule_of_three_upper_bound` cho cận trên 95% bằng 1 − 0,05^(1/30) ≈ 9,50%. Do đó chưa đủ bằng chứng để kết luận xác suất va chạm dưới 1%.
- **Oracle Substitution** cho thấy khối lập kế hoạch (`planner`) là nút thắt lớn nhất. Thay riêng khối này bằng đáp án chuẩn giúp tỷ lệ thành công tăng 88,33 điểm phần trăm, so với 11,67 điểm khi loại bỏ độ trễ và 0 điểm khi thay khối nhận thức.
- Trên 24 kịch bản tinh chỉnh, cặp `shield_ttc_s = 1,1` s và `shield_brake = 1,6` m/s² cho tỷ lệ va chạm 0% và điểm trung bình 0,983333. Khi giữ nguyên cặp này để kiểm tra trên 36 kịch bản tách riêng, `PercMLP` có lá chắn đạt 0/36 lượt va chạm và điểm vòng kín 0,994444.
- Theo [phiếu phát hành](../results/release_sheet.json), cổng chọn `selected_candidate = v2_staged_patch` với `action = PROMOTE`.

| Ứng viên | Quyết định | Quy tắc không đạt và bằng chứng |
|---|---|---|
| `v2_monolith` | ROLLBACK | Trượt R2, R3, R4, R5, R6. Tỷ lệ va chạm trên lưới là 100%, vượt ngưỡng thu hồi 40%. |
| `v2_dagger_only` | HOLD | Trượt R2 và R3. Tỷ lệ rớt khung 16,67% và mức giảm Recall lớn nhất 6,3 điểm phần trăm đều vượt giới hạn tương ứng 2% và 2 điểm phần trăm. |
| `v2_staged_patch` | PROMOTE | Đạt cả 6 quy tắc. Cận dưới Wilson là 91,14%, tỷ lệ va chạm trên lưới là 0%. Cấu hình ứng viên cung cấp sẵn tỷ lệ rớt khung 0,5% và mức giảm Recall lớn nhất 0,5 điểm phần trăm. |

**Ảnh hưởng của độ trễ truyền lệnh**

| Cấu hình | +0 ms | +100 ms | +200 ms |
|---|---:|---:|---:|
| `v1` | 85% | 85% | 85% |
| `v2` dùng bộ nhận thức chưa vá và `PercMLP_plus` | 95% | 95% | 95% |
| `v2_staged_patch` | 98,33% | 98,33% | 98,33% |

Cả ba [đường cong](../results/fig_cp4_oracle_latency.png) đều phẳng trong khoảng thử. Số lượt thất bại lần lượt là 9, 3 và 1 trên 60, trùng với số lượt bỏ sót vật cản của từng bộ nhận thức. Khi vật cản bị bỏ sót, giảm trễ truyền lệnh không giúp planner nhìn thấy nó. Khi nhận diện được vật cản, độ trễ nhận diện và truyền lệnh cùng làm giảm thời gian còn lại để phanh. R6 chỉ yêu cầu tỷ lệ thành công đạt ít nhất 72% ở +200 ms. Cần thử thêm độ trễ lớn hơn và tình huống nhận diện muộn trước khi kết luận ngoài phạm vi này.

**Kiểm tra thêm cho `safe_policy_action`**

Bộ điều khiển giảm tốc độ hành trình khi đường ướt và ước lượng khoảng hở còn lại sau thời gian trễ. Trong thử nghiệm bổ sung trên 60 kịch bản cá nhân với hiệu lực phanh 65%, trễ 250 ms, nhiễu khoảng cách có độ lệch chuẩn 0,05 m, xác suất rớt khung 20% và vật cản dừng ở giây 2,5, cả 60 lượt đều đạt nhưng vẫn có 37 lần suýt va chạm. Đây là mô phỏng cục bộ, chưa có kết quả từ Release Pack cuối buổi.

**Bốn lỗi ảnh hưởng đến phiếu phát hành**

- B1 trong `replay.realtime_drop_rate` so sánh độ trễ trung bình với ngân sách. Đếm từng khung vượt ngưỡng giúp phát hiện 16,67% khung rớt mà cách cũ báo là 0%, tránh cho qua R2 nhầm.
- B2 trong `open_vs_closed.closed_loop_score` chỉ trừ 0,25 điểm khi va chạm. Đặt điểm lượt va chạm bằng 0 tránh nâng điểm của planner đi xa nhưng gây va chạm.
- B3 trong `diagnosis.rule_of_three_upper_bound` trả về 0 khi chưa quan sát thấy va chạm. Dùng cận trên nhị thức cho thấy 0/30 vẫn tương ứng với cận trên 95% khoảng 9,50%.
- B4 trong `release_gate.stress_degradation_drop` đảo thứ tự phép trừ. Lấy tỷ lệ thành công ở 0 ms trừ tỷ lệ ở 200 ms giúp biểu thị suy giảm bằng số dương. Đường cong phẳng khiến lỗi dấu khó nhận ra, nên cần kiểm thử với hai tỷ lệ khác nhau. R6 dùng trực tiếp tỷ lệ ở 200 ms.

## 6. Đối chiếu dự đoán, giải thích và lộ trình khắc phục

### 6.1. Bốn dự đoán phù hợp với kết quả, một dự đoán sai

| Dự đoán | Kết quả và giải thích |
|---|---|
| 1. Có rớt khung | Đúng. Dù trung bình chỉ 27,57 ms, 50/300 khung vượt 33,3 ms. Mỗi khung có hạn xử lý riêng nên các khung nhanh không bù được những khung trễ. |
| 2. `EgoMLP` xếp cao vòng hở nhưng dễ va chạm | Đúng. ADE thấp nhất (0,031647 m) nhưng robot va chạm 59/60 lượt. Lịch sử tốc độ cho biết robot đang đi thế nào nhưng không báo trước lúc vật cản cắt ngang. |
| 3. Xe phía sau gây va chạm giả | Đúng. Giữ nguyên `SafeRule` và chỉ thay cách mô phỏng xe sau làm số lượt va chạm đuôi giảm từ 60 xuống 0. |
| 4. Chưa thể kết luận rủi ro dưới 1% | Đúng. Với 0/30 va chạm, cận trên chính xác là 9,50%, gần giá trị xấp xỉ 10% theo quy tắc 3/N. |
| 5. DAgger làm ADE tăng | Sai. ADE giảm từ 0,836131 m xuống 0,566224 m, đồng thời điểm vòng kín tăng từ 0,16 lên 0,965. Dự đoán ban đầu giả định thao tác phục hồi sẽ làm quỹ đạo lệch khỏi log. Thực tế, điều chỉnh tốc độ theo khoảng hở cũng có thể giúp dự đoán sát hơn khi người lái giảm tốc. Số đo trung bình chưa cho biết nhóm cửa sổ nào đóng góp nhiều nhất. |

### 6.2. Tách lỗi mô phỏng khỏi giới hạn phanh

Khi robot phanh sớm, vị trí của nó khác vị trí trong log. Xe sau phát lại cứng vẫn tiến tới như thể robot chưa phanh. Nếu quy mọi va chạm đuôi cho planner, cả 60 lượt của `SafeRule` sẽ bị loại. Mô phỏng phản ứng cho phép xe sau điều chỉnh theo khoảng hở mới.

Với `PercMLP`, giới hạn nằm ở lệnh phanh. Trong log thường ngày, người lái hiếm khi phanh mạnh nên mô hình học bắt chước bị giới hạn ở mức giảm tốc 0,68 m/s². Ví dụ, ở tốc độ 1,85 m/s trước vật cản đứng yên, quãng dừng lý tưởng v²/(2a) đã khoảng 2,52 m, chưa tính trễ. `PercMLP_plus` có thể giảm tốc tới 2,35 m/s², tương ứng khoảng 0,73 m trong cùng giả định. Chênh lệch này giúp giải thích vì sao giới hạn phanh quan trọng khi khoảng hở nhỏ.

### 6.3. Những kịch bản cần xem lại

Cả 90 đoạn log đều có khoảng hở từ 3,4 m trở lên và tốc độ dưới 2 m/s. Hai hàng khoảng hở nhỏ nhất bỏ trống 8 ô, còn cột tốc độ cao nhất bỏ trống thêm 3 ô ngoài hai hàng đó. Vì thế chỉ 9/20 ô có dữ liệu. Thu thêm log ở các ô đã đông sẽ không tăng độ bao phủ.

Trong 10 cặp bất đồng, 9 cặp cải thiện và 1 cặp suy giảm. Nếu chỉ nhìn mức tăng ròng 13,33 điểm phần trăm, ta dễ bỏ qua lần suy giảm này. Ở kịch bản thứ 5 (chỉ số 4), `v1` đạt còn bản vá bỏ sót vật cản và va chạm. Khi chạy lại bản vá với cùng độ trễ và chỉ đổi `det_missed` từ `True` sang `False`, robot hoàn thành mà không va chạm. Kết quả này chỉ ra nguyên nhân của riêng lượt chạy đó.

### 6.4. Kế hoạch trước lần phát hành tiếp theo

1. Bổ sung cảnh ban ngày bị che khuất (`day_occluded`), cảnh đông người và đêm mưa. Dựng mô phỏng cho 11 ô trống, ưu tiên tình huống vừa có khoảng hở dưới 3,4 m vừa có tốc độ từ 2 m/s. Giữ kịch bản thứ 5 làm ca kiểm thử hồi quy.
2. Chạy `v2_staged_patch` ở chế độ bóng trên cùng luồng cảm biến với `v1`. Chỉ `v1` điều khiển robot. Ghi thời điểm phát hiện, khung bị rớt, TTC và lệnh phanh của cả hai. Xem lại các ca bất đồng trong mô phỏng có tác nhân phản ứng vì quỹ đạo thật chỉ phản ánh lệnh của `v1`.
3. Tăng dần độ trễ trên 200 ms và thử cả trường hợp nhận diện muộn, đường ướt, vật cản dừng đột ngột. Khi quãng đi trong thời gian chờ cộng quãng phanh gần bằng khoảng hở, trễ truyền lệnh có thể quyết định kết quả. Theo dõi cả số lần suýt va chạm và chạy lại sáu quy tắc với số đo mới trước khi mở rộng triển khai.
