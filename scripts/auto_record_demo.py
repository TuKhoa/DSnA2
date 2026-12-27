"""
[TV3] Script tự động điều khiển Màn hình 1 (1920x1080) và quay clip thực nghiệm (ffmpeg gdigrab)
cho Video Demo Thực Nghiệm (~6-7 phút sau khi tua 10x) trên đúng commit nộp bài.

Cải tiến V2:
  - Khóa vùng quay cố định Màn hình 1: -offset_x 0 -offset_y 0 -video_size 1920x1080 -draw_mouse 0
    (bro có thể thao tác nhẹ trên Màn hình 2 và dùng Discord mà không lọt hình/âm thanh).
  - PowerShell ép tọa độ Màn hình 1 (0, 0), cỡ chữ lớn 34px Consolas Bold, chcp 65001 trước khi set font,
    in UTF-8 chuẩn không lỗi mojibake.
  - Dùng slide_viewer.py (Tkinter + Pillow + PyMuPDF) trình chiếu toàn màn hình biểu đồ PNG,
    trang bảng lý thuyết/kết quả từ PDF và 3 ảnh AC (thay thế hoàn toàn Edge).
  - Giữ terminal mở che nền cho tới sau khi ffmpeg dừng hẳn (không lộ màn hình Antigravity).
"""

import argparse
import ctypes
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import imageio_ffmpeg


ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001
ES_DISPLAY_REQUIRED = 0x00000002


def prevent_sleep(enable: bool) -> None:
    flags = (ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED) if enable else ES_CONTINUOUS
    ctypes.windll.kernel32.SetThreadExecutionState(flags)


def find_vs_vcvars64() -> str | None:
    for candidate in (
        r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat",
        r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Auxiliary\Build\vcvars64.bat",
        r"C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat",
    ):
        if Path(candidate).exists():
            return candidate
    return None


def find_vs_msbuild() -> str | None:
    for candidate in (
        r"C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\MSBuild.exe",
        r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise\MSBuild\Current\Bin\MSBuild.exe",
        r"C:\Program Files\Microsoft Visual Studio\18\Community\MSBuild\Current\Bin\MSBuild.exe",
    ):
        if Path(candidate).exists():
            return candidate
    return shutil.which("msbuild")


