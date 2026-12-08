#!/usr/bin/env python3
"""
Oh My Posh one-shot setup: installs everything, writes neon "hacker" themes (single line, no clock/timer),
and wires them into every shell it finds. You only pick the theme.

Usage:
    python setup_ohmyposh.py                # interactive menu
    python setup_ohmyposh.py --theme 2      # skip the menu (number from the list)
    python setup_ohmyposh.py --list         # list themes
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

SYSTEM = platform.system()          # Windows / Darwin / Linux
WIN, MAC = SYSTEM == "Windows", SYSTEM == "Darwin"
HOME = Path.home()
THEME_DIR = HOME / ".poshthemes"
FONT = "JetBrainsMono"
MARK_START, MARK_END = "# >>> ohmyposh-setup >>>", "# <<< ohmyposh-setup <<<"

if WIN:
    os.system("")  # enable ANSI colors in Windows consoles

G, C, Y, R, M, B, X = ("\033[92m", "\033[96m", "\033[93m", "\033[91m", "\033[95m", "\033[1m", "\033[0m")
def say(msg, c=C): print(f"{c}{msg}{X}")
def ok(msg): say(f"  ✔ {msg}", G)
def warn(msg): say(f"  ⚠ {msg}", Y)

# ───────────────────────── Nerd Font icons (per language / tool) ─────────────────────────
ICON = {
    "os": "\uf489", "session": "\uf489", "folder": "\uf07c", "git": "\ue0a0",
    "edit": "\uf044", "staged": "\uf046", "clock": "\uf017", "timer": "\uf252", "warn": "\uf071",
    "python": "\ue73c", "node": "\ue718", "go": "\ue626", "rust": "\ue7a8", "java": "\ue738",
    "php": "\ue73d", "dotnet": "\ue77f", "ruby": "\ue791", "lua": "\ue620", "dart": "\ue798",
    "swift": "\ue755", "kotlin": "\ue634", "docker": "\uf308", "aws": "\ue7ad",
}
LANGS = ["python", "node", "go", "rust", "java", "php", "dotnet", "ruby", "lua", "dart", "swift", "kotlin"]

# ───────────────────────── Palettes: (background, foreground) ─────────────────────────
BLK = "#000000"
BRIGHT = ["#7fdbff", "#ff5c5c", "#ffd93d", "#b388ff", "#3ddc84", "#4d9fff"]  # frost, red, yellow, violet, green, blue
PALETTES = {
    "rainbow": dict(
        label="Rainbow Bright     - red, green, yellow, blue, frost blue, violet",
        os=("#ff4d4d", BLK), session=("#b388ff", BLK), path=("#4d9fff", BLK),
        git_ok=("#3ddc84", BLK), git_dirty=("#ffd93d", BLK), langs=BRIGHT,
        exec=("#7fdbff", BLK), time=("#b388ff", BLK), ok="#3ddc84", err="#ff4d4d"),
    "matrix": dict(
        label="Matrix Hacker      - terminal green on black, Mr. Robot vibes",
        os=("#00ff41", BLK), session=("#0d2818", "#00ff41"), path=("#00c853", BLK),
        git_ok=("#b2ff59", BLK), git_dirty=("#ffea00", BLK),
        langs=["#1de9b6", "#76ff03", "#00e5ff", "#64ffda", "#b2ff59", "#69f0ae"],
        exec=("#0d2818", "#00ff41"), time=("#00ff41", BLK), ok="#00ff41", err="#ff1744"),
    "cyber": dict(
        label="Cyber Neon         - hot pink + electric cyan + acid yellow",
        os=("#ff00ff", BLK), session=("#1a1a2e", "#00f5ff"), path=("#00f5ff", BLK),
        git_ok=("#39ff14", BLK), git_dirty=("#ffe600", BLK),
        langs=["#ff2e97", "#ffe600", "#00ffa3", "#b388ff", "#00f5ff", "#ff6e40"],
        exec=("#1a1a2e", "#ff2e97"), time=("#ff00ff", BLK), ok="#00f5ff", err="#ff1744"),
    "synthwave": dict(
        label="Synthwave 84       - retro purple / pink / orange sunset",
        os=("#ff7edb", BLK), session=("#2b213a", "#ff7edb"), path=("#7a5cff", "#ffffff"),
        git_ok=("#72f1b8", BLK), git_dirty=("#fede5d", BLK),
        langs=["#ff8b39", "#fe4450", "#36f9f6", "#ff7edb", "#fede5d", "#72f1b8"],
        exec=("#2b213a", "#fede5d"), time=("#ff7edb", BLK), ok="#72f1b8", err="#fe4450"),
    "dracula": dict(
        label="Dracula Bright     - vivid purple, pink and green",
        os=("#bd93f9", BLK), session=("#282a36", "#f8f8f2"), path=("#ff79c6", BLK),
        git_ok=("#50fa7b", BLK), git_dirty=("#f1fa8c", BLK),
        langs=["#8be9fd", "#ffb86c", "#50fa7b", "#bd93f9", "#ff79c6", "#f1fa8c"],
        exec=("#282a36", "#ffb86c"), time=("#bd93f9", BLK), ok="#50fa7b", err="#ff5555"),
    "kali": dict(
        label="Kali Red Team      - blood red + warning yellow on black",
        os=("#ff1744", BLK), session=("#1c1c1c", "#ff5252"), path=("#ff5252", BLK),
        git_ok=("#00e676", BLK), git_dirty=("#ffea00", BLK),
        langs=["#ff6e40", "#ffd740", "#18ffff", "#e040fb", "#ff5252", "#00e676"],
        exec=("#1c1c1c", "#ff5252"), time=("#ff1744", BLK), ok="#ff5252", err="#ffea00"),
}

# Popular built-in Oh My Posh themes (downloaded automatically)
BUILTIN = {
    "night-owl": "Night Owl", "tokyonight_storm": "Tokyo Night Storm", "catppuccin_mocha": "Catppuccin Mocha",
    "multiverse-neon": "Multiverse Neon", "atomic": "Atomic", "powerlevel10k_rainbow": "Powerlevel10k Rainbow",
}

# One-colour "hacker" bars: the whole prompt uses ONE accent colour; errors turn the bar red.
ERR = "#ff4d5e"
SOLID = {
    "hacker-green":  ("Hacker Green       - one colour, Kali style", "#2ee59d"),
    "hacker-blue":   ("Hacker Blue        - one colour, clean blue", "#4da3ff"),
    "hacker-yellow": ("Hacker Yellow      - one colour, warning yellow", "#ffcc00"),
    "hacker-frost":  ("Hacker Frost Blue  - one colour, icy cyan", "#7fdbff"),
    "hacker-violet": ("Hacker Violet      - one colour, purple", "#b388ff"),
}

# ───────────────────────── Theme builder ─────────────────────────
def seg(typ, bg, fg, template, right=False, **props):
    d = {"type": typ, "style": "powerline",
         "powerline_symbol": "\ue0b2" if right else "\ue0b0",
         "foreground": fg, "background": bg, "template": template}
    if right:
        d["invert_powerline"] = True
    if props:
        d["properties"] = props
    return d

def build_theme(p):
    """Multicolour theme: ONE straight line, no clock / timer, python icon only (venv active) after the OS icon."""
    I = ICON
    git_tpl = (" {{ .UpstreamIcon }}" + I["git"] + " {{ .HEAD }}{{ if .BranchStatus }} {{ .BranchStatus }}{{ end }}"
               "{{ if .Working.Changed }} " + I["edit"] + " {{ .Working.String }}{{ end }}"
               "{{ if .Staging.Changed }} " + I["staged"] + " {{ .Staging.String }}{{ end }} ")
    git = seg("git", p["git_ok"][0], p["git_ok"][1], git_tpl,
              fetch_status=True, fetch_upstream_icon=True, branch_max_length=25)
    git["background_templates"] = [
        "{{ if or (.Working.Changed) (.Staging.Changed) }}" + p["git_dirty"][0] + "{{ end }}",
        "{{ if and (gt .Ahead 0) (gt .Behind 0) }}#ff6e40{{ end }}",
    ]
    left = [
        seg("os", *p["os"], " {{ if .WSL }}WSL {{ end }}{{ .Icon }} "),
        # python logo ONLY (no name, no version) and ONLY while a virtual env is active
        seg("python", p["langs"][0], BLK, " " + I["python"] + " ",
            display_mode="environment", fetch_virtual_env=True, fetch_version=False),
        seg("session", *p["session"], " " + I["session"] + " {{ .UserName }}@{{ .HostName }} "),
        seg("path", *p["path"], " " + I["folder"] + " {{ .Path }} ",
            style="agnoster_short", max_depth=3, folder_separator_icon=" \ue0b1 ", home_icon="~"),
        git,
    ]
    if p.get("connectors"):
        left.insert(0, {"type": "text", "style": "plain", "foreground": p["ok"], "template": "\u256d\u2500"})

    prompt = {
        "type": "status", "style": "plain", "foreground": p["ok"],
        "foreground_templates": ["{{ if gt .Code 0 }}" + p["err"] + "{{ end }}"],
        "template": ("\u2570\u2500" if p.get("connectors") else "") +
                    "{{ if gt .Code 0 }}" + I["warn"] + " {{ end }}\u276f ",
        "properties": {"always_enabled": True},
    }
    return {
        "$schema": "https://raw.githubusercontent.com/JanDeDobbeleer/oh-my-posh/main/themes/schema.json",
        "version": 3, "final_space": True,
        "blocks": [
            {"type": "prompt", "alignment": "left", "segments": left},
            {"type": "prompt", "alignment": "left", "newline": True, "segments": [prompt]},
        ],
    }


def build_theme_solid(accent):
    """One-colour theme: ONE straight line, no clock / timer, python icon only (venv active) after the OS icon."""
    I = ICON
    SEP = "\ue0b1"
    red_on_error = "{{ if gt .Code 0 }}" + ERR + "{{ end }}"

    def bar(typ, template, **props):
        d = {"type": typ, "style": "powerline", "powerline_symbol": "\ue0b0",
             "foreground": BLK, "background": accent,
             "background_templates": [red_on_error], "template": template}
        if props:
            d["properties"] = props
        return d

    git_tpl = (" " + SEP + " {{ .UpstreamIcon }}" + I["git"] + " {{ .HEAD }}{{ if .BranchStatus }} {{ .BranchStatus }}{{ end }}"
               "{{ if .Working.Changed }} " + I["edit"] + " {{ .Working.String }}{{ end }}"
               "{{ if .Staging.Changed }} " + I["staged"] + " {{ .Staging.String }}{{ end }} ")
    left = [
        bar("os", " {{ if .WSL }}WSL {{ end }}{{ .Icon }} "),
        # python logo ONLY (no name, no version) and ONLY while a virtual env is active
        bar("python", " " + SEP + " " + I["python"] + " ",
            display_mode="environment", fetch_virtual_env=True, fetch_version=False),
        bar("session", " " + SEP + " " + I["session"] + " {{ .UserName }} "),
        bar("path", " " + SEP + " " + I["folder"] + " {{ .Path }} ",
            style="agnoster_short", max_depth=3, folder_separator_icon=" " + SEP + " ", home_icon="~"),
        bar("git", git_tpl, fetch_status=True, fetch_upstream_icon=True, branch_max_length=25),
    ]
    prompt = {
        "type": "status", "style": "plain", "foreground": accent,
        "foreground_templates": ["{{ if gt .Code 0 }}" + ERR + "{{ end }}"],
        "template": "{{ if gt .Code 0 }}" + I["warn"] + " {{ end }}\u276f ",
        "properties": {"always_enabled": True},
    }
    return {
        "$schema": "https://raw.githubusercontent.com/JanDeDobbeleer/oh-my-posh/main/themes/schema.json",
        "version": 3, "final_space": True,
        "blocks": [
            {"type": "prompt", "alignment": "left", "segments": left},
            {"type": "prompt", "alignment": "left", "newline": True, "segments": [prompt]},
        ],
    }


def strip_time(cfg):
    """Remove every clock / execution-timer segment (used for downloaded built-in themes)."""
    for blk in cfg.get("blocks", []):
        blk["segments"] = [s for s in blk.get("segments", []) if s.get("type") not in ("time", "executiontime")]
    return cfg


# ───────────────────────── Install helpers ─────────────────────────
def run(cmd, shell=False):
    try:
        return subprocess.run(cmd, shell=shell).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False

def find_omp():
    exe = shutil.which("oh-my-posh")
    if exe:
        return exe
    cands = [HOME / ".local/bin/oh-my-posh", HOME / "bin/oh-my-posh",
             Path("/usr/local/bin/oh-my-posh"), Path("/opt/homebrew/bin/oh-my-posh")]
    if WIN:
        la = os.environ.get("LOCALAPPDATA", "")
        cands += [Path(la) / "Programs/oh-my-posh/bin/oh-my-posh.exe"]
    return next((str(c) for c in cands if c.exists()), None)

def install_windows_direct():
    """Download the standalone oh-my-posh.exe from GitHub (with retries) and add it to the user PATH."""
    arch = "arm64" if "ARM" in platform.machine().upper() else "amd64"
    url = ("https://github.com/JanDeDobbeleer/oh-my-posh/releases/latest/download/"
           f"posh-windows-{arch}.exe")
    dest_dir = Path(os.environ.get("LOCALAPPDATA", HOME / "AppData/Local")) / "Programs/oh-my-posh/bin"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "oh-my-posh.exe"
    for attempt in range(1, 4):
        try:
            say(f"  Downloading oh-my-posh.exe (attempt {attempt}/3)…")
            with urllib.request.urlopen(url, timeout=90) as r, open(dest, "wb") as f:
                shutil.copyfileobj(r, f)
            break
        except Exception as e:
            warn(f"Download failed: {e}")
    else:
        return False
    # add to user PATH permanently (new terminals pick it up)
    ps = ("$d='" + str(dest_dir) + "'; $p=[Environment]::GetEnvironmentVariable('Path','User'); "
          "if (($p -split ';') -notcontains $d) "
          "{[Environment]::SetEnvironmentVariable('Path', ($p.TrimEnd(';') + ';' + $d), 'User')}")
    run(["powershell", "-NoProfile", "-Command", ps])
    os.environ["PATH"] = str(dest_dir) + os.pathsep + os.environ.get("PATH", "")
    return True

def install_omp():
    if find_omp():
        ok("Oh My Posh already installed")
        return find_omp()
    say("Installing Oh My Posh…")
    if WIN:
        if shutil.which("winget"):
            run(["winget", "install", "-e", "--id", "JanDeDobbeleer.OhMyPosh", "--source", "winget",
                 "--accept-source-agreements", "--accept-package-agreements"])
        if not find_omp():
            warn("winget failed (network timeout?). Trying direct download instead…")
            install_windows_direct()
    elif MAC and shutil.which("brew"):
        run(["brew", "install", "jandedobbeleer/oh-my-posh/oh-my-posh"])
    else:
        run("curl -s https://ohmyposh.dev/install.sh | bash -s -- -d ~/.local/bin", shell=True)
    exe = find_omp()
    if not exe:
        say("Could not install Oh My Posh automatically. See https://ohmyposh.dev/docs/installation", R)
        sys.exit(1)
    ok("Oh My Posh installed")
    return exe

def install_font(omp):
    say(f"Installing {FONT} Nerd Font (needed for the icons)…")
    if run([omp, "font", "install", FONT]):
        ok(f"Font installed → set your terminal font to '{FONT} Nerd Font'")
    else:
        warn(f"Font install failed. Run manually: oh-my-posh font install {FONT}")

def install_eza():
    if shutil.which("eza"):
        return True
    say("Installing eza (colorful file listing with per-extension icons)…")
    if WIN:
        run(["winget", "install", "-e", "--id", "eza-community.eza", "--accept-source-agreements",
             "--accept-package-agreements"])
    elif MAC and shutil.which("brew"):
        run(["brew", "install", "eza"])
    else:
        sudo = [] if (hasattr(os, "geteuid") and os.geteuid() == 0) else ["sudo"]
        for mgr, args in (("apt-get", ["install", "-y", "eza"]), ("dnf", ["install", "-y", "eza"]),
                          ("pacman", ["-S", "--noconfirm", "eza"]), ("zypper", ["install", "-y", "eza"])):
            if shutil.which(mgr):
                run(sudo + [mgr] + args)
                break
    if shutil.which("eza"):
        ok("eza installed")
        return True
    warn("eza not installed (skipped) – file icons in `ls` won't be enabled")
    return False

def write_theme(key):
    THEME_DIR.mkdir(parents=True, exist_ok=True)
    path = THEME_DIR / f"{key}.omp.json"
    if key in SOLID:
        path.write_text(json.dumps(build_theme_solid(SOLID[key][1]), indent=2), encoding="utf-8")
    elif key in PALETTES:
        path.write_text(json.dumps(build_theme(PALETTES[key]), indent=2), encoding="utf-8")
    else:
        url = f"https://raw.githubusercontent.com/JanDeDobbeleer/oh-my-posh/main/themes/{key}.omp.json"
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                cfg = json.loads(r.read().decode("utf-8"))
            path.write_text(json.dumps(strip_time(cfg), indent=2), encoding="utf-8")
        except Exception as e:
            say(f"Download failed ({e}). Falling back to Hacker Green.", R)
            return write_theme("hacker-green")
    ok(f"Theme saved → {path}")
    return path


PS_LS = r'''# Icon + colour file listing for PowerShell (needs a Nerd Font). Generated by setup_ohmyposh.py
$global:PoshEsc = [char]27
function global:PoshFg([string]$hex) {
    $r = [Convert]::ToInt32($hex.Substring(1,2),16)
    $g = [Convert]::ToInt32($hex.Substring(3,2),16)
    $b = [Convert]::ToInt32($hex.Substring(5,2),16)
    return ("{0}[38;2;{1};{2};{3}m" -f $global:PoshEsc,$r,$g,$b)
}
$global:PoshLsExt = @{}
$global:PoshLsName = @{}
function global:PoshAddExt($exts,$icon,$color)  { foreach ($e in $exts) { $global:PoshLsExt[$e]  = @($icon,$color) } }
function global:PoshAddName($names,$icon,$color) { foreach ($n in $names) { $global:PoshLsName[$n] = @($icon,$color) } }

PoshAddExt 'py','pyw' 0xe73c '#ffd93d'
PoshAddExt 'ipynb' 0xe606 '#ff9f43'
PoshAddExt 'js','mjs','cjs' 0xe74e '#ffe14d'
PoshAddExt 'ts' 0xe628 '#4d9fff'
PoshAddExt 'jsx' 0xe7ba '#7fdbff'
PoshAddExt 'tsx' 0xe7ba '#4d9fff'
PoshAddExt 'vue' 0xe6a0 '#3ddc84'
PoshAddExt 'html','htm' 0xe736 '#ff7043'
PoshAddExt 'css' 0xe749 '#4d9fff'
PoshAddExt 'scss','sass' 0xe749 '#ff6ec7'
PoshAddExt 'json' 0xe60b '#ffd93d'
PoshAddExt 'xml' 0xe619 '#ff9f43'
PoshAddExt 'md','markdown' 0xe73e '#7fdbff'
PoshAddExt 'c' 0xe61e '#4d9fff'
PoshAddExt 'h','hpp' 0xe61e '#b388ff'
PoshAddExt 'cpp','cc','cxx' 0xe61d '#4d9fff'
PoshAddExt 'cs' 0xe648 '#b388ff'
PoshAddExt 'java','class' 0xe738 '#ff7043'
PoshAddExt 'jar' 0xe738 '#ffd93d'
PoshAddExt 'go' 0xe626 '#7fdbff'
PoshAddExt 'rs' 0xe7a8 '#ff7043'
PoshAddExt 'rb' 0xe791 '#ff5c5c'
PoshAddExt 'php' 0xe73d '#b388ff'
PoshAddExt 'lua' 0xe620 '#4d9fff'
PoshAddExt 'kt','kts' 0xe634 '#b388ff'
PoshAddExt 'swift' 0xe755 '#ff7043'
PoshAddExt 'dart' 0xe798 '#7fdbff'
PoshAddExt 'sql' 0xe706 '#ff9f43'
PoshAddExt 'db','sqlite','sqlite3' 0xe706 '#ffd93d'
PoshAddExt 'sh','bash','zsh' 0xe795 '#3ddc84'
PoshAddExt 'ps1','psm1' 0xf489 '#4d9fff'
PoshAddExt 'bat','cmd' 0xf489 '#3ddc84'
PoshAddExt 'txt' 0xf15c '#eceff1'
PoshAddExt 'log' 0xf15c '#90a4ae'
PoshAddExt 'pdf' 0xf1c1 '#ff5c5c'
PoshAddExt 'doc','docx','rtf' 0xf1c2 '#4d9fff'
PoshAddExt 'xls','xlsx','csv' 0xf1c3 '#3ddc84'
PoshAddExt 'ppt','pptx' 0xf1c4 '#ff7043'
PoshAddExt 'zip','rar','7z','tar','gz','tgz','bz2','xz' 0xf1c6 '#ffd93d'
PoshAddExt 'png','jpg','jpeg','gif','bmp','svg','webp','ico' 0xf1c5 '#b388ff'
PoshAddExt 'mp3','wav','flac','ogg','m4a' 0xf1c7 '#ff6ec7'
PoshAddExt 'mp4','mkv','avi','mov','webm' 0xf1c8 '#ff5c5c'
PoshAddExt 'exe','msi' 0xf17a '#4d9fff'
PoshAddExt 'dll','sys' 0xf085 '#90a4ae'
PoshAddExt 'lnk','url' 0xf0c1 '#7fdbff'
PoshAddExt 'ini','cfg','conf','toml','yaml','yml','env' 0xe615 '#9ccc65'
PoshAddExt 'iso','img' 0xf0a0 '#ffd93d'
PoshAddExt 'lock' 0xf023 '#90a4ae'
PoshAddExt 'gitignore','gitattributes' 0xe702 '#ff7043'

PoshAddName 'dockerfile','docker-compose.yml','docker-compose.yaml' 0xf308 '#4d9fff'
PoshAddName '.git' 0xe702 '#ff7043'
PoshAddName 'package.json','package-lock.json' 0xe71e '#ff5c5c'
PoshAddName 'node_modules' 0xe718 '#3ddc84'
PoshAddName '.vscode' 0xe70c '#4d9fff'
PoshAddName 'makefile','cmakelists.txt' 0xe615 '#ffd93d'
PoshAddName 'requirements.txt' 0xe73c '#ffd93d'
PoshAddName 'readme.md','readme.txt','readme' 0xe73e '#7fdbff'

function global:PoshLsEntry($item) {
    $name = $item.Name.ToLower()
    if ($global:PoshLsName.ContainsKey($name)) { return $global:PoshLsName[$name] }
    if ($item.PSIsContainer) { return @(0xf07b,'#4d9fff') }
    $ext = $item.Extension.TrimStart('.').ToLower()
    if ($global:PoshLsExt.ContainsKey($ext)) { return $global:PoshLsExt[$ext] }
    return @(0xf15b,'#cfd8dc')
}

function global:PoshSize([long]$n) {
    if ($n -ge 1GB) { return ('{0:N1}G' -f ($n / 1GB)) }
    if ($n -ge 1MB) { return ('{0:N1}M' -f ($n / 1MB)) }
    if ($n -ge 1KB) { return ('{0:N1}K' -f ($n / 1KB)) }
    return ('{0}B' -f $n)
}

function global:Show-PoshLs([string[]]$Paths, [bool]$All, [bool]$Long) {
    $esc = $global:PoshEsc
    $reset = "$esc[0m"
    if (-not $Paths -or $Paths.Count -eq 0) { $Paths = @('.') }
    foreach ($p in $Paths) {
        if ($Paths.Count -gt 1) { Write-Host ("{0}:" -f $p) }
        if (-not (Test-Path -Path $p)) { Write-Host "ls: cannot access '$p': No such file or directory" -ForegroundColor Red; continue }
        $items = @(Get-ChildItem -Path $p -Force:$All -ErrorAction SilentlyContinue |
                   Sort-Object @{Expression={ -not $_.PSIsContainer }}, Name)
        if ($items.Count -eq 0) { continue }

        if ($Long) {
            foreach ($i in $items) {
                $m = PoshLsEntry $i
                $size = if ($i.PSIsContainer) { '-' } else { PoshSize $i.Length }
                $bold = if ($i.PSIsContainer) { "$esc[1m" } else { '' }
                $line = (PoshFg '#4da3ff') + $i.Mode.PadRight(7) + (PoshFg '#3ddc84') + $size.PadLeft(8) + '  ' +
                        (PoshFg '#ffd93d') + $i.LastWriteTime.ToString('MMM dd HH:mm') + '  ' +
                        $bold + (PoshFg $m[1]) + [char]$m[0] + ' ' + $i.Name + $reset
                Write-Host $line
            }
        } else {
            $entries = @()
            $maxLen = 0
            foreach ($i in $items) {
                $m = PoshLsEntry $i
                $text = ([string][char]$m[0]) + ' ' + $i.Name
                $bold = if ($i.PSIsContainer) { "$esc[1m" } else { '' }
                $entries += ,@(($bold + (PoshFg $m[1]) + $text + $reset), $text.Length)
                if ($text.Length -gt $maxLen) { $maxLen = $text.Length }
            }
            $width = $Host.UI.RawUI.WindowSize.Width
            if (-not $width -or $width -lt 20) { $width = 120 }
            $colw = $maxLen + 3
            $cols = [Math]::Max(1, [Math]::Floor($width / $colw))
            $rows = [Math]::Ceiling($entries.Count / $cols)
            for ($r = 0; $r -lt $rows; $r++) {
                $sb = New-Object System.Text.StringBuilder
                for ($c = 0; $c -lt $cols; $c++) {
                    $idx = $c * $rows + $r
                    if ($idx -lt $entries.Count) {
                        [void]$sb.Append($entries[$idx][0]).Append(' ' * ($colw - $entries[$idx][1]))
                    }
                }
                Write-Host $sb.ToString()
            }
        }
    }
}

Remove-Item Alias:ls -Force -ErrorAction SilentlyContinue
function global:ls {
    $all = $false; $long = $false; $paths = @()
    foreach ($x in $args) {
        if ("$x" -match '^-{1,2}[A-Za-z]+$') {
            $f = "$x".TrimStart('-').ToLower()
            if ($f -eq 'force') { $all = $true }
            elseif ($f -match '^[lah]+$') { if ($f.Contains('a')) { $all = $true }; if ($f.Contains('l')) { $long = $true } }
        } else { $paths += "$x" }
    }
    Show-PoshLs $paths $all $long
}
function global:ll { ls -l -a @args }
function global:la { ls -a @args }
'''
assert PS_LS.isascii()

def write_ls_script():
    THEME_DIR.mkdir(parents=True, exist_ok=True)
    path = THEME_DIR / "ls-icons.ps1"
    path.write_text(PS_LS, encoding="utf-8")
    ok(f"Icon file-listing script saved -> {path}")
    return path



PS_KALI = r'''# Kali-style shell behaviour for PowerShell. Generated by setup_terminal_theme.py
#  - grey history suggestions, syntax colours, prefix history search, tab menu
#  - LIVE command check: the command word turns RED while it is not a real command
#    (ptyhno -> red) and GREEN as soon as it is valid (python -> green)
try { Import-Module PSReadLine -ErrorAction Stop } catch { return }
$psrl = (Get-Module PSReadLine).Version
$esc = [char]27
try { Set-PSReadLineOption -BellStyle None -HistoryNoDuplicates -MaximumHistoryCount 10000 } catch {}
if ($psrl -ge [version]'2.1.0') {
    try { Set-PSReadLineOption -PredictionSource History } catch {}
    try { Set-PSReadLineOption -PredictionViewStyle InlineView } catch {}
    try { Set-PSReadLineOption -Colors @{ InlinePrediction = "$esc[38;5;244m" } } catch {}
}
$kali = @{ Parameter='Cyan'; String='Yellow'; Operator='Magenta'; Variable='Cyan';
           Number='Yellow'; Type='Blue'; Comment='DarkGray'; Keyword='Blue'; Member='White';
           Error='Red'; Default='White' }
foreach ($k in $kali.Keys) { try { Set-PSReadLineOption -Colors @{ $k = $kali[$k] } } catch {} }

# ---------- live red / green command word ----------
$global:PoshGreen = "$esc[92m"
$global:PoshRed   = "$esc[91m"
$global:PoshCurCmdColor = ''
$global:PoshCmdCache = @{}
$global:PoshKeywords = @('if','elseif','else','foreach','for','while','do','switch','function','filter','try','catch','finally','throw','return','break','continue','param','begin','process','end','trap','until','using','class','enum','exit','data','in','from')

function global:PoshCmdOk([string]$line) {
    $t = $line.TrimStart()
    if ($t.Length -eq 0) { return $true }
    $tok = ($t -split '\s+', 2)[0]
    $first = $tok[0]
    if (('$','&','(','{','[','"',[char]39,'@','!','#','-') -contains [string]$first -or [char]::IsDigit($first)) { return $true }
    if ($tok -match '[\\/]' -or $tok.StartsWith('.') -or $tok.StartsWith('~')) {
        $p = $tok
        if ($p.StartsWith('~')) { $p = $HOME + $p.Substring(1) }
        return [bool](Test-Path -LiteralPath $p -ErrorAction SilentlyContinue)
    }
    if ($global:PoshCmdCache.ContainsKey($tok)) { return $global:PoshCmdCache[$tok] }
    $ok = $false
    if ($global:PoshKeywords -contains $tok.ToLower()) { $ok = $true }
    else { $ok = [bool](Get-Command -Name $tok -ErrorAction SilentlyContinue) }
    $global:PoshCmdCache[$tok] = $ok
    return $ok
}

function global:PoshApplyColor([string]$line) {
    $c = if (PoshCmdOk $line) { $global:PoshGreen } else { $global:PoshRed }
    if ($c -ne $global:PoshCurCmdColor) {
        $global:PoshCurCmdColor = $c
        try { Set-PSReadLineOption -Colors @{ Command = $c } } catch {}
    }
}

function global:PoshAfter {
    $line = $null; $cur = $null
    [Microsoft.PowerShell.PSConsoleReadLine]::GetBufferState([ref]$line, [ref]$cur)
    PoshApplyColor $line
}

$global:PoshCharHandler = {
    param($key, $arg)
    $line = $null; $cur = $null
    [Microsoft.PowerShell.PSConsoleReadLine]::GetBufferState([ref]$line, [ref]$cur)
    $ch = [string]$key.KeyChar
    PoshApplyColor ($line.Insert($cur, $ch))
    [Microsoft.PowerShell.PSConsoleReadLine]::Insert($ch)
}
foreach ($i in 32..126) {
    $c = [char]$i
    if ($c -eq ',' -or $c -eq '+') { continue }
    $chord = if ($c -eq ' ') { 'Spacebar' } else { [string]$c }
    try { Set-PSReadLineKeyHandler -Chord $chord -ScriptBlock $global:PoshCharHandler } catch {}
}

try {
    Set-PSReadLineKeyHandler -Key Backspace -ScriptBlock {
        $line = $null; $cur = $null
        [Microsoft.PowerShell.PSConsoleReadLine]::GetBufferState([ref]$line, [ref]$cur)
        if ($cur -gt 0) { PoshApplyColor ($line.Remove($cur - 1, 1)) }
        [Microsoft.PowerShell.PSConsoleReadLine]::BackwardDeleteChar()
    }
    Set-PSReadLineKeyHandler -Key Delete -ScriptBlock {
        $line = $null; $cur = $null
        [Microsoft.PowerShell.PSConsoleReadLine]::GetBufferState([ref]$line, [ref]$cur)
        if ($cur -lt $line.Length) { PoshApplyColor ($line.Remove($cur, 1)) }
        [Microsoft.PowerShell.PSConsoleReadLine]::DeleteChar()
    }
    Set-PSReadLineKeyHandler -Key UpArrow -ScriptBlock {
        [Microsoft.PowerShell.PSConsoleReadLine]::HistorySearchBackward(); PoshAfter }
    Set-PSReadLineKeyHandler -Key DownArrow -ScriptBlock {
        [Microsoft.PowerShell.PSConsoleReadLine]::HistorySearchForward(); PoshAfter }
    Set-PSReadLineKeyHandler -Key Tab -ScriptBlock {
        [Microsoft.PowerShell.PSConsoleReadLine]::MenuComplete(); PoshAfter }
    Set-PSReadLineKeyHandler -Key RightArrow -ScriptBlock {
        [Microsoft.PowerShell.PSConsoleReadLine]::ForwardChar(); PoshAfter }
    Set-PSReadLineKeyHandler -Key Ctrl+v -ScriptBlock {
        [Microsoft.PowerShell.PSConsoleReadLine]::Paste(); PoshAfter }
    Set-PSReadLineKeyHandler -Key Enter -ScriptBlock {
        $global:PoshCmdCache.Clear()
        [Microsoft.PowerShell.PSConsoleReadLine]::AcceptLine() }
} catch {}
'''
assert PS_KALI.isascii()

def write_kali_script():
    THEME_DIR.mkdir(parents=True, exist_ok=True)
    path = THEME_DIR / "kali-shell.ps1"
    path.write_text(PS_KALI, encoding="utf-8")
    ok(f"Kali-style shell script saved -> {path}")
    return path

def install_psreadline():
    """Windows PowerShell 5.1 ships PSReadLine 2.0 (no suggestions). Install a newer one."""
    if not (WIN and shutil.which("powershell")):
        return
    say("Installing PSReadLine (history suggestions like Kali)…")
    ps = ("[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; "
          "if (-not (Get-Module -ListAvailable PSReadLine | Where-Object {$_.Version -ge [version]'2.2.0'})) { "
          "Install-PackageProvider -Name NuGet -MinimumVersion 2.8.5.201 -Force -Scope CurrentUser | Out-Null; "
          "Install-Module PSReadLine -Scope CurrentUser -Force -AllowClobber -SkipPublisherCheck }")
    if run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps]):
        ok("PSReadLine ready")
    else:
        warn("Could not install PSReadLine. Run in PowerShell: Install-Module PSReadLine -Force -Scope CurrentUser")

# ───────────────────────── Shell wiring ─────────────────────────
def inject(file: Path, body: str):
    file.parent.mkdir(parents=True, exist_ok=True)
    text = file.read_text(encoding="utf-8", errors="ignore") if file.exists() else ""
    text = re.sub(rf"\n?{re.escape(MARK_START)}.*?{re.escape(MARK_END)}\n?", "\n", text, flags=re.S)
    text = text.rstrip() + f"\n\n{MARK_START}\n{body.strip()}\n{MARK_END}\n"
    file.write_text(text, encoding="utf-8")
    ok(f"Configured {file}")

def ps_profile(exe):
    try:
        out = subprocess.run([exe, "-NoProfile", "-Command", "Write-Output $PROFILE"],
                             capture_output=True, text=True).stdout.strip()
        return Path(out) if out else None
    except OSError:
        return None

def configure_shells(omp, theme: Path, eza: bool):
    omp_dir = str(Path(omp).parent)
    t = str(theme)
    done = 0
    posix_alias = ("alias ls='eza --icons --group-directories-first'\n"
                   "alias ll='eza -lah --icons --git --group-directories-first'\n"
                   "alias tree='eza --tree --icons'\n") if eza else ""

    for sh, rc in (("bash", HOME / ".bashrc"), ("zsh", HOME / ".zshrc")):
        if shutil.which(sh) or rc.exists():
            body = (f'export PATH="{omp_dir}:$PATH"\n'
                    f'eval "$(oh-my-posh init {sh} --config \'{t}\')"\n' + posix_alias)
            inject(rc, body); done += 1

    if shutil.which("fish"):
        body = (f'fish_add_path "{omp_dir}"\n'
                f'oh-my-posh init fish --config \'{t}\' | source\n' +
                posix_alias.replace("alias ls='", "alias ls '").replace("alias ll='", "alias ll '")
                .replace("alias tree='", "alias tree '").replace("'\n", "'\n"))
        inject(HOME / ".config/fish/config.fish", body); done += 1

    for exe in ("pwsh", "powershell"):
        if shutil.which(exe):
            prof = ps_profile(exe)
            if prof:
                body = (f'oh-my-posh init pwsh --config "{t}" | Invoke-Expression\n'
                        f'. "{write_ls_script()}"\n'
                        f'. "{write_kali_script()}"\n')
                inject(prof, body); done += 1
                if WIN and exe == "powershell":
                    run([exe, "-NoProfile", "-Command",
                         "Set-ExecutionPolicy -Scope CurrentUser RemoteSigned -Force"])
    if not done:
        warn("No supported shell found (bash/zsh/fish/PowerShell).")

# ───────────────────────── Menu ─────────────────────────
def theme_list():
    items = [(k, v[0]) for k, v in SOLID.items()]
    items += [(k, v["label"]) for k, v in PALETTES.items()]
    items += [(k, f"{v:<18} - built-in Oh My Posh theme") for k, v in BUILTIN.items()]
    return items

def kind_tag(key):
    if key in SOLID:
        return f"{G}[one-colour]{X}"
    if key in PALETTES:
        return f"{M}[multicolour]{X}"
    return f"{C}[built-in]{X}"

def choose_theme(arg):
    items = theme_list()
    if arg is None:
        print(f"\n{B}{M}  ╔══════════════════════════════════════╗")
        print(f"  ║   OH MY POSH · HACKER THEME SETUP    ║")
        print(f"  ╚══════════════════════════════════════╝{X}\n")
        for i, (key, label) in enumerate(items, 1):
            print(f"  {Y}{i:>2}{X}) {label}  {kind_tag(key)}")
        print()
    while True:
        raw = str(arg) if arg is not None else input(f"{B}Pick a theme number [1]: {X}").strip() or "1"
        if raw.isdigit() and 1 <= int(raw) <= len(items):
            return items[int(raw) - 1][0]
        say("Invalid choice, try again.", R)
        arg = None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", type=int, help="theme number (skips the menu)")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--no-font", action="store_true", help="skip Nerd Font install")
    ap.add_argument("--no-eza", action="store_true", help="skip eza (file icons in ls)")
    a = ap.parse_args()

    if a.list:
        for i, (_, l) in enumerate(theme_list(), 1):
            print(f"{i:>2}) {l}")
        return

    key = choose_theme(a.theme)
    omp = install_omp()
    if not a.no_font:
        install_font(omp)
    eza = False if (a.no_eza or WIN) else install_eza()
    install_psreadline()
    theme = write_theme(key)
    configure_shells(omp, theme, eza)

    say("\nAll done! 🎉", G)
    say(f"  1. Set your terminal font to '{FONT} Nerd Font' (Settings → Profiles → Appearance).")
    say("  2. Restart your terminal. Re-run this script anytime to switch themes.")
    say("  3. Type a command you used before: a grey suggestion appears - press → (right arrow) to accept it.")
    say("  4. Typing a wrong command (e.g. ptyhno) shows it in RED; a valid one (python) shows GREEN.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled.")
