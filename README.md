# KA · Ôn thi lớp 12 năm 2027

Ôn **Toán, Ngữ văn, Tiếng Anh, Lịch sử và Địa lí** theo bộ sách *Kết nối tri thức với cuộc sống*.

[Cài đặt mới](#cài-đặt-mới) · [Cập nhật bộ skill](#cập-nhật-bộ-skill) · [Hướng dẫn](#hướng-dẫn)

## Cài đặt mới

**iPad** · Mở [KA Ôn thi 2027](https://trongnguyen13.github.io/ka-on-thi-2027/) trong Safari, chọn **Chia sẻ → Thêm vào Màn hình chính**. Mở biểu tượng KA khi có mạng rồi chọn **Ngoại tuyến** để tải đề. [Hướng dẫn iPad và cập nhật tự động](pwa/README.md).

[Tra danh mục đề theo môn](Danh-muc-de.md) · [Cách thêm hoặc sửa đề trên GitHub](pwa/README.md#thêm-hoặc-sửa-đề)

Muốn **thi thử có tính giờ và lưu điểm** trên Windows hoặc MacBook? Em làm theo các bước dưới đây. Nếu chỉ muốn ôn bài trong ChatGPT, [bắt đầu học ngay](#hướng-dẫn).

Bộ cài từ 3.4.0 cài đủ **8 skill cho Codex**, gồm cả `$ka-toan`. ChatGPT cần quyền thực hiện thao tác trên máy của em.

**Bước 1.** Mở **ChatGPT** hoặc **Codex** trên máy tính. Sao chép cả khung dưới đây, dán vào ô nhắn tin rồi bấm **Gửi**.

```text
Cài KA trên máy này giúp em để em thi thử.
https://github.com/trongnguyen13/ka-on-thi-2027
```

**Bước 2.** Nếu ứng dụng hỏi quyền cài đặt, đọc kỹ và chỉ đồng ý khi em muốn cài.

**Bước 3.** Khi cài xong, mở **KA On thi 2027** trên màn hình nền. Chọn **Ôn theo bài** hoặc **Làm đề kiểm tra**.

<details>
<summary>ChatGPT không cài được trên máy của em?</summary>

ChatGPT cần [quyền thao tác trên máy](https://help.openai.com/en/articles/20001275-agentic-tools-in-chatgpt) để cài KA. Em cũng có thể tự tải về.

- **Windows 10 hoặc 11** · [Tải bộ cài Windows](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/Cai-KA.exe), mở `Cai-KA.exe` và chọn **Cài đặt**. Bộ cài chưa ký số. Nếu máy chặn, dùng bản ZIP bên dưới.
- **MacBook hoặc Windows** · [Tải bản ZIP](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/KA-2027-Codex.zip) và giải nén toàn bộ. Mở `Hoc-va-tu-kiem.html` để ôn bài hoặc `Kiem-tra.html` để thi thử.

[Xem hướng dẫn cài đặt chi tiết](https://github.com/trongnguyen13/ka-on-thi-2027/blob/main/INSTALL.md)

</details>

<details>
<summary>Em chỉ muốn thêm gia sư KA vào ChatGPT hoặc dùng Codex?</summary>

**ChatGPT** · Nếu tài khoản hỗ trợ tải skill lên, [tải gói gia sư KA](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/ka-assistant.zip) rồi [làm theo hướng dẫn nhập gói](https://github.com/trongnguyen13/ka-on-thi-2027/blob/main/INSTALL.md#chatgpt-desktop). Cài KA trên máy không tự thêm gói này vào tài khoản ChatGPT.

**Codex** · Mở lại Codex và gõ `$ka-assistant` hoặc `$ka-toan`. Nếu chưa thấy KA, chọn **Mở thư mục KA** trong ứng dụng KA rồi mở thư mục đó làm dự án trong Codex. Nếu dùng bản ZIP, giữ cả thư mục ẩn `.agents` khi giải nén.

</details>

## Cập nhật bộ skill

**Nếu máy đã cài từ bản 3.3.0 trở về trước**, hãy nhắn ChatGPT Desktop hoặc Codex một lần khi ứng dụng có quyền dùng máy.

> KA, nâng bộ cập nhật, cài đủ 8 skill gồm ka-toan và đồng bộ đề ngoại tuyến theo https://github.com/trongnguyen13/ka-on-thi-2027/blob/main/INSTALL.md

Bước này cài thêm lệnh `$ka-toan` và nâng chương trình khởi động tại chỗ, kể cả khi trang học đã hiện 3.4.0. Sau đó, chỉ cần nhắn **KA, cập nhật** hoặc mở **KA On thi 2027** khi có mạng. Lần đầu KA tải kho đề cả năm môn (khoảng 138 MB). Lần sau KA chỉ tải đề thiếu, hỏng hoặc có thay đổi. Đợi xác minh đủ tệp rồi mở lại trang học. Giữ cùng trình duyệt, mã học sinh và cách mở để tiếp tục bài cũ.

<details>
<summary>Em đã tải gói riêng hoặc bản ZIP thì cập nhật thế nào?</summary>

| Em đang dùng | Cách cập nhật |
| --- | --- |
| Gia sư KA đã nhập vào ChatGPT | [Tải gói gia sư mới](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/ka-assistant.zip) rồi nhập lại vào ChatGPT. |
| Bản ZIP trên máy | Trong **Lịch sử**, chọn **Sao lưu tất cả lượt của em**. [Tải bản mới](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/KA-2027-Codex.zip), giải nén vào thư mục mới, rồi chọn **Nhập bản sao** và dùng lại mã cũ. |
| Lệnh `$ka-toan` cài riêng trong Codex | [Tải lại gói Toán](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/ka-toan.zip) rồi cập nhật thư mục `ka-toan` đã cài riêng. Nếu học Toán qua mục 9 của KA, em không cần tải gói này. |

[Xem phiên bản mới nhất](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest) · [Xử lý lỗi cập nhật](https://github.com/trongnguyen13/ka-on-thi-2027/blob/main/installer/README.md)

</details>

## Hướng dẫn

[Học với ChatGPT](#học-với-chatgpt) · [Làm bài thi thử](#làm-bài-thi-thử) · [Xem kết quả và theo dõi tiến bộ](#xem-kết-quả-thi-và-theo-dõi-tiến-bộ-trong-chatgpt)

### Học với ChatGPT

Sao chép cả khung dưới đây, dán vào ChatGPT rồi bấm **Gửi**.

```text
Em muốn ôn lớp 12 với KA theo sách Kết nối tri thức.
Hãy hỏi em muốn ôn môn nào, rồi cho em làm từng câu.
https://github.com/trongnguyen13/ka-on-thi-2027
```

Khi KA hỏi, em chỉ cần nhắn tên môn. Nếu biết mình muốn luyện gì, em có thể nhắn cụ thể hơn.

> Em muốn ôn Toán. Em có 15 phút để luyện đạo hàm.

Lần sau, mở lại cuộc trò chuyện này và nhắn **KA, học tiếp**.

<details>
<summary>Em muốn ôn môn khác?</summary>

Em có thể trả lời bằng tên môn hoặc thử một câu dưới đây.

- **Ngữ văn** · Em muốn tập viết mở bài nghị luận. Đọc và góp ý cho em nhé.
- **Tiếng Anh** · Em hay nhầm who và whose. Cho em thử một câu.
- **Lịch sử** · Hỏi em từng câu về Cách mạng tháng Tám năm 1945.
- **Địa lí** · Cho em tập nhận xét một bảng số liệu dân số.

</details>

<details>
<summary>ChatGPT không mở được liên kết thì làm sao?</summary>

Em vẫn có thể nhắn tên môn và bài muốn ôn. Ví dụ, “Em đang học Toán 12, bài tính đơn điệu của hàm số. Hỏi em một câu dễ trước nhé.”

Để ôn sát bài trên lớp, em có thể gửi ảnh trang sách đang học. Nếu ChatGPT chưa đọc được tài liệu của KA, câu luyện có thể khác với kho bài của KA.

</details>

<details>
<summary>Các câu em có thể nhắn cho KA</summary>

| Nhắn cho KA | KA sẽ giúp em |
| --- | --- |
| Mở KA | Mở ứng dụng trên máy và kiểm tra phiên bản |
| KA, em muốn học | Chọn trong 9 mục của 5 môn |
| KA, ôn Văn bài 1 | Học ngay trong chat, trả lời từng câu rồi được chữa |
| KA, thi thử Toán | Mở đúng phòng thi. Em tự bấm bắt đầu |
| KA, xem kết quả học tập | Xem điểm và so sánh các lần thi cùng môn, cùng kỳ thi |
| KA, hôm nay em nên học gì? | Nhận kế hoạch theo thời gian và các lỗi đã chia sẻ |
| KA, cập nhật | Kiểm tra bản mới cho ứng dụng và học liệu trên máy |

</details>

### Làm bài thi thử

**KA 3.4.0** · Em mở **KA On thi 2027** để cập nhật rồi chọn **Làm đề kiểm tra**. Nếu bài cũ hiện **Chờ duyệt**, em vẫn xem được bài làm. Hãy làm đề mới để lấy điểm. KA bỏ qua lượt đang chờ khi so sánh tiến bộ. [Xem các câu và đề đã tạm tách theo môn](Ngan-hang.md).

**Mở phòng thi từ ChatGPT Desktop**

Nếu chưa cài KA trên máy, em hãy [cài KA trước](#cài-đặt-mới). Sau đó, mở ChatGPT trên Windows hoặc MacBook, dán tin nhắn dưới đây vào cuộc trò chuyện với KA rồi bấm **Gửi**.

```text
KA, mở phòng thi thử tốt nghiệp THPT môn Toán trên máy em.
Để em tự bấm bắt đầu khi sẵn sàng.
```

Em có thể thay **Toán** bằng **Ngữ văn, Tiếng Anh, Lịch sử** hoặc **Địa lí**. Nếu luyện thi Bộ Công an, em có thể nhắn **“KA, mở phần thi thử Tiếng Anh của Bộ Công an cho em.”**

Khi ChatGPT có quyền thao tác trên máy, phòng thi sẽ mở trong **trình duyệt**. Em làm bài và nộp bài tại đó.

**Nếu phòng thi chưa mở**, nhấp đúp vào **KA On thi 2027** trên màn hình nền, chọn **Làm đề kiểm tra**, rồi chọn kỳ thi và môn.

**Bắt đầu và nộp bài**

1. Kiểm tra tên kỳ thi và môn. Nhập một biệt danh làm mã học sinh. Dùng lại mã này mỗi lần thi để xem tiến bộ.
2. Bấm **Bắt đầu làm bài** khi sẵn sàng. Với đề mới, đồng hồ bắt đầu chạy từ lúc em bấm nút. Nếu có bài dở, chọn **Tiếp tục làm bài** để làm tiếp theo hạn nộp cũ.
3. Làm bài trực tiếp rồi chọn **Nộp bài**. Với Toán, Anh, Sử, Địa, em xem điểm và lời giải ngay. Với Văn, chọn **Tải bài gửi KA**, gửi tệp cho gia sư chấm rồi nhập phiếu nhận xét.

KA ưu tiên câu chưa gặp và phần em hay sai. Khi luyện nhiều, em có thể gặp lại câu cũ.

<details>
<summary>Xem cách thi thử Toán THPT trong 90 phút</summary>

Kho đề KA tự tạo có **3.348 câu và biến thể**. Ví dụ, em chọn **T09** để ôn tứ phân vị. KA vẫn ra đề đủ các chương. Em có thể nhắn trong ChatGPT “KA, mở đề thi thử Toán ưu tiên T09 cho em”. [Xem cách KA chọn câu](Ngan-hang.md).

1. Mở **KA On thi 2027 → Làm đề kiểm tra** hoặc mở tệp `Kiem-tra.html` đã giải nén. Chọn **Tốt nghiệp THPT → Toán**.
2. Nhập mã học sinh. Ở **Em muốn ôn kỹ bài nào?**, chọn một bài hoặc để KA tự chọn theo kết quả gần đây. Bấm **Bắt đầu làm bài**. Em có **90 phút** kể cả khi đóng trang. Dùng cùng mã, trình duyệt và cách mở để tiếp tục bài đang làm.
3. Chọn A–D cho 12 câu phần I, đánh dấu từng ý trong 4 câu đúng/sai phần II và nhập số cho 6 câu phần III. Có thể nhập `12,5` hoặc `12.5`.
4. Khi nộp hoặc hết giờ, KA chấm theo thang 10 (3 + 4 + 3 điểm). Kéo xuống xem lời giải. Trong **Lịch sử**, lọc **THPT · Toán** để xem điểm từng lượt hoặc làm lại dạng còn yếu.

</details>

#### Làm đề gốc theo môn

> KA, mở đề Văn V034 cho em.

1. Vào **Làm đề kiểm tra**, chọn môn ở phần **THPT** rồi bấm **Làm đề gốc**. Nhập mã học sinh. Chọn **Làm đề** để bắt đầu tính giờ. **Lưu và quay lại** giữ bài viết và câu đã chọn. Đồng hồ vẫn chạy khi em rời trang.
2. Chọn **THPT chấm đủ 10 điểm** nếu muốn so sánh điểm thi thử. Đề có nhãn **Luyện từng phần** giữ nguyên số câu. KA bỏ qua câu chờ giáo viên duyệt và ghi rõ điểm tối đa còn lại. Muốn làm đủ cấu trúc của một môn chưa có đề gốc trọn vẹn, hãy dùng đề KA tự tạo.
3. Sau khi **Nộp bài**, bấm **Xem lời giải**. Với câu tự luận, mở hướng dẫn để tự đối chiếu. Em có thể bấm vào hình hoặc bảng để phóng to.
4. Chọn một môn rồi mở **Lịch sử đề gốc → Tải lịch sử**. Em có thể gửi tệp `KA-de-goc.json` cho KA để phân tích. Lịch sử này lưu riêng theo trình duyệt, cách mở và mã học sinh. Hãy tải về trước khi đổi máy hoặc xóa dữ liệu.

| Môn | Cách chọn bài |
|---|---|
| Toán | 31 đề THPT chấm đủ 10 điểm, mỗi đề 22 câu trong 90 phút. Có thể lọc theo chủ đề. |
| Ngữ văn | Tìm V034 để thử bài có hình. Đọc ngữ liệu, viết bài trong 120 phút rồi so với hướng dẫn. |
| Tiếng Anh | A001–A002 là đề kiểm tra, A003–A006 là phiếu luyện. A101–A110 là TOEIC Part 5 bổ trợ. Với đề thi thử, tìm 2025 hoặc 2026, chọn bộ lọc chấm đủ 10 điểm hoặc luyện từng phần. Mở ngữ liệu tại từng câu. |
| Lịch sử | Tìm theo mã KA, trường hoặc mã đề. Kiểm tra thời lượng ở thẻ đề trước khi bắt đầu. |
| Địa lí | Luyện theo từng phần, giữ mốc thời gian và đơn vị trong bảng. Có thể nhập số thập phân bằng dấu phẩy hoặc dấu chấm. |

**Muốn thi khi mất mạng?** Bộ cài đã đồng bộ đủ đề thì em chỉ cần mở phòng thi như cũ. Nếu em dùng ZIP thủ công, [tải gói ngoại tuyến](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/KA-2027-Offline.zip), giải nén toàn bộ rồi mở `Kiem-tra.html`. Giữ cả năm thư mục `De-Toan`, `De-Van`, `De-Anh`, `De-Su` và `De-Dia` cạnh tệp này. [Xem phạm vi kiểm chứng](Ngan-hang.md).


### Xem kết quả thi và theo dõi tiến bộ trong ChatGPT

**Bước 1. Hỏi KA về điểm thi.** Mở lại cuộc trò chuyện riêng với KA trong ChatGPT trên máy tính. Dán tin nhắn sau rồi bấm **Gửi**.

```text
KA, cho em xem kết quả thi thử Toán tốt nghiệp THPT.
Lập bảng điểm tối đa 5 lần thi gần nhất, từ cũ đến mới.
Lần này em tăng hay giảm bao nhiêu điểm so với lần trước?
Em có 20 phút hôm nay. Em nên ôn phần nào trước?
```

Em có thể thay **Toán** bằng môn em đã thi. Nếu luyện thi Bộ Công an, hãy nói rõ phần thi, chẳng hạn **“KA, xem giúp em kết quả phần Tiếng Anh của Bộ Công an.”**

**Bước 2. Cho KA xem kết quả.** ChatGPT không tự nhận điểm sau mỗi lần thi. Nếu KA có quyền đọc kết quả trên máy, hãy xác nhận đúng mã học sinh của em khi được hỏi. Nếu đã thấy bảng điểm, chuyển sang bước 3.

Nếu KA chưa thấy điểm, em gửi bản tóm tắt theo cách sau.

1. Mở **KA On thi 2027 → Làm đề kiểm tra**. Nhập đúng mã đã dùng khi thi rồi chọn **Xem lịch sử**.
2. Bên cạnh **Lịch sử**, chọn đúng kỳ thi và môn, ví dụ **THPT · Toán**.
3. Bấm **Tóm tắt cho ChatGPT**. Đọc lại, chọn **Sao chép tóm tắt** rồi dán vào cuộc trò chuyện trên và bấm **Gửi**. Giữ tệp sao lưu bài thi cho riêng em.

**Bước 3. Theo dõi tiến bộ.** Sau mỗi lần thi, mở lại cuộc trò chuyện đó và nhắn **“KA, em vừa thi lại. Cập nhật bảng điểm và so sánh với lần trước giúp em.”** Nếu cần, gửi bản tóm tắt mới như bước 2.

Ví dụ, nếu điểm Toán THPT của em là **6,0 → 6,5 → 7,5**, em đã tăng **1,0 điểm** so với lần trước và **1,5 điểm** so với lần đầu trong bảng.

<details>
<summary>Vì sao em chưa thấy điểm hoặc chưa so sánh được?</summary>

- Dùng lại đúng máy, trình duyệt, cách mở phòng thi và mã học sinh lúc làm bài.
- Bản tóm tắt chỉ tính bài đã có điểm. Nếu bài Văn còn **Chờ chấm**, hãy nhập phiếu nhận xét sau khi được chấm.
- Cần ít nhất hai bài có điểm **cùng môn và cùng kỳ thi** để so sánh. Nếu mới thi một lần, em có thể nhắn “KA, giúp em chọn một phần cần ôn cho lần thi sau.”

</details>

<details>
<summary>Cách giữ lịch sử khi đổi máy hoặc đổi trình duyệt</summary>

Khi em mở trực tiếp tệp HTML, lịch sử được lưu trong trình duyệt. Dùng lại cùng máy, trình duyệt, cách mở và mã học sinh. Trước khi đổi máy, đổi trình duyệt hoặc cập nhật thủ công, chọn **Sao lưu tất cả lượt của em**. Ở bản mới, chọn **Nhập bản sao** và dùng lại mã cũ. Giữ tệp này riêng. Người khác dùng cùng máy có thể xem bài nếu biết mã của em.

</details>

<details>
<summary>Thử một bài Ngữ văn ở Góc tự học</summary>

1. Trong Góc tự học, gõ `may tre dan` vào ô **Tìm trong 4 môn** rồi nhấn **Enter**.
2. KA mở bài **VA08** có văn bản *Đồ dùng mây tre đan*. Đọc trọng tâm, tự trả lời ba câu rồi chọn **Xem lời giải và tự chấm**.
3. Bấm **Ghi ngày ôn hôm nay**. Em có thể dừng ở đây hoặc chọn **Mở phòng kiểm tra** để thi thử.

</details>

<details>
<summary>Ôn Toán 12 cả hai tập</summary>

Trong Codex, nhắn `$ka-assistant Em muốn ôn công thức Bayes, hỏi em từng câu.` Hoặc chọn **9** khi KA hiện danh sách. Trong ChatGPT, dùng [gói gia sư](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/ka-assistant.zip) hoặc gửi [hướng dẫn Toán](ChatGPT/Toan-12.txt) cùng [kho Toán](ChatGPT/Kho-Toan.txt). [Xem phần chữa](ChatGPT/Chua/Chua-Toan.txt) sau khi tự làm.

Kho Toán có **19 bài, 101 câu và cụm câu luyện** trong chat. Em có thể nhắn “KA, cho em làm TN09 về tứ phân vị, đợi em trả lời rồi chữa” hoặc “KA, em muốn làm đúng/sai DS13 về chuyển động”.

- **Tập một (T01–T10)** · Đạo hàm và đồ thị, vectơ trong không gian, thống kê số liệu ghép nhóm. Thử nhắn “KA, cho em ôn T03. Vì sao mẫu bằng 0 chưa chắc có tiệm cận đứng?” [Đọc Tập một tại NXB](https://taphuan.nxbgd.vn/tap-huan/doc-sach/sgk-toan-12-tap-mot.4701677790).
- **Tập hai (T11–T19)** · Nguyên hàm và tích phân, phương pháp tọa độ trong không gian, xác suất có điều kiện. Thử nhắn “KA, cho em luyện T19 bằng sơ đồ cây.” [Đọc Tập hai tại NXB](https://taphuan.nxbgd.vn/tap-huan/doc-sach/sgk-toan-12-tap-hai.4701686488).

<details>
<summary>Em muốn dùng lệnh $ka-toan trong Codex?</summary>

Nếu đã dùng bộ cài từ 3.4.0, em chỉ cần mở lại Codex và gõ `$ka-toan`.

Nếu chỉ muốn cài riêng môn Toán, [tải skill Toán](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest/download/ka-toan.zip) rồi giải nén. Chép thư mục `ka-toan` chứa `SKILL.md` vào thư mục `.agents/skills` của dự án Codex và mở lại dự án. Thử `$ka-toan Em muốn học T16 về góc trong không gian.` Nếu đã có lệnh này, em không cần cài thêm. Bản tải riêng cập nhật thủ công.

</details>

</details>

<details>
<summary>Dùng tệp học liệu trong ChatGPT</summary>

**ChatGPT dùng tệp rời** · Mở [tệp hướng dẫn](ChatGPT/Gia-su-2027.txt) và sao chép toàn bộ nội dung vào chat mới. Để gia sư tra đúng bài, gửi thêm tệp của môn em học. Chọn [Toán](ChatGPT/Kho-Toan.txt), [Ngữ văn](ChatGPT/Kho-Ngu-van.txt), [Tiếng Anh](ChatGPT/Kho-Tieng-Anh.txt), [Lịch sử](ChatGPT/Kho-Lich-su.txt) hoặc [Địa lí](ChatGPT/Kho-Dia-li.txt). Nếu đã cài KA, chọn **Mở thư mục KA** → **ChatGPT** để tìm các tệp này.

</details>

<details>
<summary>Em muốn tự lưu mỗi bài thi thành một tệp trên máy thì làm thế nào?</summary>

Nếu máy có Python 3.10 trở lên, chọn **Lưu qua Python** trong KA trên Windows. Với bản ZIP, mở `Mo-KA.cmd` trên Windows hoặc chạy `python3 -B KA.py` trong thư mục đã giải nén trên macOS hay Linux. Giữ cửa sổ này mở trong lúc thi.

Bài làm nằm trong `KA-2027/Bai-kiem-tra` ở thư mục cá nhân. Nếu đã thi bằng cách mở trực tiếp tệp HTML, hãy sao lưu và nhập lại lịch sử khi chuyển cách mở.

</details>

<details>
<summary>KA dùng sách và mẫu thi nào?</summary>

Góc tự học của Văn, Anh, Sử, Địa có **77 bài và phần ôn, 154 thẻ ghi nhớ, 231 câu tự kiểm**. Góc tự học dùng 5 cuốn lớp 12 thuộc bộ Kết nối tri thức với cuộc sống, gồm cả *Tiếng Anh 12 – Global Success*. Phần nghe Tiếng Anh đang chờ kiểm chứng.

KA đã đối chiếu mục lục và trang mở đầu từng bài. Khi cần trích dẫn hoặc đọc số liệu, hãy kiểm tra trang sách gốc. [Tra 752 trang sách](Theo-doi-trang.csv) · [Xem nguồn và ngày rà soát](ChatGPT/Cap-nhat.txt).

KA dùng định dạng tốt nghiệp THPT từ năm 2025 và mẫu Bộ Công an năm 2026 để luyện tập. Cấu trúc thi năm 2027 cần đối chiếu với công bố chính thức. KA luyện từng phần thi Bộ Công an của Văn, Anh, Sử và Địa trong phòng kiểm tra. Đề Toán tính giờ hiện dành cho thi tốt nghiệp THPT. Thời gian 180 phút dành cho toàn bài thi Bộ Công an.

</details>

<details>
<summary>Hướng dẫn dành cho trợ lý ChatGPT Desktop và Codex</summary>

Khi học sinh gửi lời nhắn ở mục Học với ChatGPT, hỏi ngay “Em muốn ôn Toán, Ngữ văn, Tiếng Anh, Lịch sử hay Địa lí?” rồi đợi. Nếu đã nêu môn, vào bài ngay. Dùng [hướng dẫn gia sư](ChatGPT/Gia-su-2027.txt) và [cách tìm KA trên máy](ChatGPT/KA-Desktop.txt) khi có quyền. Nếu chưa đọc được học liệu, nói rõ và dùng bài tự soạn phù hợp thay vì nhận đã đọc.

Khi em yêu cầu cài trên máy, cài và xác minh đủ 8 skill, gồm cả `ka-toan`, theo [hướng dẫn cài KA](https://github.com/trongnguyen13/ka-on-thi-2027/blob/main/INSTALL.md). Nếu chỉ có liên kết và chưa rõ mục đích, hỏi em muốn học hay cài trên máy. Không tự cài khi em chỉ muốn học.

</details>

[Hướng dẫn chi tiết](BAT-DAU.md) · [Ngân hàng câu hỏi](Ngan-hang.md) · [Bản phát hành mới nhất](https://github.com/trongnguyen13/ka-on-thi-2027/releases/latest)
