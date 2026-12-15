# Phản tư và khai báo sử dụng AI · Lab Day 28

## 1. Khai báo sử dụng công cụ AI

Em dùng OpenAI Codex để tìm hiểu thuật toán, soạn dự đoán, viết và kiểm thử mã, chạy mô phỏng và soạn báo cáo cùng bản phản tư.

## 2. Kiểm chứng độc lập

Để kiểm tra R2 độc lập với hàm `realtime_drop_rate`, có thể mở `data/my_data/replay_logs.npz`, lấy mảng `latencies_v2_ms` và đếm từng giá trị lớn hơn 33,3 ms. Kết quả là 50/300 = 16,67%, vượt ngưỡng R2 là 2%. Vì vậy cả `v2_monolith` và `v2_dagger_only` đều trượt R2, đúng với [kết quả cổng phát hành](../results/cp5_release_gate.json). Nếu dùng độ trễ trung bình 27,57 ms để kết luận mọi khung đều đúng hạn, cả hai sẽ được cho qua R2 nhầm.

Dự đoán số 5 cho rằng ADE sẽ tăng sau khi dùng DAgger. Kết quả thực tế cho thấy ADE giảm gần 0,27 m. Điểm cần rút ra là phải đo riêng độ khớp với log và khả năng tự điều khiển. Hai chỉ số có thể cùng cải thiện dù thứ hạng giữa các planner khác nhau.
