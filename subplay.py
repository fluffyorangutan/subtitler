#!/usr/bin/env python3
"""subplay · find subtitles for a video, sync them to the audio, open IINA."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SUBLIMINAL = ROOT / ".venv" / "bin" / "subliminal"
FFSUBSYNC = ROOT / ".venv" / "bin" / "ffsubsync"
FFMPEG_DIR = ROOT / "vendor" / "bin"
FFMPEG = FFMPEG_DIR / "ffmpeg"
IINA = Path("/Applications/IINA.app/Contents/MacOS/iina-cli")
VERSION_FILE = ROOT / "VERSION"
LOG = Path.home() / "Library" / "Logs" / "subplay.log"
FALLBACK_DIR = Path.home() / "Library" / "Application Support" / "subplay" / "subs"

VIDEO_EXT = {
    ".mkv", ".mp4", ".m4v", ".avi", ".mov", ".webm", ".ts", ".m2ts",
    ".wmv", ".flv", ".mpg", ".mpeg", ".ogv", ".divx", ".vob", ".3gp",
}

NOTIFY = False
VERBOSE = False
RESULT = {"status": "none", "subtitle": "", "track": 0}


# ---------- talk to the human ----------

def log(line):
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a") as fh:
            fh.write("%s  %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), line))
    except OSError:
        pass


QUIET = False


def say(line, note=None):
    if not QUIET:
        print(line, flush=True)
    log(line)
    if NOTIFY and note:
        notify(note)


def notify(text, title="subplay"):
    text = text.replace('"', "'")
    script = 'display notification "%s" with title "%s"' % (text, title)
    subprocess.run(["osascript", "-e", script], capture_output=True)


def die(line):
    say("stop · " + line, note="stop")
    sys.exit(1)


def version():
    """The release stamp. One source: the VERSION file at the root."""
    try:
        return VERSION_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


# ---------- helpers ----------

def child_env():
    env = os.environ.copy()
    env["PATH"] = str(FFMPEG_DIR) + os.pathsep + env.get("PATH", "")
    return env


def run(cmd, **kw):
    if VERBOSE:
        print("  $ " + " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(
        [str(c) for c in cmd], env=child_env(), capture_output=True, text=True, **kw
    )


def probe(video):
    """Read the file header. Return (duration_seconds, subtitle_tracks)."""
    if not FFMPEG.exists():
        return 0.0, []
    out = run([FFMPEG, "-hide_banner", "-i", video]).stderr
    duration = 0.0
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.?\d*)", out)
    if m:
        duration = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    tracks = []
    current = None
    for raw in out.splitlines():
        line = raw.strip()
        m = re.match(r"Stream #(\d+:\d+)(?:\[[^\]]*\])?(?:\(([a-z]{2,3})\))?: Subtitle: (\w+)", line)
        if m:
            current = {"id": m.group(1), "lang": m.group(2) or "", "codec": m.group(3), "title": ""}
            tracks.append(current)
            continue
        if current is not None and line.lower().startswith("title"):
            current["title"] = line.split(":", 1)[-1].strip()
        if line.startswith("Stream #") and current is not None:
            current = None
    return duration, tracks


def srt_span(path):
    """Return (first_start, last_end) in seconds for an srt file."""
    def secs(t):
        h, m, rest = t.split(":")
        s, ms = rest.replace(".", ",").split(",")
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0

    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    stamps = re.findall(r"(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)", text)
    if not stamps:
        return None
    return secs(stamps[0][0]), max(secs(b) for _, b in stamps)


def lang_match(track_lang, want):
    """Loose match between an ffmpeg 3 letter code and a 2 letter wanted code."""
    table = {
        "en": {"en", "eng"}, "es": {"es", "spa"}, "fr": {"fr", "fre", "fra"},
        "de": {"de", "ger", "deu"}, "it": {"it", "ita"}, "pt": {"pt", "por"},
        "hi": {"hi", "hin"}, "ta": {"ta", "tam"}, "ml": {"ml", "mal"},
        "kn": {"kn", "kan"}, "te": {"te", "tel"}, "ja": {"ja", "jpn"},
        "ko": {"ko", "kor"}, "zh": {"zh", "chi", "zho"}, "ru": {"ru", "rus"},
        "nl": {"nl", "dut", "nld"}, "sv": {"sv", "swe"}, "da": {"da", "dan"},
        "no": {"no", "nor"}, "fi": {"fi", "fin"}, "pl": {"pl", "pol"},
        "tr": {"tr", "tur"}, "ar": {"ar", "ara"},
    }
    return track_lang.lower() in table.get(want, {want})


def sub_dir_for(video):
    """Next to the video if we can write there, else a folder in Application Support."""
    if os.access(video.parent, os.W_OK):
        return video.parent
    FALLBACK_DIR.mkdir(parents=True, exist_ok=True)
    return FALLBACK_DIR


# ---------- how it looks ----------

STYLE_FILE = ROOT / "style.conf"

STYLE_MAP = {
    "font": "sub-font",
    "size": "sub-font-size",
    "color": "sub-color",
    "outline": "sub-border-color",
    "outline-size": "sub-border-size",
    "shadow": "sub-shadow-offset",
    "position": "sub-pos",
}


def style_props():
    """Read style.conf and turn it into mpv property names and values."""
    props = {}
    if not STYLE_FILE.exists():
        return props
    props["sub-ass-override"] = "force"
    for raw in STYLE_FILE.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = [x.strip() for x in line.split("=", 1)]
        key = key.lower()
        if not value:
            continue
        if key in STYLE_MAP:
            props[STYLE_MAP[key]] = value
        elif key == "bold":
            props["sub-bold"] = "yes" if value.lower() in ("yes", "true", "on", "1") else "no"
        elif key == "background":
            props["sub-back-color"] = "#00000000" if value.lower() in ("off", "no", "none") else value
    return props


def style_flags():
    """Read style.conf and turn it into IINA options."""
    if not STYLE_FILE.exists():
        return []
    flags = ["--mpv-sub-ass-override=force"]
    for raw in STYLE_FILE.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = [x.strip() for x in line.split("=", 1)]
        key = key.lower()
        if not value:
            continue
        if key in STYLE_MAP:
            flags.append("--mpv-%s=%s" % (STYLE_MAP[key], value))
        elif key == "bold":
            flags.append("--mpv-sub-bold=%s" % ("yes" if value.lower() in ("yes", "true", "on", "1") else "no"))
        elif key == "background":
            if value.lower() in ("off", "no", "none"):
                flags.append("--mpv-sub-back-color=#00000000")
            else:
                flags.append("--mpv-sub-back-color=%s" % value)
    return flags


# ---------- the three steps ----------

def find_subtitle(video, lang, out_dir):
    """Download the best subtitle into out_dir. Return the file or None."""
    cmd = [
        SUBLIMINAL, "download", "-l", lang, "-f",
        "-e", "utf-8", "-F", "srt", "-d", out_dir, video,
    ]
    res = run(cmd)
    if VERBOSE and res.stderr:
        print(res.stderr.strip(), flush=True)
    hits = sorted(Path(out_dir).glob("*.srt"))
    return hits[0] if hits else None


def fits_video(srt_out, duration):
    """A synced file must sit inside the film. This catches a bad stretch."""
    span = srt_span(srt_out)
    if span is None:
        return False
    first, last = span
    if duration <= 0:
        return True
    return first >= -2.0 and last <= duration + 15.0


def sync_once(video, srt_in, srt_out, extra):
    cmd = [FFSUBSYNC, video, "-i", srt_in, "-o", srt_out,
           "--max-offset-seconds", "120"] + extra
    res = run(cmd)
    text = (res.stdout or "") + (res.stderr or "")
    if VERBOSE:
        print(text.strip(), flush=True)
    offset = ""
    m = re.search(r"offset seconds:\s*(-?[\d.]+)", text)
    if m:
        offset = m.group(1)
    ok = res.returncode == 0 and Path(srt_out).exists() and Path(srt_out).stat().st_size > 0
    return ok, offset


def sync_subtitle(video, srt_in, srt_out, duration):
    """Align the subtitle to the audio. Try the safe way first. Return (ok, offset)."""
    tries = [
        ("plain shift", ["--no-fix-framerate"]),
        ("shift and stretch", []),
        ("second listener", ["--vad", "auditok", "--no-fix-framerate"]),
    ]
    for name, extra in tries:
        ok, offset = sync_once(video, srt_in, srt_out, extra)
        if ok and fits_video(srt_out, duration):
            return True, offset
        if ok:
            say("sync · the %s result ran past the end of the film, trying again" % name)
    return False, ""


def play(video, srt, lang="en", inside=0, pick=0):
    """Open IINA. srt is an external file. inside is how many subtitle tracks the
    file holds. pick is which of those tracks to show when there is no srt.

    mpv numbers the tracks inside the file first, then the external ones. So the
    file we add is always number inside + 1. We say that number out loud, because
    a track marked default inside the video wins otherwise."""
    if not IINA.exists():
        die("IINA is not in /Applications. Install IINA, then run this again.")
    cmd = [IINA]
    if srt:
        cmd.append("--mpv-sub-auto=no")
        cmd.append("--mpv-sub-file=%s" % srt)
        cmd.append("--mpv-sid=%d" % (inside + 1))
        cmd.append("--mpv-slang=%s" % lang)
    elif pick:
        cmd.append("--mpv-sid=%d" % pick)
    cmd += style_flags()
    cmd += ["--no-stdin", str(video)]
    subprocess.Popen([str(c) for c in cmd], env=child_env())


# ---------- one video, start to end ----------

def handle(video, args):
    video = Path(video).expanduser().resolve()
    if not video.exists():
        say("skip · no file at %s" % video)
        return None
    if video.suffix.lower() not in VIDEO_EXT:
        say("skip · %s is not a video file" % video.name)
        return None

    RESULT.clear()
    RESULT.update({"status": "none", "subtitle": "", "track": 0, "video": str(video)})
    say("file · %s" % video.name)
    lang = args.lang
    duration, tracks = probe(video)
    target = sub_dir_for(video) / ("%s.%s.srt" % (video.stem, lang))

    # 1 · a subtitle file that is already there
    if target.exists() and not args.force:
        say("subs · already here, %s" % target.name)
        RESULT.update({"subtitle": str(target), "status": "existing"})
        if not args.no_play:
            play(video, target, lang, inside=len(tracks))
            say("play · IINA is opening", note="%s · existing" % video.name)
        return target

    # 2 · a subtitle track already inside the video
    if not args.force and not args.no_embedded:
        skip_words = ("forced", "commentary", "trivia", "song", "sign")
        for t in tracks:
            title = t["title"].lower()
            if lang_match(t["lang"], lang) and not any(w in title for w in skip_words):
                say("subs · the video already has a %s track inside it" % lang)
                RESULT.update({"status": "inside", "track": tracks.index(t) + 1})
                if not args.no_play:
                    play(video, None, lang, pick=tracks.index(t) + 1)
                    say("play · IINA is opening", note="%s · inside" % video.name)
                return None

    # 3 · search online
    say("find · searching for %s subtitles" % lang,
        note="%s · searching" % video.name)
    tmp = Path(tempfile.mkdtemp(prefix="subplay-"))
    try:
        found = find_subtitle(video, lang, tmp)
        if not found:
            say("find · nothing found for %s" % lang)
            RESULT.update({"status": "none"})
            if not args.no_play:
                play(video, None, lang)
                say("play · IINA is opening with no subtitle",
                    note="%s · none" % video.name)
            return None
        say("find · got one (%.0f kB)" % (found.stat().st_size / 1024))

        # 4 · sync
        if args.no_sync:
            shutil.copyfile(found, target)
            say("sync · skipped, as you asked")
        else:
            say("sync · matching the subtitle to the audio, this takes about 30 seconds",
                note="%s · syncing" % video.name)
            ok, offset = sync_subtitle(video, found, target, duration)
            if ok:
                shift = "no shift needed" if offset in ("", "0.0", "-0.0") else "shifted by %s s" % offset
                say("sync · done, %s" % shift)
            else:
                shutil.copyfile(found, target)
                say("sync · could not trust the match, keeping the file as it came")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    say("subs · saved as %s" % target.name)
    RESULT.update({"subtitle": str(target), "status": "downloaded"})
    if not args.no_play:
        play(video, target, lang, inside=len(tracks))
        say("play · IINA is opening", note="%s · ready" % video.name)
    return target


def main():
    global NOTIFY, VERBOSE
    p = argparse.ArgumentParser(
        prog="subplay",
        description="Find subtitles for a video, sync them to the audio, open IINA.",
        epilog=version(),
    )
    p.add_argument("video", nargs="*", help="video file (one or more)")
    p.add_argument("-l", "--lang", default=os.environ.get("SUBPLAY_LANG", "en"),
                   help="language code, e.g. en, es, fr. default en")
    p.add_argument("-f", "--force", action="store_true",
                   help="download again, even if a subtitle is already there")
    p.add_argument("--no-sync", action="store_true", help="do not run the sync step")
    p.add_argument("--no-play", action="store_true", help="get the subtitle, do not open IINA")
    p.add_argument("--no-embedded", action="store_true",
                   help="ignore subtitle tracks inside the video")
    p.add_argument("--notify", action="store_true", help="show macOS notifications")
    p.add_argument("--json", action="store_true", help="print the answer as JSON, for the IINA plugin")
    p.add_argument("--print-style", action="store_true", help="print style.conf as mpv settings")
    p.add_argument("--version", action="store_true", help="print the release stamp")
    p.add_argument("-v", "--verbose", action="store_true", help="show all output")
    args = p.parse_args()

    global QUIET
    VERBOSE = args.verbose
    QUIET = args.json
    NOTIFY = args.notify and not args.json

    if args.version:
        print(version())
        return

    if args.print_style:
        print(json.dumps(style_props()))
        return

    if not QUIET:
        print(version(), flush=True)

    if not SUBLIMINAL.exists() or not FFSUBSYNC.exists():
        die("the tools are missing. run setup.sh in %s" % ROOT)

    targets = []
    for v in args.video:
        path = Path(v).expanduser()
        if path.is_dir():
            inside = sorted(
                q for q in path.rglob("*")
                if q.suffix.lower() in VIDEO_EXT and not q.name.startswith(".")
            )
            if not inside:
                say("skip · no video files in %s" % path.name)
            targets += inside
        else:
            targets.append(path)

    if not targets:
        die("nothing to work on")

    if len(targets) > 1:
        args.no_play = True
        say("batch · %d videos. I will get the subtitles and not open IINA." % len(targets))

    done = 0
    answers = []
    for i, v in enumerate(targets, 1):
        if len(targets) > 1 and not QUIET:
            print("", flush=True)
            say("[%d of %d]" % (i, len(targets)))
        got = handle(v, args)
        answers.append(dict(RESULT))
        if got:
            done += 1

    if args.json:
        print(json.dumps(answers[0] if len(answers) == 1 else answers))

    if len(targets) > 1:
        say("", note=None)
        say("batch · done. %d of %d have a subtitle file now." % (done, len(targets)))
        if NOTIFY:
            notify("batch · %d of %d" % (done, len(targets)))


if __name__ == "__main__":
    main()
