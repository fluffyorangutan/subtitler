// Subs and Sync · IINA plugin.
// It asks the subplay tool for a subtitle, loads it, and paints it.

const { core, event, menu, mpv, utils, console } = iina;

const TOOL = "__TOOL__";
const ROOT = "__ROOT__";
const LANG = "en";
const AUTO = true; // find subtitles by itself when a long video opens
const SHORT = 600; // seconds. clips shorter than this are left alone

function localPath() {
  const path = mpv.getString("path");
  if (!path || path.indexOf("://") >= 0) return null;
  return path;
}

function lastLine(text) {
  const lines = (text || "").trim().split("\n");
  return lines[lines.length - 1];
}

async function paint() {
  try {
    const res = await utils.exec(TOOL, ["--print-style"]);
    if (res.status !== 0) return;
    const style = JSON.parse(lastLine(res.stdout));
    Object.keys(style).forEach(function (key) {
      mpv.set(key, style[key]);
    });
  } catch (err) {
    console.log("style did not apply: " + err);
  }
}

async function getSubs(force) {
  const path = localPath();
  if (!path) {
    core.osd("Subs · remote");
    return;
  }
  const args = ["--json", "--no-play", "--lang", LANG];
  if (force) args.push("-f");
  args.push(path);

  core.osd("Subs · searching");
  let res;
  try {
    res = await utils.exec(TOOL, args);
  } catch (err) {
    core.osd("Subs · error");
    console.log("exec failed: " + err);
    return;
  }
  if (res.status !== 0) {
    core.osd("Subs · failed");
    console.log(res.stderr);
    return;
  }

  let out;
  try {
    out = JSON.parse(lastLine(res.stdout));
  } catch (err) {
    core.osd("Subs · error");
    return;
  }

  if (out.subtitle) {
    core.subtitle.loadTrack(out.subtitle);
    core.osd(out.status === "existing" ? "Subs · loaded" : "Subs · synced");
  } else if (out.status === "inside") {
    core.osd("Subs · inside");
  } else {
    core.osd("Subs · none");
  }
  paint();
}

function subLanguage() {
  const lang = mpv.getString("current-tracks/sub/lang");
  return (lang || "").toLowerCase();
}

menu.addItem(
  menu.item("Find subtitles and sync", () => getSubs(false), {
    keyBinding: "Meta+Alt+s",
  })
);
menu.addItem(menu.item("Find a different subtitle", () => getSubs(true)));
menu.addItem(menu.item("Apply my subtitle look", () => paint()));
menu.addItem(
  menu.item("credits", () => {
    utils.exec("/usr/bin/open", [ROOT + "/CREDITS.md"]);
  })
);

// the release stamp, read from the VERSION file through the tool
async function stamp() {
  try {
    const res = await utils.exec(TOOL, ["--version"]);
    if (res.status !== 0) return;
    const line = lastLine(res.stdout);
    if (line) menu.addItem(menu.item(line, () => {}, { enabled: false }));
  } catch (err) {
    console.log("version did not read: " + err);
  }
}
stamp();

event.on("iina.file-loaded", () => {
  paint();
  if (!AUTO) return;
  if (!localPath()) return;
  const duration = mpv.getNumber("duration") || 0;
  if (duration < SHORT) return;
  const lang = subLanguage();
  if (lang === LANG || lang === "eng") return;
  getSubs(false);
});
