# Plagiarism Checker Pro (Kiểm tra Đạo Văn 3 Cấp Độ)

Ứng dụng Python GUI nhỏ gọn nhưng mạnh mẽ giúp kiểm tra đạo văn giữa một bài viết (`.docx`) và một kho bài viết có sẵn. Ứng dụng hỗ trợ kiểm tra tiếng Anh, tiếng Việt, đa ngôn ngữ với 3 cấp độ từ cơ bản đến nâng cao (AI).

## 🚀 Tính năng nổi bật
* **Hỗ trợ xử lý hàng loạt**: Quét hàng trăm file `.docx` trong nháy mắt.
* **Đa thuật toán (3 Cấp Độ)**: Cung cấp tùy chọn phù hợp cho từng mục đích (quét nhanh/ quét bằng AI sâu).
* **Tự động lưu lịch sử (Smart Memory)**: Tự động ghi nhớ đường dẫn file và thư mục cuối cùng bạn chọn qua file `config.json`. Mở app là quét, không cần thao tác lại.
* **Hoàn toàn Offline**: Ngoại trừ lần đầu tải mô hình AI, ứng dụng chạy 100% offline, đảm bảo tuyệt đối bảo mật cho bài viết của bạn.

---

## 🛠 Hướng dẫn Cài đặt & Chạy

1. **Cài đặt thư viện (Chỉ cần 1 lần):**
   Mở Terminal (hoặc CMD/PowerShell) tại thư mục chứa code và chạy lệnh:
   ```bash
   pip install -r requirements.txt
   ```

2. **Chạy ứng dụng:**
   ```bash
   python check_dao_van_ai.py
   ```

---

## 🔍 Giải thích 3 Cấp độ Kiểm tra (Algorithms)

### [Mức 1] Cơ bản (SequenceMatcher)
* **Cơ chế:** So khớp từng ký tự liên tiếp của 2 bài viết (Gestalt Pattern Matching).
* **Điểm mạnh:** Chính xác tuyệt đối 100% khi bài bị copy-paste y hệt. 
* **Điểm yếu:** Chạy khá chậm nếu bài rất dài. Dễ bị qua mặt nếu người viết xáo trộn đoạn văn hoặc đổi vài chữ.

### [Mức 2] Nâng cao (TF-IDF & N-grams) 🌟 KHUYÊN DÙNG
* **Cơ chế:** Bóc tách bài viết thành các cụm từ (4 đến 6 chữ liên tiếp) để đo lường % trùng lặp. Đã loại bỏ khả năng nhận diện sai do các từ nối thông dụng (the, is, và, là...).
* **Điểm mạnh:**
  * **Tốc độ chớp nhoáng**, quét vài trăm bài chưa tới 1 giây.
  * Nhận diện được đạo văn kể cả khi bị xáo trộn thứ tự câu, thay đổi cấu trúc đoạn văn.
* **Đọc kết quả:**
  * `Dưới 10%`: Hoàn toàn an toàn.
  * `10% - 30%`: Có một vài cụm từ/câu giống nhau ngẫu nhiên.
  * `> 30% - 50%`: Nghi ngờ copy-paste nhiều phân đoạn.
  * `> 50%`: Báo động đỏ, chắc chắn bài viết đã được copy y hệt lượng lớn chữ.

### [Mức 3] Thông minh (AI Deep Learning)
* **Cơ chế:** Tích hợp trí tuệ nhân tạo (Mô hình `paraphrase-multilingual-MiniLM-L12-v2`). AI không so sánh mặt chữ, mà **so sánh ý nghĩa, bối cảnh (Semantic Meaning)**. 
* **Điểm mạnh:** Phát hiện được các chiêu trò xào bài (Spin content), viết lại bằng từ đồng nghĩa (Paraphrasing).
* **Đọc kết quả:** Vì AI đo khoảng cách chủ đề, kết quả thường sẽ cao hơn mức 1 & 2:
  * `Dưới 50%`: Hoàn toàn không liên quan.
  * `50% - 75%`: **Mức An toàn.** Hai bài viết cùng nói về 1 chủ đề (VD: cùng nói về UFO), có dùng chung thuật ngữ nhưng tự viết.
  * `75% - 85%`: Đáng nghi ngờ, có dấu hiệu viết lại (paraphrase) toàn bộ cấu trúc dàn ý bài kia.
  * `> 85%`: Chắc chắn là một bài copy ý tưởng và dùng AI (như ChatGPT) hoặc người để xào lại y hệt nội dung.

---
**Lưu ý:** Lần đầu tiên chọn [Mức 3], ứng dụng sẽ mất khoảng 1-3 phút để tải mô hình AI (~450MB) từ hệ thống máy chủ của Hugging Face về máy tính. Các lần sau hoàn toàn chạy tức thì.
