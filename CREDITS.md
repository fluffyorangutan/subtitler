# credits

| what | who | licence | link |
|---|---|---|---|
| direction | Nevil Hitesh | MIT | [LICENSE](LICENSE) |
| code and docs · first build, 24 aug 2026 | Claude (Anthropic), with Nevil Hitesh · owed · which parts each one wrote | MIT | [LICENSE](LICENSE) |
| code and docs · public clean-up, 7 dec 2026 | written by Claude (Anthropic) | MIT | [LICENSE](LICENSE) |
| language | Python standard library · Python Software Foundation | PSF-2.0 | https://docs.python.org/3/license.html |
| subliminal 2.6.0 · finds the subtitle | Antoine Bertin and contributors · installed by `setup.sh`, called as a program, not in this repo | MIT | https://github.com/Diaoul/subliminal |
| ffsubsync 0.5.1 · matches subtitle to audio | Stephen Macke · installed by `setup.sh`, called as a program, not in this repo | MIT | https://github.com/smacke/ffsubsync |
| imageio-ffmpeg 0.6.0 · gives the ffmpeg program | imageio contributors · installed by `setup.sh`, not in this repo | BSD-2-Clause | https://github.com/imageio/imageio-ffmpeg |
| ffmpeg 7.1 · inside the imageio-ffmpeg 0.6.0 wheel for arm64 Macs | the FFmpeg developers · linked at `vendor/bin/ffmpeg`, called as a program, not in this repo | GPL (the arm64 build has `--enable-gpl`) | https://ffmpeg.org/legal.html |
| the parts pip pulls in with the three above | owed · names and licences | owed · | |
| IINA · the player, and its plugin API | the IINA team · called, not taken in | GPL-3.0 | https://github.com/iina/iina |
| subtitle sources reached through subliminal | OpenSubtitles and the other subliminal sources · subtitles are fetched at run time, none in this repo | owed · each source's terms | https://www.opensubtitles.org |
| system tools called | `osascript`, `osacompile`, `PlistBuddy`, `codesign`, `lsregister` · Apple, part of macOS | not taken in, called only | |
| fonts | none shipped · `style.conf` names Helvetica Neue, a macOS system font | | |
| assets | none | | |
