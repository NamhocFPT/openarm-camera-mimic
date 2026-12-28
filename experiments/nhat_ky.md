
## 25/12/2026 08:46: MediaPipe, webcam, 20 giây mỗi lượt

| Lượt | Khung/giây | ms/khung | Thấy tay % | Chạm mép % | Số lần đóng (chưa lọc) | Số lần đóng (có lọc) | Số lần đóng đúng ra |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1/4 Xoe tay, giu yen | 30 | 11 | 100 | 0 | 0 | 0 | 0 |
| 2/4 Chum roi mo ngon 10 lan | 30 | 11 | 100 | 0 | 8 | 7 | 10 |
| 3/4 Gia gap hop roi dat, 3 lan | 30 | 11 | 100 | 13 | 7 | 5 | 3 |
| 4/4 Van xoe tay: che ngon, xoay, chia ngon | 30 | 11 | 97 | 6 | 10 | 3 | 0 |

Kết luận: MediaPipe thấy tay 97-100%, 30 khung/giây trên CPU. Nhận đóng/mở bằng
chụm ngón chưa đủ tin: khi che ngón, đóng nhầm 10 lần, có lọc còn 3 lần.
Khi thu demo sẽ dùng phím cách để đóng/mở kẹp. Mới đo 1 lần, chưa có độ sâu.
