# state

## now
subplay works end to end, seen on screen: English subtitles, in sync, in the size
and colour from [style.conf](style.conf).

| test | result |
| --- | --- |
| a TV episode | subtitle found, shifted 0.22 s, on screen and correct |
| a film with an English track inside | download skipped |
| a second film | found and synced, shift -0.03 s |
| IINA plugin | loads on its own when a film opens. menu and shortcut work |
| style preset | size 48 and 72 both took effect on screen |

## next
- A folder run: `bin/subplay "<folder>"` does every episode and opens nothing.

## blocked on nevil
- The OpenSubtitles login is empty. It goes in
  `~/Library/Application Support/subliminal/subliminal.toml`.
  Everything works without it, but a login gives more results per day.

## handoff notes
- ffprobe is missing from the imageio ffmpeg build. ffsubsync prints a warning and
  works anyway. Do not chase it.
- IINA needs a restart after a plugin change. The plugin also has to be ticked once
  in IINA settings, Plugins.
- This repo starts with a fresh history. Older commit hashes point nowhere.
