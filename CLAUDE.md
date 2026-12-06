# subplay · anchor

A macOS tool. It finds subtitles for a video, matches them to the audio, and shows
them in IINA the way Nevil wants them.

## shape

| piece | where | note |
| --- | --- | --- |
| tool | [subplay.py](subplay.py) | one file, python 3.9 in `.venv` |
| command | [bin/subplay](bin/subplay) | shell wrapper, finds its own folder |
| IINA plugin | [iina-plugin/](iina-plugin/) | the main door. runs on file load |
| drop app | `/Applications/Subs & Play.app` | from [app/droplet.applescript](app/droplet.applescript) |
| look | [style.conf](style.conf) | font, size, colour, outline, position |
| build | [setup.sh](setup.sh) | venv, ffmpeg link, app, plugin. safe to run again |

## parts it uses

| part | job | note |
| --- | --- | --- |
| subliminal | finds the subtitle | works with no account |
| ffsubsync | matches subtitle to audio | needs ffmpeg |
| imageio-ffmpeg | gives a static ffmpeg | linked at `vendor/bin/ffmpeg`. no Homebrew |
| iina-cli | opens the video | `/Applications/IINA.app/Contents/MacOS/iina-cli` |

## hard facts, learned the hard way

- **IINA ignores every mpv option from the command line** that touches track choice
  or subtitle look. `--mpv-sid`, `--mpv-slang`, `--mpv-sub-font` all lose to IINA's
  own picks. That is why the plugin exists. Do not try to fix this from the CLI.
- **ffsubsync guesses framerate and gets it wrong.** It stretched a subtitle by 4.3%
  and pushed the end 5 minutes past the end of the film. `sync_subtitle` now tries
  a plain shift first and checks the result fits inside the film.
- No Homebrew and no sudo needed. Every part comes from pip.
- Never open IINA in a test if IINA is already running.
- `.venv/` and `vendor/` are not in git. `setup.sh` makes them.
- Both apps hold a fixed path to this folder. If it moves, run `setup.sh` again.
