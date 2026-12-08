
<div align="center">

# ⚡ Terminal Hacker Theme Setup (or) # Windows-Terminal-Customization

**Transform any boring terminal into a sleek, neon, Kali-inspired command center in one command.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Oh My Posh](https://img.shields.io/badge/Oh%20My%20Posh-v3-FF00FF?style=for-the-badge&logo=powershell&logoColor=white)](https://ohmyposh.dev/)
[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-00FF41?style=for-the-badge)]()
[![License](https://img.shields.io/badge/License-MIT-FFD93D?style=for-the-badge)]()

<br />

<!-- 🖼️ Drop your terminal screenshots below -->
<!-- ![Preview](assets/preview.png) -->

</div>

---

## 🔥 Why Use This?

Setting up a clean terminal usually takes an hour of installing fonts, editing JSON configs, and fixing shell profiles. **This single Python script does everything automatically in under a minute:**

- **🚀 True One-Shot Setup:** Automatically installs **Oh My Posh**, **JetBrainsMono Nerd Font**, **eza** (Linux/macOS), and **PSReadLine** (Windows).
- **⚡ Zero-Clutter Prompt:** Crisp single-line powerline design — no annoying clocks or execution timers.
- **🐍 Smart Python Detection:** Displays the Python icon *only* when a virtual environment is active.
- **🐉 Kali-Style PowerShell Superpowers:**
  - **Live Command Validation:** Commands turn **RED** while mistyped (`ptyhno`) and snap to **GREEN** the instant they are valid (`python`).
  - **Ghost History Predictions:** Grey inline suggestions from your command history — press `→` to accept.
  - **Icon-Powered File Listing:** Colour-coded `ls`, `ll`, and `la` with per-extension Nerd Font icons (`ls-icons.ps1`).
- **🔌 Multi-Shell Auto-Wiring:** Automatically detects and configures **PowerShell (`pwsh` / `powershell`)**, **Bash**, **Zsh**, and **Fish** cleanly without duplicating entries.

---

## 🎨 17 Curated Themes

### 🟢 One-Colour Hacker Bars
*Minimal single-accent powerline prompt — the entire bar flashes red automatically when a command fails.*

| # | Theme | Style | Accent |
| :-: | :--- | :--- | :-: |
| **1** | `hacker-green` | Kali-style neon green | `#2ee59d` |
| **2** | `hacker-blue` | Clean electric blue | `#4da3ff` |
| **3** | `hacker-yellow` | High-contrast warning yellow | `#ffcc00` |
| **4** | `hacker-frost` | Icy cyan frost | `#7fdbff` |
| **5** | `hacker-violet` | Vivid purple | `#b388ff` |

### 🌈 Multicolour Neon Palettes
| # | Theme | Vibe |
| :-: | :--- | :--- |
| **6** | `rainbow` | Red, green, yellow, blue, frost blue & violet |
| **7** | `matrix` | Terminal green on black (*Mr. Robot* vibes) |
| **8** | `cyber` | Hot pink, electric cyan & acid yellow |
| **9** | `synthwave` | Retro purple, pink & orange sunset |
| **10** | `dracula` | Vivid purple, pink & neon green |
| **11** | `kali` | Blood red & warning yellow on black |

### 📦 Built-in Oh My Posh Classics
*Downloaded automatically with clock and timer clutter stripped out.*

| # | Theme | Display Name |
| :-: | :--- | :--- |
| **12** | `night-owl` | Night Owl |
| **13** | `tokyonight_storm` | Tokyo Night Storm |
| **14** | `catppuccin_mocha` | Catppuccin Mocha |
| **15** | `multiverse-neon` | Multiverse Neon |
| **16** | `atomic` | Atomic |
| **17** | `powerlevel10k_rainbow` | Powerlevel10k Rainbow |

---

<img width="1413" height="876" alt="Mustang" src="https://github.com/user-attachments/assets/f8daa71c-355c-45c0-b7e6-cf0b0eeb7247" />


## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/jakkasarvanikuladeepadhitya-ui/Windows-Terminal-Customization.git
cd Windows-Terminal-Customization

# 2. Run the interactive setup
python setup_terminal_theme.py

