#!/usr/bin/env python3
"""TTS 4-tier fallback: edge-tts -> gTTS -> Piper TTS -> silent + subtitle."""
import asyncio
import os
import shutil
import subprocess
import tempfile

PIPER_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/id/id_ID/news_tts/medium"
PIPER_FILES = [
    "id_ID-news_tts-medium.onnx",
    "id_ID-news_tts-medium.onnx.json",
]


def _log(msg: str) -> None:
    print(f"[TTS] {msg}", flush=True)


def _try_edge_tts(text: str, out_mp3: str, voice: str) -> bool:
    try:
        import edge_tts
        async def _run():
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(out_mp3)
        asyncio.run(_run())
        if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 0:
            _log(f"edge-tts OK ({voice})")
            return True
    except Exception as e:
        _log(f"edge-tts gagal: {e}")
    return False


def _try_gtts(text: str, out_mp3: str) -> bool:
    try:
        from gtts import gTTS
        gTTS(text=text, lang="id").save(out_mp3)
        if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 0:
            _log("gTTS OK")
            return True
    except Exception as e:
        _log(f"gTTS gagal: {e}")
    return False


def _ensure_piper_model(tmpdir: str) -> dict:
    paths = {}
    for name in PIPER_FILES:
        dest = os.path.join(tmpdir, name)
        if not os.path.exists(dest):
            url = f"{PIPER_BASE}/{name}"
            _log(f"Unduh model Piper: {url}")
            subprocess.run(["curl", "-L", "-s", "-o", dest, url], check=True)
        paths[name] = dest
    return paths


def _try_piper(text: str, out_mp3: str) -> bool:
    try:
        piper = shutil.which("piper") or shutil.which("piper-tts")
        if not piper:
            _log("Piper tidak ditemukan di PATH")
            return False
        tmpdir = os.path.join(tempfile.gettempdir(), "piper")
        os.makedirs(tmpdir, exist_ok=True)
        paths = _ensure_piper_model(tmpdir)
        model = paths[PIPER_FILES[0]]
        config = paths[PIPER_FILES[1]]
        wav = os.path.join(tempfile.gettempdir(), f"piper_{os.getpid()}.wav")
        proc = subprocess.run(
            [piper, "--model", model, "--config", config, "--output_file", wav],
            input=text.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if proc.returncode != 0 or not os.path.exists(wav):
            _log(f"Piper gagal: {proc.stderr.decode(errors='ignore')[:200]}")
            return False
        subprocess.run(
            ["ffmpeg", "-y", "-i", wav, "-q:a", "4", out_mp3],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        try:
            os.remove(wav)
        except OSError:
            pass
        _log("Piper OK")
        return True
    except Exception as e:
        _log(f"Piper error: {e}")
    return False


def _try_silent(out_mp3: str, duration: float) -> bool:
    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "lavfi",
                "-i", "anullsrc=r=44100:cl=mono",
                "-t", f"{duration:.2f}",
                "-q:a", "9", out_mp3,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        _log(f"Silent fallback OK ({duration:.2f}s)")
        return True
    except Exception as e:
        _log(f"Silent fallback gagal: {e}")
    return False


def generate_vo(
    text: str,
    out_path: str,
    voice: str = "id-ID-GadisNeural",
    fallback_duration: float = 5.0,
) -> str:
    """Buat audio VO dengan 4 tingkat fallback. Return engine yang dipakai."""
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    if _try_edge_tts(text, out_path, voice):
        return "edge-tts"
    if _try_gtts(text, out_path):
        return "gTTS"
    if _try_piper(text, out_path):
        return "piper"
    _try_silent(out_path, fallback_duration)
    return "silent"


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Cara pakai: python tts_fallback.py 'teks VO' output.mp3")
        sys.exit(1)
    engine = generate_vo(sys.argv[1], sys.argv[2])
    print(f"Engine terpakai: {engine}")
