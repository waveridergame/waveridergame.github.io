# waveridergame.github.io: theme mới (kiểu fridaynightfunkinfnf.io)

## Cấu trúc
- `data/games.json`: cấu hình site (GA4, GSC, menu, cột "popular") và danh sách game
- `content/<slug>.html`: bài viết của từng game (phần dưới H1); `content/home.html` là bài trang chủ
- `rs/css/style.css`, `rs/js/main.js`: theme. Màu và kích thước nằm ở `:root` đầu file CSS
- `rs/brand/`: logo, favicon, banner chia sẻ 1200×630
- `rs/imgs/<slug>.webp` (512), `-141.webp` (lưới New Games), `-90.webp` (cột trái)
- `tools/build.py`: dựng lại toàn bộ HTML, sitemap.xml, robots.txt từ data + content
- `tools/thumb.py`: tạo ảnh unique từ ảnh gốc
- `tools/add_game.py`: đăng 1 game mới (ảnh + bài + build)

## Đăng game mới
```
python3 tools/add_game.py --name "Tên Game" --iframe https://.../ --image anh-goc.png \
  --content bai-viet.html --title "..." --description "meta 165 ký tự"
git add -A && git commit -m "Add Tên Game" && git push
```

## Ghi chú
- File cũ `rs/css/all.css`, `rs/js/footer.js`, `rs/js/jquery-3.4.1.min.js` và ảnh png/jpg cũ không còn được dùng. Có thể xóa sau khi theme mới chạy ổn.
- Like/dislike chỉ lưu trên máy người chơi (GitHub Pages không có server).
- Ảnh "unique": mỗi ảnh được cắt lệch, chỉnh màu, thêm viền sóng riêng theo slug, nên file và mã băm khác hẳn ảnh gốc. Nội dung hình vẫn là ảnh của game.
