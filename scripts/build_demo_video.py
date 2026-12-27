"""
[TV3] Script hậu kỳ tự động ghép AI Voice (edge-tts), burn-in phụ đề tiếng Việt (.srt/.ass)
và tua nhanh đoạn chờ benchmark (kèm banner ghi rõ khoảng thời gian bỏ qua) vào clip quay 1080p.

Cách dùng thông thường (sau khi chạy auto_record_demo.py):
  python scripts/build_demo_video.py --video ../demo_build/demo_raw.mp4 --meta ../demo_build/demo_raw_meta.json --out ../demo_build/demo_final.mp4

Hoặc dùng thủ công với clip Snipping Tool:
  python scripts/build_demo_video.py --video raw.mp4 --fast-forward 160-820:10 --out demo_final.mp4

Kiểm thử pipeline offline (tạo clip test 8 giây 1080p có TTS + phụ đề + banner tua nhanh):
  python scripts/build_demo_video.py --self-test
"""

import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import edge_tts
import imageio_ffmpeg


def get_ffmpeg() -> str:
    return imageio_ffmpeg.get_ffmpeg_exe()


def probe_duration(ffmpeg_exe: str, media_path: Path) -> float:
    """Đọc tổng thời lượng file âm thanh/video (giây) từ log stderr của ffmpeg."""
    proc = subprocess.run(
        [ffmpeg_exe, "-hide_banner", "-i", str(media_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
    if not m:
        raise RuntimeError(f"Khong doc duoc thoi luong tu {media_path}:\n{proc.stderr}")
    h, mn, sec = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return h * 3600.0 + mn * 60.0 + sec


def fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    ms = ms_total % 1000
    s_total = ms_total // 1000
    s = s_total % 60
    mn = (s_total // 60) % 60
    h = s_total // 3600
    return f"{h:02d}:{mn:02d}:{s:02d},{ms:03d}"


def fmt_ass_time(seconds: float) -> str:
    cs_total = max(0, int(round(seconds * 100)))
    cs = cs_total % 100
    s_total = cs_total // 100
    s = s_total % 60
    mn = (s_total // 60) % 60
    h = s_total // 3600
    return f"{h}:{mn:02d}:{s:02d}.{cs:02d}"


def fmt_mmss(seconds: float) -> str:
    s_total = max(0, int(round(seconds)))
    return f"{s_total // 60:02d}:{s_total % 60:02d}"


def wrap_subtitle(text: str, max_chars: int = 72) -> str:
    words = text.strip().split()
    lines = []
    cur = []
    cur_len = 0
    for w in words:
        add_len = len(w) + (1 if cur else 0)
        if cur and cur_len + add_len > max_chars:
            lines.append(" ".join(cur))
            cur = [w]
            cur_len = len(w)
        else:
            cur.append(w)
            cur_len += add_len
    if cur:
        lines.append(" ".join(cur))
    return "\n".join(lines)


def split_tts_chunks(text: str, max_chars: int = 135) -> list[str]:
    spoken = (
        text.replace("C++17", "C cộng cộng 17")
        .replace("MST 2-Approximation", "M S T hai xấp xỉ")
        .replace("TSP_Project.sln", "T S P Project")
        .replace("raw_results.csv", "raw results C S V")
        .replace("summary.csv", "summary C S V")
    )
    parts = re.split(r"(?<=[.;,])\s+", spoken.strip())
    chunks: list[str] = []
    cur = ""
    for part in parts:
        if not part:
            continue
        cand = f"{cur} {part}".strip() if cur else part
        if cur and len(cand) > max_chars:
            chunks.append(cur)
            cur = part
        else:
            cur = cand
    if cur:
        chunks.append(cur)
    return chunks or [spoken]


async def synthesize_tts_clips(
    items: list[dict],
    voice: str,
    rate: str,
    tmp_dir: Path,
    ffmpeg_exe: str,
) -> list[Path]:
    paths: list[Path] = []
    for idx, item in enumerate(items):
        chunks = split_tts_chunks(item["text"], max_chars=135)
        chunk_files: list[Path] = []
        for c_idx, chunk in enumerate(chunks):
            c_mp3 = tmp_dir / f"tts_{idx:03d}_{c_idx:02d}.mp3"
            ok = False
            for attempt in range(1, 4):
                try:
                    comm = edge_tts.Communicate(chunk, voice=voice, rate=rate)
                    await comm.save(str(c_mp3))
                    ok = True
                    break
                except Exception as exc:
                    wait_s = 1.2 * attempt
                    print(f"[WARN] TTS {idx + 1}.{c_idx + 1} loi lan {attempt}: {exc.__class__.__name__}, thu lai...")
                    await asyncio.sleep(wait_s)
            if not ok:
                from gtts import gTTS

                print(f"[WARN] Chuyen sang gTTS du phong cho doan {idx + 1}.{c_idx + 1}")
                gTTS(chunk, lang="vi").save(str(c_mp3))
            chunk_files.append(c_mp3)
            await asyncio.sleep(0.25)

        if len(chunk_files) == 1:
            paths.append(chunk_files[0])
        else:
            merged_wav = tmp_dir / f"tts_{idx:03d}.wav"
            in_args: list[str] = []
            fc_inputs: list[str] = []
            for k, cf in enumerate(chunk_files):
                in_args.extend(["-i", str(cf)])
                fc_inputs.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo[ca{k}]")
            concat_str = "".join(f"[ca{k}]" for k in range(len(chunk_files)))
            fc = ";".join(fc_inputs) + f";{concat_str}concat=n={len(chunk_files)}:v=0:a=1[caout]"
            subprocess.run(
                [ffmpeg_exe, "-y", "-hide_banner", *in_args, "-filter_complex", fc, "-map", "[caout]", "-c:a", "pcm_s16le", str(merged_wav)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            paths.append(merged_wav)
        print(f"[TTS] {idx + 1}/{len(items)} OK ({len(chunks)} phan)")
    return paths


def parse_fast_forward_args(specs: list[str]) -> list[tuple[float, float, float]]:
    out = []
    for sp in specs:
        m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?):(\d+(?:\.\d+)?)\s*", sp)
        if not m:
            raise ValueError(f"Sai dinh dang --fast-forward '{sp}'. Vi du dung: 180-780:10")
        s, e, spd = float(m.group(1)), float(m.group(2)), float(m.group(3))
        if e <= s or spd <= 1.0:
            raise ValueError(f"Tham so --fast-forward khong hop le: {sp}")
        out.append((s, e, spd))
    return sorted(out)


def build_timeline_segments(
    raw_duration: float, fast_forwards: list[tuple[float, float, float]]
) -> list[dict]:
    """Chia trục thời gian video gốc thành các đoạn bình thường (1x) và tua nhanh (speed x)."""
    segments = []
    cur_raw = 0.0
    cur_ed = 0.0
    for s, e, spd in fast_forwards:
        s_clamped = max(cur_raw, min(s, raw_duration))
        e_clamped = max(s_clamped, min(e, raw_duration))
        if s_clamped > cur_raw + 0.05:
            dur = s_clamped - cur_raw
            segments.append(
                {
                    "raw_start": cur_raw,
                    "raw_end": s_clamped,
                    "ed_start": cur_ed,
                    "ed_end": cur_ed + dur,
                    "speed": 1.0,
                }
            )
            cur_ed += dur
        if e_clamped > s_clamped + 0.1:
            ed_dur = (e_clamped - s_clamped) / spd
            segments.append(
                {
                    "raw_start": s_clamped,
                    "raw_end": e_clamped,
                    "ed_start": cur_ed,
                    "ed_end": cur_ed + ed_dur,
                    "speed": spd,
                }
            )
            cur_ed += ed_dur
        cur_raw = e_clamped

    if raw_duration > cur_raw + 0.05:
        dur = raw_duration - cur_raw
        segments.append(
            {
                "raw_start": cur_raw,
                "raw_end": raw_duration,
                "ed_start": cur_ed,
                "ed_end": cur_ed + dur,
                "speed": 1.0,
            }
        )
    return segments


def map_raw_to_edited(t_raw: float, segments: list[dict]) -> float:
    if not segments:
        return t_raw
    for seg in segments:
        if seg["raw_start"] <= t_raw <= seg["raw_end"]:
            return seg["ed_start"] + (t_raw - seg["raw_start"]) / seg["speed"]
    return segments[-1]["ed_end"]


def write_subtitles(
    srt_path: Path,
    ass_path: Path,
    audio_events: list[dict],
    segments: list[dict],
) -> None:
    # 1. File .srt rời
    srt_lines = []
    for idx, ev in enumerate(audio_events, start=1):
        srt_lines.append(str(idx))
        srt_lines.append(f"{fmt_srt_time(ev['start'])} --> {fmt_srt_time(ev['end'])}")
        srt_lines.append(wrap_subtitle(ev["text"], max_chars=74))
        srt_lines.append("")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8-sig")

    # 2. File .ass burn-in (Sub dưới đáy nền mờ + Banner tua nhanh góc trên)
    ass_header = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1920",
        "PlayResY: 1080",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: SubBottom,Segoe UI,36,&H00FFFFFF,&H000000FF,&H00111111,&H99000000,-1,0,0,0,100,100,0,0,3,2,0,2,80,80,36,1",
        "Style: FastBanner,Segoe UI,34,&H0000E5FF,&H000000FF,&H00111111,&HC0000000,-1,0,0,0,100,100,0,0,3,2,0,8,40,40,26,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    events = []
    for ev in audio_events:
        txt_ass = wrap_subtitle(ev["text"], max_chars=72).replace("\n", r"\N")
        events.append(
            f"Dialogue: 0,{fmt_ass_time(ev['start'])},{fmt_ass_time(ev['end'])},SubBottom,,0,0,0,,{txt_ass}"
        )

    for seg in segments:
        if seg["speed"] > 1.01:
            skipped = seg["raw_end"] - seg["raw_start"]
            banner = (
                f"[TUA NHANH {seg['speed']:.0f}x] Bo qua thoi gian cho thuc nghiem: "
                f"{fmt_mmss(seg['raw_start'])} -> {fmt_mmss(seg['raw_end'])} "
                f"(~{skipped / 60:.1f} phut) — Giu nguyen log & ket qua"
            )
            events.append(
                f"Dialogue: 1,{fmt_ass_time(seg['ed_start'])},{fmt_ass_time(seg['ed_end'])},FastBanner,,0,0,0,,{banner}"
            )

    ass_path.write_text("\n".join(ass_header + events), encoding="utf-8-sig")


def run_build(
    video_path: Path,
    narration_path: Path,
    out_path: Path,
    meta_path: Path | None,
    manual_ff: list[str],
    voice_override: str | None,
    rate_override: str | None,
) -> None:
    ffmpeg_exe = get_ffmpeg()
    narration = json.loads(narration_path.read_text(encoding="utf-8-sig"))
    voice = voice_override or narration.get("voice", "vi-VN-HoaiMyNeural")
    rate = rate_override or narration.get("rate", "+5%")
    meta = json.loads(meta_path.read_text(encoding="utf-8-sig")) if (meta_path and meta_path.exists()) else {}

    raw_dur = probe_duration(ffmpeg_exe, video_path)
    fast_forwards = parse_fast_forward_args(manual_ff)
    if not fast_forwards and "fast_forwards" in meta:
        fast_forwards = sorted(
            (float(x["start"]), float(x["end"]), float(x["speed"])) for x in meta["fast_forwards"]
        )
    segments = build_timeline_segments(raw_dur, fast_forwards)
    total_ed_dur = segments[-1]["ed_end"] if segments else raw_dur

    # Gom toàn bộ câu thoại kèm mốc thời gian khởi phát trên timeline gốc
    scene_starts = meta.get("scene_starts", {})
    raw_items = []
    if scene_starts:
        for sc in narration["scenes"]:
            base_raw = float(scene_starts.get(sc["id"], 0.0))
            for seg in sc["segments"]:
                raw_items.append(
                    {
                        "ed_target": map_raw_to_edited(base_raw, segments) + float(seg.get("offset", 0.0)),
                        "text": seg["text"],
                    }
                )
    else:
        # Chế độ chia đều khi không có meta JSON từ auto_record_demo.py
        all_segs = [seg for sc in narration["scenes"] for seg in sc["segments"]]
        step = max(4.0, (total_ed_dur - 4.0) / max(1, len(all_segs)))
        for idx, seg in enumerate(all_segs):
            raw_items.append({"ed_target": 1.0 + idx * step, "text": seg["text"]})

    out_path.parent.mkdir(parents=True, exist_ok=True)
    srt_out = out_path.with_suffix(".srt")

    with tempfile.TemporaryDirectory(prefix="tsp_vid_") as td:
        tmp_dir = Path(td)
        print(f"[INFO] Dang tao {len(raw_items)} doan AI Voice ({voice}, {rate})...")
        mp3_paths = asyncio.run(synthesize_tts_clips(raw_items, voice, rate, tmp_dir, ffmpeg_exe))

        audio_events = []
        cursor = 0.0
        for item, mp3_p in zip(raw_items, mp3_paths):
            dur = probe_duration(ffmpeg_exe, mp3_p)
            st = max(item["ed_target"], cursor)
            audio_events.append({"start": st, "end": st + dur, "text": item["text"], "path": mp3_p})
            cursor = st + dur + 0.35

        ass_tmp = tmp_dir / "subs.ass"
        write_subtitles(srt_out, ass_tmp, audio_events, segments)

        # Tạo filter_complex cho ffmpeg (cắt/tua nhanh video + ép >=1920x1080 + burn-in ASS + mix audio)
        inputs = ["-i", str(video_path.resolve())]
        for ev in audio_events:
            inputs.extend(["-i", str(ev["path"].resolve())])

        fc_parts = []
        concat_labels = []
        for idx, seg in enumerate(segments):
            lbl = f"vseg{idx}"
            speed_expr = f"/{seg['speed']:.6f}" if seg["speed"] != 1.0 else ""
            fc_parts.append(
                f"[0:v]trim=start={seg['raw_start']:.3f}:end={seg['raw_end']:.3f},"
                f"setpts=(PTS-STARTPTS){speed_expr}[{lbl}]"
            )
            concat_labels.append(f"[{lbl}]")

        final_ed_dur = max(total_ed_dur, (audio_events[-1]["end"] + 1.0) if audio_events else total_ed_dur)
        pad_tail = max(0.0, final_ed_dur - total_ed_dur)
        tail_filter = f",tpad=stop_mode=clone:stop_duration={pad_tail:.3f}" if pad_tail > 0.2 else ""

        fc_parts.append(
            f"{''.join(concat_labels)}concat=n={len(concat_labels)}:v=1:a=0{tail_filter},"
            f"scale=1920:1080:force_original_aspect_ratio=decrease,"
            f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,ass=subs.ass[vout]"
        )

        audio_labels = []
        for idx, ev in enumerate(audio_events):
            delay_ms = max(0, int(round(ev["start"] * 1000)))
            albl = f"a{idx}"
            fc_parts.append(
                f"[{idx + 1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={delay_ms}|{delay_ms}[{albl}]"
            )
            audio_labels.append(f"[{albl}]")

        if audio_labels:
            fc_parts.append(
                f"{''.join(audio_labels)}amix=inputs={len(audio_labels)}:duration=longest:normalize=0,"
                f"apad=whole_dur={final_ed_dur:.3f}[aout]"
            )
        else:
            fc_parts.append(f"anullsrc=r=48000:cl=stereo:d={final_ed_dur:.3f}[aout]")

        cmd = [
            ffmpeg_exe,
            "-y",
            "-hide_banner",
            *inputs,
            "-filter_complex",
            ";".join(fc_parts),
            "-map",
            "[vout]",
            "-map",
            "[aout]",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(out_path.resolve()),
        ]
        print(f"[INFO] Dang render video 1080p ({final_ed_dur:.1f} giay) -> {out_path}")
        proc = subprocess.run(cmd, cwd=str(tmp_dir), capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            raise RuntimeError(f"ffmpeg render that bai:\n{proc.stderr[-1500:]}")

    print(f"[DONE] Video hoan chinh: {out_path} (Thoi luong: {final_ed_dur / 60:.2f} phut)")
    print(f"[DONE] File phu de roi: {srt_out}")


def run_self_test(root: Path) -> None:
    """Tạo video test 1080p 8 giây có 2 câu edge-tts + phụ đề + banner tua nhanh để kiểm tra hệ thống."""
    ffmpeg_exe = get_ffmpeg()
    with tempfile.TemporaryDirectory(prefix="tsp_selftest_") as td:
        tmp_dir = Path(td)
        raw_mp4 = tmp_dir / "raw_test.mp4"
        narr_json = tmp_dir / "narr_test.json"
        meta_json = tmp_dir / "meta_test.json"
        out_mp4 = tmp_dir / "final_test.mp4"

        subprocess.run(
            [
                ffmpeg_exe, "-y", "-hide_banner",
                "-f", "lavfi", "-i", "color=c=#1e293b:s=1920x1080:r=30:d=10",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(raw_mp4),
            ],
            check=True,
            capture_output=True,
        )
        narr_json.write_text(
            json.dumps(
                {
                    "voice": "vi-VN-HoaiMyNeural",
                    "rate": "+5%",
                    "scenes": [
                        {
                            "id": "s1",
                            "segments": [
                                {"offset": 0.2, "text": "Kiểm thử hệ thống lồng tiếng tiếng Việt và phụ đề 1080p."},
                                {"offset": 4.2, "text": "Kiểm thử đoạn tua nhanh kèm bảng thông báo trên màn hình."},
                            ],
                        }
                    ],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        meta_json.write_text(
            json.dumps({"scene_starts": {"s1": 0.0}, "fast_forwards": [{"start": 3.0, "end": 8.0, "speed": 2.0}]}),
            encoding="utf-8",
        )

        run_build(raw_mp4, narr_json, out_mp4, meta_json, [], None, None)
        final_dur = probe_duration(ffmpeg_exe, out_mp4)
        print(f"[SELF-TEST PASS] Output size={out_mp4.stat().st_size} bytes, duration={final_dur:.2f}s, srt={out_mp4.with_suffix('.srt').exists()}")


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Hậu kỳ video demo TSP (AI Voice + Phụ đề + Tua nhanh 1080p)")
    parser.add_argument("--video", type=Path, help="Video màn hình thô (.mp4)")
    parser.add_argument("--narration", type=Path, default=root / "docs" / "video_narration.json")
    parser.add_argument("--meta", type=Path, default=None, help="File JSON mốc thời gian từ auto_record_demo.py")
    parser.add_argument("--fast-forward", action="append", default=[], help="Tua nhanh thủ công START-END:SPEED")
    parser.add_argument("--voice", type=str, default=None)
    parser.add_argument("--rate", type=str, default=None)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--self-test", action="store_true", help="Chạy thử pipeline 1080p ngắn với edge-tts và ffmpeg")
    args = parser.parse_args()

    if args.self_test:
        run_self_test(root)
        return
    if not args.video or not args.video.exists():
        raise FileNotFoundError("Can truyen --video <duong_dan_clip.mp4> hop le (hoac dung --self-test).")

    out_path = args.out or (args.video.parent / "demo_final.mp4")
    run_build(args.video, args.narration, out_path, args.meta, args.fast_forward, args.voice, args.rate)


if __name__ == "__main__":
    main()