def create_slide_specs(repo_root: Path, out_dir: Path) -> tuple[Path, Path]:
    """Tạo sẵn file JSON slide cho Cảnh 4 (Lý thuyết + Kết quả) và Cảnh 5 (Mở rộng + Bài AC)."""
    pdf_slides = out_dir / "_pdf_slides"
    repro_charts = out_dir / "repro_charts"
    imgs_dir = repo_root / "report" / "images"

    slides_c4 = [
        {
            "image": str(pdf_slides / "report_p07.png"),
            "title": "Co so ly thuyet: So sanh do phuc tap 6 giai thuat TSP (Bao cao Trang 7)",
            "caption": "Bang 2.1: Doi chieu 3 giai thuat Chinh xac O(n!), O(n^2*2^n), Nhanh can va 3 giai thuat Gan dung da thuc O(n^2)",
            "duration": 20.0,
        },
        {
            "image": str(repro_charts / "07_all_algorithms_compare_log.png"),
            "title": "Toan canh thuc nghiem 6 giai thuat (n = 5..500, thang log)",
            "caption": "Hinh 4.1: Tach biet ro mien bung no ham mu (n <= 20) va mien da thuc (n <= 500)",
            "duration": 20.0,
        },
        {
            "image": str(repro_charts / "01_exact_time_log.png"),
            "title": "Nhom Chinh xac: Thoi gian thuc thi & Duong ly thuyet (n = 5..20)",
            "caption": "Held-Karp O(n^2*2^n) on dinh nhat o n=20 (~401 ms); Vet can vuot nguong 30s tu n >= 12",
            "duration": 20.0,
        },
        {
            "image": str(repro_charts / "05_solution_quality_gap.png"),
            "title": "Chat luong loi giai (% sai lech so voi toi uu OPT, n = 5..20)",
            "caption": "2-opt giu sai lech rat thap (~0%..3%); Nearest Neighbor lech ~14..22%; MST 2-Approx luon duoi nguong +100%",
            "duration": 22.0,
        },
        {
            "image": str(repro_charts / "15_tradeoff_speed_vs_quality.png"),
            "title": "Danh doi Toc do vs Chat luong loi giai & Khuyen nghi ap dung",
            "caption": "2-opt dat diem can bang toi uu cho quy mo vua va lon (n=500 trong ~24.5 ms); MST va NN dat toc do duoi 1 ms",
            "duration": 21.0,
        },
        {
            "image": str(pdf_slides / "report_p22.png"),
            "title": "Bang thong ke chi tiet Nhom Gan dung trong Bao cao PDF (Trang 22)",
            "caption": "Bang 4.3 & 4.4: Doi chieu sai lech % (n=11..20) va thoi gian/so phep toan/do dai tour (n=30..400)",
            "duration": 16.0,
        },
    ]

    slides_c5 = [
        {
            "image": str(repro_charts / "14_non_metric_and_wc_nn.png"),
            "title": "Phan mo rong: Du lieu Phi Metric & Bay tham lam Nearest Neighbor",
            "caption": "Mat bat dang thuc tam giac pha vo bao chung 2*OPT (+28.090%); tren wc_nn, 2-opt va MST giu 0% sai lech",
            "duration": 22.0,
        },
        {
            "image": str(pdf_slides / "report_p26.png"),
            "title": "Bang tong hop ket qua Worst-Case & Phi Metric (Bao cao Trang 26)",
            "caption": "Bang 4.5 & Hinh 4.14: So phep toan cua Nhanh can tang 10.43x tren cum roi rac (wc_bnb, n=14)",
            "duration": 18.0,
        },
        {
            "image": str(imgs_dir / "CSES_1690.png"),
            "title": "Bai luyen tap 1: CSES 1690 - Hamiltonian Flights (Accepted)",
            "caption": "Quy hoach dong Bitmask tuong duong Held-Karp (dem so duong di Hamilton tren DAG, mod 10^9+7)",
            "duration": 15.0,
        },
        {
            "image": str(imgs_dir / "LeetCode_847.png"),
            "title": "Bai luyen tap 2: LeetCode 847 - Shortest Path Visiting All Nodes (Accepted)",
            "caption": "BFS + trang thai Bitmask O(n^2 * 2^n), dat 0 ms Accepted tren he thong LeetCode",
            "duration": 15.0,
        },
        {
            "image": str(imgs_dir / "LeetCode_943.png"),
            "title": "Bai luyen tap 3: LeetCode 943 - Find the Shortest Superstring (Accepted)",
            "caption": "Quy ve bai toan duong di Hamilton ngan nhat theo phan trung lap xau va giai bang DP Bitmask",
            "duration": 16.0,
        },
    ]

    p4 = out_dir / "_slides_c4.json"
    p5 = out_dir / "_slides_c5.json"
    p4.write_text(json.dumps(slides_c4, ensure_ascii=False, indent=2), encoding="utf-8")
    p5.write_text(json.dumps(slides_c5, ensure_ascii=False, indent=2), encoding="utf-8")
    return p4, p5


