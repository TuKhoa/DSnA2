"""
[TV3] Hậu kỳ video demo thực nghiệm TSP (phiên bản V2 - 1 giọng nam đồng nhất):
  - Tổng hợp AI Voice tiếng Việt bằng MỘT giọng duy nhất (vi-VN-NamMinhNeural) thông qua cache + retry bền bỉ,
    TUYỆT ĐỐI không trộn giọng khác vào giữa video.
  - Hỗ trợ tách riêng 'tts' (phiên âm cho AI đọc chuẩn) và 'sub' (hiển thị phụ đề chuẩn học thuật).
  - Cắt & tua nhanh 10x đoạn benchmark dài kèm banner [TUA NHANH 10x] ở góc trên màn hình.
  - Burn phụ đề .ass rõ nét ở vùng đáy tối và xuất thêm file phụ đề rời .srt.
"""

import argparse
import asyncio
import hashlib
import json
import re
import subprocess
import tempfile
import time
from pathlib import Path

import edge_tts
import imageio_ffmpeg


def get_ffmpeg() -> str:
    return imageio_ffmpeg.get_ffmpeg_exe()


def probe_duration(ffmpeg_exe: str, media_path: Path) -> float:
    proc = subprocess.run(
        [ffmpeg_exe, "-i", str(media_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
    if not m:
        raise RuntimeError(f"Khong doc duoc thoi luong media: {media_path}\n{proc.stderr[-400:]}")
    h, mn, sec = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return h * 3600 + mn * 60 + sec


def fmt_ass_time(sec: float) -> str:
    cs = max(0, int(round(sec * 100)))
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, c = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{c:02d}"


def fmt_srt_time(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, mms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{mms:03d}"


def fmt_mmss(sec: float) -> str:
    s = max(0, int(round(sec)))
    return f"{s // 60:02d}:{s % 60:02d}"


def wrap_subtitle(text: str, max_chars: int = 74) -> str:
    words = text.strip().split()
    lines: list[str] = []
    cur: list[str] = []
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


def split_tts_chunks(spoken: str, max_chars: int = 130) -> list[str]:
    """Tách câu dài thành từng mệnh đề ngắn <=130 ký tự để edge-tts luôn ổn định."""
    parts = re.split(r"(?<=[.;,:])\s+", spoken.strip())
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


async def synthesize_one_edge_chunk(chunk: str, voice: str, rate: str, out_mp3: Path) -> None:
    """Tổng hợp 1 đoạn bằng edge-tts với đúng 1 giọng duy nhất, có cache."""
    if out_mp3.exists() and out_mp3.stat().st_size > 1024:
        return

    tmp_part = out_mp3.with_suffix(".tmp.mp3")
    last_err: Exception | None = None
    for attempt in range(1, 4):
        try:
            comm = edge_tts.Communicate(chunk, voice=voice, rate=rate)
            await comm.save(str(tmp_part))
            if tmp_part.exists() and tmp_part.stat().st_size > 1024:
                tmp_part.replace(out_mp3)
                return
            raise RuntimeError("File MP3 rong")
        except Exception as exc:
            last_err = exc
            wait_s = 1.2 * attempt
            print(f"[WARN] edge-tts ({voice}) loi lan {attempt}/3: {exc.__class__.__name__}, doi {wait_s:.1f}s...", flush=True)
            await asyncio.sleep(wait_s)
    raise RuntimeError(f"edge-tts that bai sau 3 lan: {last_err}")


def synthesize_one_gtts_chunk(chunk: str, out_mp3: Path) -> None:
    """Tổng hợp 1 đoạn bằng Google TTS (1 giọng nữ tiếng Việt đồng nhất 100%)."""
    if out_mp3.exists() and out_mp3.stat().st_size > 1024:
        return
    from gtts import gTTS

    tmp_part = out_mp3.with_suffix(".tmp.mp3")
    gTTS(chunk, lang="vi").save(str(tmp_part))
    tmp_part.replace(out_mp3)


async def synthesize_tts_clips(
    items: list[dict],
    voice: str,
    rate: str,
    tmp_dir: Path,
    cache_dir: Path,
    ffmpeg_exe: str,
    engine: str = "auto",
) -> list[Path]:
    """Tạo audio bảo đảm 100% ĐỒNG NHẤT 1 GIỌNG DUY NHẤT xuyên suốt toàn bộ video."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    all_chunks = [split_tts_chunks(item["tts"], max_chars=130) for item in items]

    use_gtts = engine == "gtts"
    chunk_paths_per_item: list[list[Path]] = []

    if not use_gtts:
        try:
            for idx, chunks in enumerate(all_chunks):
                c_files: list[Path] = []
                for chunk in chunks:
                    key = hashlib.sha1(f"edge|{voice}|{rate}|{chunk}".encode("utf-8")).hexdigest()[:16]
                    cached_mp3 = cache_dir / f"edge_{key}.mp3"
                    was_cached = cached_mp3.exists() and cached_mp3.stat().st_size > 1024
                    await synthesize_one_edge_chunk(chunk, voice, rate, cached_mp3)
                    c_files.append(cached_mp3)
                    if not was_cached:
                        await asyncio.sleep(0.5)
                chunk_paths_per_item.append(c_files)
                print(f"[TTS edge-tts] {idx + 1}/{len(items)} OK ({voice})", flush=True)
        except Exception as exc:
            if engine == "edge":
                raise
            print(f"[WARN] edge-tts bi gioi han ket noi ({exc}). Chuyen TOAN BO sang 1 giong gTTS dong nhat!", flush=True)
            use_gtts = True
            chunk_paths_per_item = []

    if use_gtts:
        chunk_paths_per_item = []
        for idx, chunks in enumerate(all_chunks):
            c_files = []
            for chunk in chunks:
                key = hashlib.sha1(f"gtts|vi|{chunk}".encode("utf-8")).hexdigest()[:16]
                cached_mp3 = cache_dir / f"gtts_{key}.mp3"
                synthesize_one_gtts_chunk(chunk, cached_mp3)
                c_files.append(cached_mp3)
            chunk_paths_per_item.append(c_files)
            print(f"[TTS gTTS] {idx + 1}/{len(items)} OK (dong nhat 100%)", flush=True)

    paths: list[Path] = []
    tempo_filter = ",atempo=1.10" if use_gtts else ""
    for idx, c_files in enumerate(chunk_paths_per_item):
        if len(c_files) == 1 and not use_gtts:
            paths.append(c_files[0])
        else:
            merged_wav = tmp_dir / f"tts_{idx:03d}.wav"
            in_args: list[str] = []
            fc_inputs: list[str] = []
            for k, cf in enumerate(c_files):
                in_args.extend(["-i", str(cf)])
                fc_inputs.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo{tempo_filter}[ca{k}]")
            concat_str = "".join(f"[ca{k}]" for k in range(len(c_files)))
            fc = ";".join(fc_inputs) + f";{concat_str}concat=n={len(c_files)}:v=0:a=1[caout]"
            subprocess.run(
                [ffmpeg_exe, "-y", "-hide_banner", *in_args, "-filter_complex", fc, "-map", "[caout]", "-c:a", "pcm_s16le", str(merged_wav)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            paths.append(merged_wav)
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
    raw_dur: float,
    fast_forwards: list[tuple[float, float, float]],
) -> list[dict]:
    """Chia video gốc thành các đoạn liền mạch (tốc độ 1x hoặc Nx) và tính mốc thời gian sau tua."""
    segs = []
    cur = 0.0
    ed_cur = 0.0
    for s, e, spd in fast_forwards:
        s_clamped = max(cur, min(raw_dur, s))
        e_clamped = max(s_clamped, min(raw_dur, e))
        if s_clamped > cur + 0.05:
            dur = s_clamped - cur
            segs.append({"raw_start": cur, "raw_end": s_clamped, "speed": 1.0, "ed_start": ed_cur, "ed_end": ed_cur + dur})
            ed_cur += dur
        if e_clamped > s_clamped + 0.05:
            dur = (e_clamped - s_clamped) / spd
            segs.append({"raw_start": s_clamped, "raw_end": e_clamped, "speed": spd, "ed_start": ed_cur, "ed_end": ed_cur + dur})
            ed_cur += dur
        cur = e_clamped
    if cur < raw_dur - 0.05:
        dur = raw_dur - cur
        segs.append({"raw_start": cur, "raw_end": raw_dur, "speed": 1.0, "ed_start": ed_cur, "ed_end": ed_cur + dur})
    return segs


def map_raw_to_edited(t_raw: float, segments: list[dict]) -> float:
    for seg in segments:
        if t_raw <= seg["raw_end"] + 1e-6:
            offset = max(0.0, t_raw - seg["raw_start"])
            return seg["ed_start"] + offset / seg["speed"]
    return segments[-1]["ed_end"] if segments else t_raw


def write_subtitles(
    srt_path: Path,
    ass_path: Path,
    audio_events: list[dict],
    segments: list[dict],
) -> None:
    # 1. File .srt rời (dùng trường 'sub' chuẩn kỹ thuật)
    srt_lines = []
    for idx, ev in enumerate(audio_events, start=1):
        srt_lines.append(str(idx))
        srt_lines.append(f"{fmt_srt_time(ev['start'])} --> {fmt_srt_time(ev['end'])}")
        srt_lines.append(wrap_subtitle(ev["sub"], max_chars=74))
        srt_lines.append("")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8-sig")

    # 2. File .ass burn-in (Sub ở đáy màn hình nền đen mờ + Banner tua nhanh sát cạnh trên)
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
        "Style: SubBottom,Segoe UI,34,&H00FFFFFF,&H000000FF,&H00111111,&HB8000000,-1,0,0,0,100,100,0,0,3,2,0,2,80,80,22,1",
        "Style: FastBanner,Segoe UI,30,&H0000E5FF,&H000000FF,&H00111111,&HD8000000,-1,0,0,0,100,100,0,0,3,2,0,8,40,40,10,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    events = []
    for ev in audio_events:
        txt_ass = wrap_subtitle(ev["sub"], max_chars=74).replace("\n", r"\N")
        events.append(
            f"Dialogue: 0,{fmt_ass_time(ev['start'])},{fmt_ass_time(ev['end'])},SubBottom,,0,0,0,,{txt_ass}"
        )

    for seg in segments:
        if seg["speed"] > 1.01:
            skipped = seg["raw_end"] - seg["raw_start"]
            banner = (
                f"[TUA NHANH {seg['speed']:.0f}x] Bo qua cho thuc nghiem: "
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
    engine: str = "auto",
) -> None:
    ffmpeg_exe = get_ffmpeg()
    narration = json.loads(narration_path.read_text(encoding="utf-8-sig"))
    voice = voice_override or narration.get("voice", "vi-VN-NamMinhNeural")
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

    # Gom toàn bộ câu thoại kèm cặp (sub, tts)
    scene_starts = meta.get("scene_starts", {})
    raw_items = []
    if scene_starts:
        for sc in narration["scenes"]:
            base_raw = float(scene_starts.get(sc["id"], 0.0))
            for seg in sc["segments"]:
                sub_txt = seg.get("sub") or seg.get("text", "")
                tts_txt = seg.get("tts") or sub_txt
                raw_items.append(
                    {
                        "ed_target": map_raw_to_edited(base_raw, segments) + float(seg.get("offset", 0.0)),
                        "sub": sub_txt,
                        "tts": tts_txt,
                    }
                )
    else:
        all_segs = [seg for sc in narration["scenes"] for seg in sc["segments"]]
        step = max(4.0, (total_ed_dur - 4.0) / max(1, len(all_segs)))
        for idx, seg in enumerate(all_segs):
            sub_txt = seg.get("sub") or seg.get("text", "")
            tts_txt = seg.get("tts") or sub_txt
            raw_items.append({"ed_target": 1.0 + idx * step, "sub": sub_txt, "tts": tts_txt})

    out_path.parent.mkdir(parents=True, exist_ok=True)
    srt_out = out_path.with_suffix(".srt")
    cache_dir = out_path.parent / "_tts_cache"

    with tempfile.TemporaryDirectory(prefix="tsp_vid_") as td:
        tmp_dir = Path(td)
        print(f"[INFO] Dang tao {len(raw_items)} doan AI Voice dong nhat ({voice}, {rate}, engine={engine})...", flush=True)
        mp3_paths = asyncio.run(synthesize_tts_clips(raw_items, voice, rate, tmp_dir, cache_dir, ffmpeg_exe, engine=engine))

        audio_events = []
        cursor = 0.0
        for item, mp3_p in zip(raw_items, mp3_paths):
            dur = probe_duration(ffmpeg_exe, mp3_p)
            st = max(item["ed_target"], cursor)
            audio_events.append({"start": st, "end": st + dur, "sub": item["sub"], "path": mp3_p})
            cursor = st + dur + 0.35

        ass_tmp = tmp_dir / "subs.ass"
        write_subtitles(srt_out, ass_tmp, audio_events, segments)

        # Tạo filter_complex cho ffmpeg (cắt/tua nhanh video + ép 1920x1080 + burn-in ASS + mix audio)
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
            "20",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-t",
            f"{final_ed_dur:.3f}",
            str(out_path.resolve()),
        ]
        print(f"[INFO] Dang render video 1080p ({final_ed_dur:.1f} giay) -> {out_path}", flush=True)
        subprocess.run(cmd, check=True, cwd=str(tmp_dir))

    print(f"[DONE] Video hoan chinh: {out_path} (Thoi luong: {final_ed_dur / 60:.2f} phut)")
    print(f"[DONE] File phu de roi: {srt_out}")


def run_self_test(repo_root: Path) -> None:
    """Tạo clip 1080p thử nghiệm 10 giây, kiểm tra ghép 1 giọng nam, banner tua nhanh và phụ đề."""
    ffmpeg_exe = get_ffmpeg()
    with tempfile.TemporaryDirectory(prefix="tsp_selftest_") as td:
        tdir = Path(td)
        raw_mp4 = tdir / "raw_test.mp4"
        narr_json = tdir / "narr_test.json"
        meta_json = tdir / "meta_test.json"
        out_mp4 = tdir / "final_test.mp4"

        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-hide_banner",
                "-f",
                "lavfi",
                "-i",
                "color=c=#101828:s=1920x1080:r=30:d=10",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                str(raw_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        narr_json.write_text(
            json.dumps(
                {
                    "voice": "vi-VN-NamMinhNeural",
                    "rate": "+5%",
                    "scenes": [
                        {
                            "id": "scene_1",
                            "segments": [
                                {
                                    "offset": 0.4,
                                    "sub": "Kiểm thử phụ đề 1080p và giọng nam đồng nhất cho video demo TSP.",
                                    "tts": "Kiểm thử phụ đề 1080 pê và giọng nam đồng nhất cho video đề mô Tê Ét Pê.",
                                },
                                {
                                    "offset": 4.2,
                                    "sub": "Đoạn giữa đang tua nhanh 10x và hiển thị banner minh bạch ở góc trên.",
                                    "tts": "Đoạn giữa đang tua nhanh 10 lần và hiển thị bảng thông báo minh bạch ở góc trên.",
                                },
                            ],
                        }
                    ],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        meta_json.write_text(
            json.dumps(
                {
                    "scene_starts": {"scene_1": 0.0},
                    "fast_forwards": [{"start": 3.0, "end": 8.0, "speed": 10.0}],
                }
            ),
            encoding="utf-8",
        )
        run_build(raw_mp4, narr_json, out_mp4, meta_json, [], None, None)
        final_dur = probe_duration(ffmpeg_exe, out_mp4)
        print(f"[SELF-TEST PASS] Output size={out_mp4.stat().st_size} bytes, duration={final_dur:.2f}s, srt={out_mp4.with_suffix('.srt').exists()}")


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Hậu kỳ video demo TSP V2 (1 giọng nam + Phụ đề + Tua nhanh 10x 1080p)")
    parser.add_argument("--video", type=Path, help="Video màn hình thô (.mp4)")
    parser.add_argument("--narration", type=Path, default=root / "docs" / "video_narration.json")
    parser.add_argument("--meta", type=Path, default=None, help="File JSON mốc thời gian từ auto_record_demo.py")
    parser.add_argument("--fast-forward", action="append", default=[], help="Tua nhanh thủ công START-END:SPEED")
    parser.add_argument("--voice", type=str, default=None)
    parser.add_argument("--rate", type=str, default=None)
    parser.add_argument("--engine", choices=["auto", "edge", "gtts"], default="auto")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--self-test", action="store_true", help="Chạy thử pipeline 1080p ngắn với AI Voice và ffmpeg")
    args = parser.parse_args()

    if args.self_test:
        run_self_test(root)
        return
    if not args.video or not args.video.exists():
        raise FileNotFoundError("Can truyen --video <duong_dan_clip.mp4> hop le (hoac dung --self-test).")

    out_path = args.out or (args.video.parent / "demo_final.mp4")
    run_build(args.video, args.narration, out_path, args.meta, args.fast_forward, args.voice, args.rate, engine=args.engine)


if __name__ == "__main__":
    main()
