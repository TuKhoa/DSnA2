"""
[TV3] Trình chiếu toàn màn hình (1920x1080 trên Màn hình 1) cho biểu đồ PNG,
trang PDF báo cáo (render qua PyMuPDF) và ảnh kết quả AC trong lúc quay video demo.

Mục đích:
  - Thay thế Microsoft Edge (tránh lỗi trắng trang / nháy cửa sổ / lộ IDE nền).
  - Tự động đặt DPI-aware và ghim cứng tại tọa độ (0, 0) kích thước 1920x1080 trên Màn hình 1.
  - Chừa trống vùng đáy màn hình cho phụ đề video không che nội dung biểu đồ/bảng.
"""

import argparse
import ctypes
import json
import tkinter as tk
from pathlib import Path

import pymupdf
from PIL import Image, ImageTk


def render_pdf_pages(pdf_path: Path, pages: list[int], out_dir: Path, zoom: float = 2.5) -> dict[int, Path]:
    """Chuyển các trang PDF (đánh số từ 1) thành ảnh PNG độ phân giải cao."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rendered: dict[int, Path] = {}
    doc = pymupdf.open(str(pdf_path))
    mat = pymupdf.Matrix(zoom, zoom)
    try:
        for pno in pages:
            idx = pno - 1
            if 0 <= idx < len(doc):
                pix = doc[idx].get_pixmap(matrix=mat, alpha=False)
                out_png = out_dir / f"report_p{pno:02d}.png"
                pix.save(str(out_png))
                rendered[pno] = out_png
    finally:
        doc.close()
    return rendered


class DemoSlideViewer:
    """Cửa sổ Tkinter toàn màn hình 1920x1080 trình chiếu tuần tự theo danh sách slide."""

    def __init__(self, slides: list[dict]) -> None:
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass

        self.slides = slides
        self.idx = 0
        self.photo_ref = None

        self.root = tk.Tk()
        self.root.title("TSP Demo Slides")
        self.root.configure(bg="#0B0F17")
        self.root.overrideredirect(True)
        self.root.geometry("1920x1080+0+0")
        self.root.attributes("-topmost", True)
        self.root.config(cursor="none")

        # Thanh tiêu đề phía trên (chừa khoảng cho banner tua nếu có, font to rõ)
        self.header = tk.Frame(self.root, bg="#111827", height=84)
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        self.lbl_title = tk.Label(
            self.header,
            text="",
            fg="#38BDF8",
            bg="#111827",
            font=("Segoe UI", 24, "bold"),
            anchor="w",
            padx=36,
        )
        self.lbl_title.pack(side="left", fill="both", expand=True)

        self.lbl_counter = tk.Label(
            self.header,
            text="",
            fg="#94A3B8",
            bg="#111827",
            font=("Segoe UI", 18, "bold"),
            anchor="e",
            padx=36,
        )
        self.lbl_counter.pack(side="right", fill="y")

        # Khung hiển thị ảnh chính (chừa 150px ở đáy để phụ đề .ass không đè lên biểu đồ)
        self.stage = tk.Frame(self.root, bg="#0B0F17", width=1920, height=846)
        self.stage.pack(fill="both", expand=False, side="top")
        self.stage.pack_propagate(False)

        self.lbl_image = tk.Label(self.stage, bg="#0B0F17")
        self.lbl_image.place(relx=0.5, rely=0.5, anchor="center")

        self.footer = tk.Frame(self.root, bg="#0B0F17", height=150)
        self.footer.pack(fill="x", side="bottom")
        self.footer.pack_propagate(False)

        self.lbl_caption = tk.Label(
            self.footer,
            text="",
            fg="#CBD5E1",
            bg="#0B0F17",
            font=("Segoe UI", 16),
            anchor="n",
            pady=6,
        )
        self.lbl_caption.pack(fill="x")

        self.root.after(150, self._show_next)

    def _show_next(self) -> None:
        if self.idx >= len(self.slides):
            self.root.destroy()
            return

        slide = self.slides[self.idx]
        img_path = Path(slide["image"])
        title = slide.get("title", img_path.name)
        caption = slide.get("caption", "")
        duration_ms = int(float(slide.get("duration", 10.0)) * 1000)

        self.lbl_title.config(text=title)
        self.lbl_counter.config(text=f"Slide {self.idx + 1}/{len(self.slides)}")
        self.lbl_caption.config(text=caption)

        if img_path.exists():
            im = Image.open(img_path).convert("RGB")
            max_w, max_h = 1840, 824
            scale = min(max_w / im.width, max_h / im.height)
            new_w = max(1, int(im.width * scale))
            new_h = max(1, int(im.height * scale))
            resized = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
            self.photo_ref = ImageTk.PhotoImage(resized)
            self.lbl_image.config(image=self.photo_ref, text="")
        else:
            self.photo_ref = None
            self.lbl_image.config(
                image="",
                text=f"[Khong tim thay anh: {img_path}]",
                fg="#F87171",
                font=("Segoe UI", 22, "bold"),
            )

        self.root.update_idletasks()
        self.idx += 1
        self.root.after(duration_ms, self._show_next)

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Trình chiếu toàn màn hình 1080p cho demo TSP")
    parser.add_argument("--spec", type=Path, help="File JSON danh sách slide trình chiếu")
    parser.add_argument("--render-pdf", type=Path, help="Xuất trang PDF sang PNG trước khi chiếu")
    parser.add_argument("--pages", type=str, default="7,19,22,26", help="Danh sách số trang PDF, ví dụ: 7,19,22,26")
    parser.add_argument("--pdf-out", type=Path, help="Thư mục lưu ảnh trang PDF")
    args = parser.parse_args()

    if args.render_pdf and args.pdf_out:
        page_nums = [int(x.strip()) for x in args.pages.split(",") if x.strip()]
        rendered = render_pdf_pages(args.render_pdf, page_nums, args.pdf_out)
        print(f"[DONE] Da xuat {len(rendered)} trang PDF sang {args.pdf_out}")
        if not args.spec:
            return

    if not args.spec or not args.spec.exists():
        raise FileNotFoundError("Can truyen --spec <slides.json> hop le.")

    slides = json.loads(args.spec.read_text(encoding="utf-8-sig"))
    viewer = DemoSlideViewer(slides)
    viewer.run()


if __name__ == "__main__":
    main()