def create_driver_script(
    repo_root: Path,
    out_dir: Path,
    meta_path: Path,
    done_flag: Path,
    ff_stopped_flag: Path,
) -> Path:
    """Sinh script PowerShell ghim tại Màn hình 1 để chạy 6 phân cảnh rõ nét (font 34px)."""
    repro_data = out_dir / "repro_data"
    repro_res = out_dir / "repro_results"
    repro_charts = out_dir / "repro_charts"
    pdf_slides = out_dir / "_pdf_slides"
    rel_repro_res = os.path.relpath(repro_res, repo_root)
    slides_c4_path, slides_c5_path = create_slide_specs(repo_root, out_dir)
    ps_log = out_dir / "scenes_ps.log"
    vcvars64 = find_vs_vcvars64()
    msbuild = find_vs_msbuild() or "msbuild"
    build_cmd = (
        f'cmd /c "`"{vcvars64}`" >nul && msbuild TSP_Project.sln /p:Configuration=Release /p:Platform=x64 /m /nologo /v:minimal"'
        if vcvars64
        else f'& "{msbuild}" TSP_Project.sln /p:Configuration=Release /p:Platform=x64 /m /nologo /v:minimal'
    )

    ps_script = out_dir / "_run_demo_scenes.ps1"
    content = rf'''$ErrorActionPreference = "Continue"
chcp 65001 >$null
[Console]::InputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
$Host.UI.RawUI.WindowTitle = "TSP Demo Thuc Nghiem - COSC23040"
$Host.UI.RawUI.BackgroundColor = "Black"
$Host.UI.RawUI.ForegroundColor = "White"
Clear-Host

# Ép DPI-aware, ghim cửa sổ PowerShell lên Màn hình 1 (0,0,1920x1080) với font Consolas 34px đậm
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class WinDemo {{
    [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
    [DllImport("kernel32.dll")] public static extern IntPtr GetStdHandle(int nStdHandle);
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr hWnd, int X, int Y, int nWidth, int nHeight, bool bRepaint);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    public struct CONSOLE_FONT_INFOEX {{
        public uint cbSize;
        public uint nFont;
        public short dwFontSizeX;
        public short dwFontSizeY;
        public uint FontFamily;
        public uint FontWeight;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)]
        public string FaceName;
    }}
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    public static extern bool SetCurrentConsoleFontEx(IntPtr hConsoleOutput, bool bMaximumWindow, ref CONSOLE_FONT_INFOEX lpConsoleCurrentFontEx);
    public static void Setup() {{
        SetProcessDPIAware();
        IntPtr hOut = GetStdHandle(-11);
        CONSOLE_FONT_INFOEX info = new CONSOLE_FONT_INFOEX();
        info.cbSize = (uint)Marshal.SizeOf(typeof(CONSOLE_FONT_INFOEX));
        info.dwFontSizeX = 0;
        info.dwFontSizeY = 24;
        info.FontFamily = 54;
        info.FontWeight = 700;
        info.FaceName = "Consolas";
        SetCurrentConsoleFontEx(hOut, false, ref info);
        IntPtr h = GetConsoleWindow();
        MoveWindow(h, 0, 0, 1920, 1080, true);
        ShowWindow(h, 3);
        SetForegroundWindow(h);
    }}
    public static void Focus() {{
        IntPtr h = GetConsoleWindow();
        ShowWindow(h, 9);
        MoveWindow(h, 0, 0, 1920, 1080, true);
        ShowWindow(h, 3);
        SetForegroundWindow(h);
    }}
}}
"@
[WinDemo]::Setup()
try {{ Start-Transcript -Path "{str(ps_log)}" -Force | Out-Null }} catch {{}}

$repo = "{str(repo_root)}"
Set-Location $repo
$t0 = [System.Diagnostics.Stopwatch]::StartNew()
$meta = @{{ scene_starts = @{{}}; fast_forwards = @() }}

# Render sẵn các trang bảng/lý thuyết từ BAO_CAO_TIEU_LUAN_TSP.pdf
python .\scripts\slide_viewer.py --render-pdf ".\report\BAO_CAO_TIEU_LUAN_TSP.pdf" --pages "7,19,22,26" --pdf-out "{str(pdf_slides)}" | Out-Null

function Mark-Scene($id, $title) {{
    $meta.scene_starts[$id] = [math]::Round($t0.Elapsed.TotalSeconds, 2)
    Clear-Host
    Write-Host ""
    Write-Host ""
    Write-Host "============================================================" -ForegroundColor Cyan
    Write-Host "  $title" -ForegroundColor Yellow
    Write-Host "============================================================" -ForegroundColor Cyan
}}

# --- CANH 1: Gioi thieu & Ma commit ---
Mark-Scene "scene_1_intro" "[CANH 1] GIOI THIEU DE TAI TSP & MA COMMIT NOP BAI"
Write-Host ">> git log -1 --oneline" -ForegroundColor Green
git --no-pager log -1 --oneline
Write-Host ">> git status -s" -ForegroundColor Green
git --no-pager status -s
Write-Host ""
Write-Host "De 2: Nguoi ban hang (TSP) - Bai toan toi uu to hop NP-kho" -ForegroundColor White
Write-Host " - 3 Giai thuat Chinh xac: Vet can O(n!), Held-Karp O(n^2*2^n), Nhanh can"
Write-Host " - 3 Giai thuat Gan dung : Nearest Neighbor, 2-opt, MST 2-Approx"
Start-Sleep -Seconds 45

# --- CANH 2: Moi truong & Cai dat ---
Mark-Scene "scene_2_env" "[CANH 2] MOI TRUONG DO & BIEN DICH THEO README"
Write-Host ">> Cau hinh may do:" -ForegroundColor Green
Write-Host " - CPU: Intel Core i5-12450HX (12 luong) | RAM: 12 GB | OS: Windows 11"
python --version
Write-Host ""
Write-Host ">> Cau truc kho ma nguon (README):" -ForegroundColor Green
Write-Host "  TSP_Project/src/   : Ma nguon C++17 (6 giai thuat + kiem thu + benchmark)"
Write-Host "  scripts/           : Sinh du lieu (generate_data.py) & ve do thi (plot_charts.py)"
Write-Host "  practice/          : 3 bai luyen tap CSES 1690, LeetCode 847, LeetCode 943"
Write-Host "  report/            : Bao cao PDF/DOCX + anh minh chung thuc nghiem"
Write-Host ""
Write-Host ">> Bien dich Release | x64 bang MSBuild:" -ForegroundColor Green
{build_cmd}
Start-Sleep -Seconds 19

# --- CANH 3: Chay thuc nghiem chinh ---
Mark-Scene "scene_3_exp" "[CANH 3] CHAY THUC NGHIEM TAI LAP (SINH DU LIEU -> TEST -> BENCHMARK -> DO THI)"
if (Test-Path "{str(repro_data)}") {{ Remove-Item "{str(repro_data)}" -Recurse -Force }}
if (Test-Path "{str(repro_res)}") {{ Remove-Item "{str(repro_res)}" -Recurse -Force }}
if (Test-Path "{str(repro_charts)}") {{ Remove-Item "{str(repro_charts)}" -Recurse -Force }}

Write-Host ">> 1) Sinh 185 bo du lieu .tsp:" -ForegroundColor Green
python .\scripts\generate_data.py --output-dir "{str(repro_data)}"
Start-Sleep -Seconds 12

Write-Host ">> 2) Kiem thu tinh dung cheo (.\x64\Release\TSP_Project.exe --test):" -ForegroundColor Green
.\x64\Release\TSP_Project.exe --test
Start-Sleep -Seconds 10

Write-Host ">> 3) Chay benchmark toan bo 185 dau vao (--output-dir {rel_repro_res}):" -ForegroundColor Green
$bStart = $t0.Elapsed.TotalSeconds
.\x64\Release\TSP_Project.exe --benchmark --output-dir "{rel_repro_res}"
$bEnd = $t0.Elapsed.TotalSeconds
if (($bEnd - $bStart) -gt 45.0) {{
    $meta.fast_forwards += @{{ start = [math]::Round($bStart + 12.0, 2); end = [math]::Round($bEnd - 6.0, 2); speed = 10.0 }}
}}
Start-Sleep -Seconds 5

Write-Host ">> 4) Xuat 15 bieu do PNG tu summary.csv:" -ForegroundColor Green
python .\scripts\plot_charts.py --summary "{str(repro_res)}\summary.csv" --charts-dir "{str(repro_charts)}"
Start-Sleep -Seconds 6

# --- CANH 4: Ly thuyet & Ket qua thuc nghiem ---
Mark-Scene "scene_4_results" "[CANH 4] LY THUYET, BANG SO LIEU & BIEU DO THUC NGHIEM"
Write-Host ">> Ket qua ngau nhien Euclid (n = 11, 20, 500) tu summary.csv:" -ForegroundColor Green
$env:TSP_SUMMARY = "{str(repro_res)}\summary.csv"
python -c "import os, pandas as pd; df=pd.read_csv(os.environ['TSP_SUMMARY']); print(df[(df.dataset_type=='random_euclid') & (df.n.isin([11,20,500]))][['n','algorithm','time_ms_mean','cost_mean','gap_mean_pct']].to_string(index=False))"
Start-Sleep -Seconds 7
python .\scripts\slide_viewer.py --spec "{str(slides_c4_path)}"
[WinDemo]::Focus()
Start-Sleep -Seconds 2

# --- CANH 5: Mo rong & 3 bai luyen tap ---
Mark-Scene "scene_5_bonus" "[CANH 5] MO RONG: PHI METRIC, WORST-CASE & 3 BAI LUYEN TAP"
$env:TSP_SUMMARY = "{str(repro_res)}\summary.csv"
python -c "import os, pandas as pd; df=pd.read_csv(os.environ['TSP_SUMMARY']); print(df[df.dataset_type.isin(['wc_bnb','wc_nn','non_metric']) & df.n.isin([10,14,18])][['dataset_type','n','algorithm','time_ms_mean','gap_mean_pct']].to_string(index=False))"
Start-Sleep -Seconds 7
python .\scripts\slide_viewer.py --spec "{str(slides_c5_path)}"
[WinDemo]::Focus()
Start-Sleep -Seconds 2

# --- CANH 6: Ket thuc & Goi nop ---
Mark-Scene "scene_6_outro" "[CANH 6] TONG KET HO SO NOP BAI"
Write-Host ">> Trang thai kho ma va ma commit nop bai:" -ForegroundColor Green
git --no-pager log -1 --oneline
git --no-pager status -s
Write-Host ""
Write-Host "Hoan tat tai lap 185 bo du lieu, 15 bieu do va bao cao PDF!" -ForegroundColor Cyan

try {{ Stop-Transcript | Out-Null }} catch {{}}
$meta | ConvertTo-Json -Depth 5 | Set-Content -Path "{str(meta_path)}" -Encoding UTF8
"DONE" | Set-Content -Path "{str(done_flag)}" -Encoding UTF8

# Giu terminal che man hinh cho den khi Python bao da dung ffmpeg hoan toan
$waitCount = 0
while (-not (Test-Path "{str(ff_stopped_flag)}") -and $waitCount -lt 100) {{
    Start-Sleep -Milliseconds 200
    $waitCount++
}}
'''
    ps_script.write_text(content, encoding="utf-8-sig")
    return ps_script


