#!/bin/sh
# subplay · build or rebuild the tool. safe to run again at any time.
set -e
ROOT=$(cd "$(dirname "$0")" && pwd)
cd "$ROOT"
# the path goes into sed below · escape \ & | so a folder name cannot break it
ROOT_SED=$(printf '%s\n' "$ROOT" | sed -e 's/[\\&|]/\\&/g')

echo "1/5 · making the python box"
python3 -m venv .venv
.venv/bin/python -m pip install -q --upgrade pip wheel

echo "2/5 · installing the parts"
.venv/bin/python -m pip install -q -r requirements.txt

echo "3/5 · linking ffmpeg"
mkdir -p vendor/bin
FF=$(.venv/bin/python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())" 2>/dev/null)
ln -sf "$FF" vendor/bin/ffmpeg

echo "4/5 · building the drop app"
APP="/Applications/Subs & Play.app"
rm -rf "$APP"
sed "s|__TOOL__|$ROOT_SED/bin/subplay|" "$ROOT/app/droplet.applescript" > "$ROOT/app/.build.applescript"
osacompile -o "$APP" "$ROOT/app/.build.applescript"
rm -f "$ROOT/app/.build.applescript"
PB=/usr/libexec/PlistBuddy
P="$APP/Contents/Info.plist"
$PB -c "Add :CFBundleDocumentTypes array" "$P" 2>/dev/null || true
$PB -c "Add :CFBundleDocumentTypes:0 dict" "$P"
$PB -c "Add :CFBundleDocumentTypes:0:CFBundleTypeName string 'Video file'" "$P"
$PB -c "Add :CFBundleDocumentTypes:0:CFBundleTypeRole string Viewer" "$P"
$PB -c "Add :CFBundleDocumentTypes:0:LSHandlerRank string Alternate" "$P"
$PB -c "Add :CFBundleDocumentTypes:0:LSItemContentTypes array" "$P"
$PB -c "Add :CFBundleDocumentTypes:0:LSItemContentTypes:0 string public.movie" "$P"
$PB -c "Add :CFBundleDocumentTypes:0:LSItemContentTypes:1 string public.audiovisual-content" "$P"
$PB -c "Set :CFBundleName 'Subs & Play'" "$P" 2>/dev/null || $PB -c "Add :CFBundleName string 'Subs & Play'" "$P"
codesign -f -s - "$APP" >/dev/null 2>&1 || true
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$APP"

echo "5/5 · installing the IINA plugin"
PLUGINS="$HOME/Library/Application Support/com.colliderli.iina/plugins"
DEST="$PLUGINS/io.github.fluffyorangutan.subplay.iinaplugin"
if [ -d "$PLUGINS" ]; then
  mkdir -p "$DEST"
  cp "$ROOT/iina-plugin/Info.json" "$DEST/Info.json"
  sed -e "s|__TOOL__|$ROOT_SED/bin/subplay|" -e "s|__ROOT__|$ROOT_SED|" "$ROOT/iina-plugin/index.js" > "$DEST/index.js"
  echo "     put in $DEST"
  echo "     quit IINA and open it again to load the plugin"
else
  echo "     IINA has no plugin folder yet. open IINA once, then run this again."
fi

echo "done · drop a video on 'Subs & Play', or press option+command+S inside IINA"
