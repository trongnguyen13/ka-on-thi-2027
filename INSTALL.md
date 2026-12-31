# Cài KA qua ChatGPT Desktop hoặc Codex

**Em có thể gửi cả dòng này cho trợ lý đang làm việc trên máy Windows của em.**

> Cài KA cho em từ https://github.com/trongnguyen13/ka-on-thi-2027 theo INSTALL.md rồi kiểm tra 7 skill và lối tắt.

Nếu đã báo trước muốn cài KA, em chỉ cần gửi [liên kết kho](https://github.com/trongnguyen13/ka-on-thi-2027) trong cùng cuộc trò chuyện. Khi ứng dụng hỏi quyền thao tác trên máy, đọc nội dung và chỉ đồng ý nếu em tin cậy nguồn và muốn cài. Website GitHub không tự chạy chương trình.

## ChatGPT Desktop

- Chọn tác vụ trên máy của em nếu tài khoản hỗ trợ. Nếu trợ lý không thể dùng tệp hoặc chạy chương trình trên máy, [tải Cai-KA.exe](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/Cai-KA.exe), mở tệp và bấm **Cài đặt**.
- Nếu muốn dùng gia sư ngay trong ChatGPT, nhờ trợ lý mở `ChatGPT/Gia-su-2027.txt` trong thư mục KA và áp dụng cho cuộc trò chuyện này. Nếu cần, đính kèm tệp đó hoặc dán nội dung vào chat.
- Tài khoản có quyền tải skill lên có thể chọn **Skills → Add → Upload from your computer** và chọn [ka-assistant.zip](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/ka-assistant.zip). Đây là một skill gộp cho 5 môn, có phiếu luyện và hướng dẫn. Việc tải lên cần qua bước kiểm tra của ChatGPT. Gói này tách biệt với 7 skill của Codex. Khi có bản mới, tải lại nếu muốn cập nhật bản đã nhập vào ChatGPT.
- [Quyền truy cập máy trong ChatGPT Desktop](https://help.openai.com/en/articles/20001275-agentic-tools-in-chatgpt) · [Tài khoản có hỗ trợ Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

## Codex

Sau khi cài, mở lại Codex, gõ `$ka-assistant`. Nếu máy đã có thư mục skill trùng tên, KA cài trong dự án riêng. Khi đó mở thư mục `%LOCALAPPDATA%\KA-On-Thi-2027\KA` trong Codex. Không cài hai lần vào cùng tài khoản.

Trên macOS, tải [KA-2027.zip](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/KA-2027.zip), giải nén cả thư mục ẩn `.agents` và mở thư mục chứa README.md trong Codex. Bản ZIP cập nhật thủ công.

## Toán Tập hai

Trên Windows và trong KA-2027.zip, học Toán qua mục 9 của `$ka-assistant`. Bản gộp ChatGPT cũng có mục này. Nếu cần lệnh Codex độc lập `$ka-toan`, dùng [gói Toán](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/ka-toan.zip) và giải nén thư mục ka-toan vào .agents/skills của dự án nếu chưa có. Khi mở kho Git đầy đủ trong Codex, cả 8 skill đã nằm trong dự án. Tránh cài trùng.

## Quy trình cho trợ lý có quyền thao tác trên Windows

Áp dụng khi học sinh đã yêu cầu cài đặt. Nếu chỉ nhận liên kết mà chưa biết mục đích, hỏi em muốn cài trên máy hay ôn ngay trong chat. Xác định phiên hiện tại có truy cập **máy thật của học sinh**. Không cài vào máy ảo của dịch vụ hoặc thư mục trên đám mây rồi báo đã cài vào máy em. Không yêu cầu mật khẩu, token, quyền quản trị hoặc tắt bảo vệ. Nếu thiếu quyền, đưa liên kết bộ cài và hướng dẫn một lần bấm.

Bản Windows cài phòng học, ngân hàng và 7 skill cho Codex theo tài khoản người dùng. Bộ cài chưa ký số. Khi em đã yêu cầu cài và môi trường cho phép, kiểm tra nguồn, đọc mã bộ cài tại [installer/KA.cs](installer/KA.cs) nếu cần. Các bước cài đặt trên máy em như sau.

1. Tra [bản phát hành ổn định mới nhất](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest). Kiểm tra đúng tài khoản, tên kho và phiên bản. Chỉ tải Cai-KA.exe từ bản phát hành này. Đối chiếu SHA-256 của tệp với trường digest của chính tài sản Cai-KA.exe trong [thông tin phát hành của GitHub](https://api.github.com/repos/trongnguyen13/ka-on-thi-2027/releases/latest) hoặc dòng tương ứng trong SHA256SUMS.txt. Dừng khi không xác minh được.
2. Nếu em đã yêu cầu cài đặt, quyền thực thi đã được cấp và hệ thống cho phép, chạy bộ cài đã xác minh với đối số `--install` trong thư mục đã tải. Đợi tiến trình kết thúc. Không bỏ qua yêu cầu của Windows. Nếu chỉ có công cụ thao tác giao diện, mở bộ cài và dùng nút Cài đặt khi được phép. Mã thoát 0 là thành công, 1 là lỗi cài đặt, 2 là đối số sai, 3 nghĩa là KA đang mở.
3. Kiểm tra `%LOCALAPPDATA%\KA-On-Thi-2027\installed.txt`. Dòng đầu là phiên bản, dòng hai là phạm vi. Với `user`, kiểm tra `%USERPROFILE%\.agents\skills`. Với `project`, kiểm tra `%LOCALAPPDATA%\KA-On-Thi-2027\KA\.agents\skills`. Phải có SKILL.md trong từng thư mục ka-assistant, ka-van, ka-anh, ka-su, ka-dia, ka-cand và ka-planner.
4. Kiểm tra lối tắt KA On thi 2027 trên Desktop của em, KA.exe cùng thư mục với installed.txt và các tệp Kiem-tra.html, Hoc-va-tu-kiem.html, ChatGPT/Gia-su-2027.txt trong thư mục con KA.

Chỉ báo đã cài khi đã kiểm tra kết quả. Cho em biết mở **KA On thi 2027** trên màn hình nền mỗi lần học để tự cập nhật. Trong ChatGPT Desktop, giải thích riêng tùy chọn gia sư trong chat. Nếu lệnh bị Windows hoặc chính sách của trường chặn, không thử bỏ chặn. Có thể dùng bản ZIP.

[Chi tiết cập nhật, gỡ cài và hướng dẫn cho người phát hành](installer/README.md)