def record_desktop(repo_root: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_mp4 = out_dir / "demo_raw.mp4"
    meta_json = out_dir / "demo_raw_meta.json"
    done_flag = out_dir / "_done.flag"
    ff_stopped_flag = out_dir / "_ff_stopped.flag"
    for f in (done_flag, ff_stopped_flag):
        if f.exists():
            f.unlink()

    ps_script = create_driver_script(repo_root, out_dir, meta_json, done_flag, ff_stopped_flag)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    ffmpeg_log = out_dir / "ffmpeg_record.log"

    prevent_sleep(True)
    ff_proc = None
    ps_proc = None
    log_fh = open(ffmpeg_log, "w", encoding="utf-8", errors="replace")
    try:
        # Khóa cứng gdigrab trên Màn hình 1 (0,0 -> 1920x1080) và ẩn con trỏ chuột
        ff_cmd = [
            ffmpeg_exe,
            "-y",
            "-hide_banner",
            "-probesize",
            "50M",
            "-analyzeduration",
            "10M",
            "-f",
            "gdigrab",
            "-framerate",
            "30",
            "-offset_x",
            "0",
            "-offset_y",
            "0",
            "-video_size",
            "1920x1080",
            "-draw_mouse",
            "0",
            "-i",
            "desktop",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(raw_mp4),
        ]
        ff_proc = subprocess.Popen(
            ff_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=log_fh,
        )
        time.sleep(2.5)
        if ff_proc.poll() is not None:
            log_fh.flush()
            tail = ffmpeg_log.read_text(encoding="utf-8", errors="replace")[-1000:]
            raise RuntimeError(f"ffmpeg gdigrab thoat som (rc={ff_proc.returncode}):\n{tail}")

        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 3  # SW_SHOWMAXIMIZED
        # Gọi trực tiếp conhost.exe để bỏ qua Windows Terminal (wt.exe), giúp SetCurrentConsoleFontEx có hiệu lực 100%
        ps_proc = subprocess.Popen(
            ["conhost.exe", "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps_script)],
            creationflags=subprocess.CREATE_NEW_CONSOLE,
            startupinfo=si,
        )

        # Đợi tới khi PowerShell ghi _done.flag (Cảnh 6 đã xong nhưng PowerShell vẫn giữ cửa sổ mở!)
        while ps_proc.poll() is None:
            if done_flag.exists():
                time.sleep(10.0)
                break
            time.sleep(0.5)
    finally:
        if ff_proc and ff_proc.poll() is None:
            try:
                ff_proc.communicate(input=b"q", timeout=20)
            except Exception:
                ff_proc.terminate()
        ff_stopped_flag.write_text("STOPPED", encoding="utf-8")
        if ps_proc and ps_proc.poll() is None:
            try:
                ps_proc.wait(timeout=8)
            except Exception:
                ps_proc.terminate()
        log_fh.close()
        prevent_sleep(False)

    if not raw_mp4.exists() or raw_mp4.stat().st_size < 10240:
        tail = ffmpeg_log.read_text(encoding="utf-8", errors="replace")[-1000:] if ffmpeg_log.exists() else ""
        raise RuntimeError(f"Khong tao duoc video tho hop le: {raw_mp4}\n{tail}")

    print(f"[DONE] Da quay xong video tho: {raw_mp4} ({raw_mp4.stat().st_size} bytes)")
    print(f"[DONE] Da luu moc thoi gian: {meta_json}")


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Tự động quay video demo thực nghiệm TSP 1080p")
    parser.add_argument("--out-dir", type=Path, default=root.parent / "demo_build")
    args = parser.parse_args()
    record_desktop(root, args.out_dir.resolve())


if __name__ == "__main__":
    main()
