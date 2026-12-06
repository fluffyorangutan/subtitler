# subplay

```
   open a video           find subtitles         match to the audio       watch
  ┌──────────────┐      ┌──────────────┐       ┌──────────────┐     ┌──────────────┐
  │  movie.mkv   │ ───▶ │  online, or  │ ────▶ │   ffsubsync  │ ──▶ │     IINA     │
  │              │      │ already used │       │              │     │  subs on     │
  └──────────────┘      └──────────────┘       └──────────────┘     └──────────────┘
      two ways                                                          your look
```

A macOS tool. It finds subtitles for a video, matches them to the audio, and shows
them in [IINA](https://iina.io) in the look you set.

## needs

- macOS with [IINA](https://iina.io) in `/Applications`
- `python3` (3.9 or later) with `venv` and `pip`
- an internet connection for the setup and for the subtitle search
- no Homebrew, no sudo · `setup.sh` gets the parts from pip, ffmpeg included

## set it up

```
git clone https://github.com/fluffyorangutan/subtitler
cd subtitler
./setup.sh
```

`setup.sh` makes `.venv/` and `vendor/`, puts **Subs & Play** in `/Applications`,
and puts the plugin in IINA's plugin folder. Open IINA once before you run it.
Then quit IINA, open it again, and tick the plugin once in IINA settings, Plugins.

## two ways to use it

**1 · inside IINA.** Just play the video. The plugin does the rest by itself.
If you want to ask it again, press **option + command + S**, or use the
Plugin menu · Subs and Sync.

**2 · from Finder.** Drag a video onto **Subs & Play** in your Applications folder.
It gets the subtitle first, then opens IINA.

## what it does, in order

| step | what happens |
| --- | --- |
| 1 | If a subtitle file is already next to the video, it uses that. |
| 2 | If the video holds a subtitle track in your language, it uses that. |
| 3 | If not, it searches OpenSubtitles and other sites for the best match. |
| 4 | It listens to the audio and moves the subtitle lines to fit. |
| 5 | It saves `movie.en.srt` next to the video and loads it in IINA. |

The subtitle file stays next to the video. Next time it loads at once.

## how the subtitles look

Edit [style.conf](style.conf). Save. Play again. That is the whole thing.

| line | what it sets |
| --- | --- |
| `font` | any font on your Mac |
| `size` | 48 is normal. 72 is large |
| `color` | the text colour |
| `outline` · `outline-size` | the dark edge that keeps text readable |
| `position` | 100 is the bottom edge. 95 sits just above it |
| `background` | `off`, or a colour for a box behind the text |

IINA's own controls still work on top, for one film at a time.

## your OpenSubtitles account

Your login goes in this file. You make the file yourself. Its format is in the
[subliminal](https://github.com/Diaoul/subliminal) docs.

`~/Library/Application Support/subliminal/subliminal.toml`

It works without a login. With one, you get more results and a higher daily limit.

## from the terminal

```
bin/subplay ~/Downloads/movie.mkv
```

A folder works too. It then does every video inside and opens nothing.

| flag | what it does |
| --- | --- |
| `-l es` | another language. `en` is the default |
| `-f` | search again and take the next best subtitle |
| `--no-sync` | skip the audio matching step |
| `--no-play` | get the subtitle only |
| `--no-embedded` | skip subtitle tracks inside the video |
| `-v` | show everything |
| `--version` | print the release stamp |
| `--notify` · `--json` · `--print-style` | used by the app and the IINA plugin |

## if something breaks

- Run `./setup.sh` again. It rebuilds everything, plugin included.
- The log is at `~/Library/Logs/subplay.log`.
- After a plugin change, quit IINA and open it again.
- If you move this folder, run `./setup.sh` again. Both apps hold a fixed path.

## what is inside

| file | job |
| --- | --- |
| [subplay.py](subplay.py) | the tool |
| [bin/subplay](bin/subplay) | the command |
| [style.conf](style.conf) | how subtitles look |
| [iina-plugin/index.js](iina-plugin/index.js) | the IINA plugin |
| [app/droplet.applescript](app/droplet.applescript) | the drag and drop app |
| [setup.sh](setup.sh) | builds all of it |
| [VERSION](VERSION) | the release stamp |
| [CREDITS.md](CREDITS.md) | who made what, and the licences |

No Homebrew. No password. Everything lives in this folder.

## version

The version is in `VERSION`. `subplay` prints it at the start of a run and at the end
of `--help`. The IINA plugin shows it as the last row of its menu.

## licence

MIT for all files, code and docs · see [LICENSE](LICENSE) and
[LICENSES/MIT.txt](LICENSES/MIT.txt). Credits in [CREDITS.md](CREDITS.md).
The parts that `setup.sh` installs keep their own licences. None of them is in this repo.
