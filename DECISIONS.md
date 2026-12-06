# decisions

1. **No Homebrew.** The tool needs no brew and no sudo. Every part comes from pip
   inside `.venv/`. ffmpeg comes from the `imageio-ffmpeg` wheel, linked at
   `vendor/bin/ffmpeg`. The whole tool stays in one folder.

2. **subliminal for the search, not a hand written API client.** OpenSubtitles now
   needs an API key for its own REST API. subliminal ships several sources and works
   with no account. Tested: a subtitle in 6 seconds.

3. **ffsubsync for the sync.** It reads the audio, finds speech, and moves the lines
   to fit. It works even when the subtitle came from a different release.

4. **Embedded and existing subtitles win.** If the video already holds a track in the
   language, or a `.srt` sits next to it, we use that and skip the download. Tracks
   named forced, commentary, trivia, song, or sign are skipped.

5. **A drop app is the front door, not the terminal.** Nevil is not in a shell.
   Drag a video onto `Subs & Play`, or right click Open With. The terminal command
   stays for flags.

6. **The subtitle is saved next to the video.** IINA finds it again by itself.
   If the folder is read only, the file goes to
   `~/Library/Application Support/subplay/subs/`.

7. **An IINA plugin, not command line options.** IINA overrides mpv options for
   track choice and subtitle look. Proof: `--mpv-sid=no` did not turn subtitles off,
   and IINA kept a French forced track selected over the English file we added.
   The plugin loads the subtitle through IINA's own API, so it sticks.

8. **The plugin acts by itself.** When a film longer than 10 minutes opens and the
   subtitle track showing is not English, it fetches, syncs, loads, and paints.
   Short clips are left alone. Option and command S asks again by hand.

9. **Sync must fit inside the film.** ffsubsync guessed a framerate change and
   stretched a subtitle 5 minutes past the end of the episode. Now we try a plain
   shift first, then a stretch, then a second listener, and we keep only a result
   that ends inside the film. If none fit, we keep the subtitle as it came.

10. **The look lives in style.conf, not in IINA settings.** One file, plain lines,
    read fresh on every play. IINA's own settings stay untouched.
