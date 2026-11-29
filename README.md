<p align="center">
  <img src="banner.png" alt="Ransack" width="100%">
</p>

<h1 align="center">Ransack</h1>
<p align="center"><i>Web recon GUI for redteam: fuzzing hidden paths with ffuf and gobuster.</i></p>

<p align="center">
  <img src="https://img.shields.io/badge/python_3.8+-e11d48?style=for-the-badge">
  <img src="https://img.shields.io/badge/platform_linux_(kali)-e11d48?style=for-the-badge">
  <img src="https://img.shields.io/badge/engines_ffuf_%7C_gobuster-e11d48?style=for-the-badge">
  <img src="https://img.shields.io/badge/license_MIT-e11d48?style=for-the-badge">
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/🇬🇧_English-e11d48?style=for-the-badge"></a>
  <a href="README.es.md"><img src="https://img.shields.io/badge/🇪🇸_Español-1a1a1a?style=for-the-badge"></a>
</p>

<p align="center">
  <a href="#what-is-it"><img src="https://img.shields.io/badge/what_is_it-1a1a1a?style=for-the-badge"></a>
  <a href="#installation"><img src="https://img.shields.io/badge/installation-1a1a1a?style=for-the-badge"></a>
  <a href="#usage"><img src="https://img.shields.io/badge/usage-1a1a1a?style=for-the-badge"></a>
  <a href="#settings"><img src="https://img.shields.io/badge/settings-1a1a1a?style=for-the-badge"></a>
  <a href="#architecture"><img src="https://img.shields.io/badge/architecture-1a1a1a?style=for-the-badge"></a>
  <a href="#limitations"><img src="https://img.shields.io/badge/limitations-1a1a1a?style=for-the-badge"></a>
</p>

<br>

<a id="what-is-it"></a>
## 📋 What is it

**Ransack** is a desktop GUI for the web recon phase of a pentest: give it a
URL, it launches `ffuf` or `gobuster` against it with a wordlist, and shows
you in a live table which routes/files actually exist on that server even
if they're not linked anywhere visible (admin panels, backups, forgotten
config files...).

> It doesn't invent a new fuzzing technique — it uses the same tools
> everyone already uses. What it adds is the layer around it: seeing it in
> a sortable, filterable table instead of text scrolling by in a terminal,
> switching engines without remembering each one's syntax, and having it
> highlight only the findings actually worth looking at first.

It's a sibling project to **ExploitRadar** (automated nmap triage) — used
independently or chained together: ExploitRadar finds the open 80/443
port → Ransack digs into what that web server is hiding. Check it out
here: **👉 [github.com/Cld3r0n/ExploitRadar](https://github.com/Cld3r0n/ExploitRadar)**

<p align="center">
  <img src="capturas/portada.png" alt="Ransack just opened" width="85%">
  <br><sub><b>This is how it opens — no waiting, no terminal needed</b></sub>
</p>

## 🚀 What it does

- Scan a URL straight from the GUI, with two swappable engines: **ffuf**
  (more flexible and faster, the default) and **gobuster** (alternative,
  with its own modes).
- Live results in a table with color-coded HTTP status (200 green,
  301/302 blue, 403 orange, 5xx red).
- Quick filters by status family (2xx/3xx/4xx/5xx) and sortable columns
  (click a header to sort).
- **Stop a scan halfway** with one click (the Scan button itself turns
  into Stop) — no need to wait for it to finish or time out.
- **Automatic detection of interesting findings**: paths like `.git`,
  `.env`, admin panels, backups or config files get flagged with a badge
  and an explanation of why they matter — a dedicated filter ("⚑
  Flagged") groups them apart from the rest.
- Buttons to **open** any result in your real browser, or **copy** it to
  the clipboard.
- **Exports a report** in Markdown with the flagged findings first and
  the full table after, ready to attach to a pentest report.
- Its own window, without the generic desktop-app look: custom title bar,
  icon, drag/resize and maximize, all built by hand.

<p align="center">
  <img src="capturas/escaneo.png" alt="Ransack scanning Metasploitable2" width="100%">
  <br><sub><b>Real scan against Metasploitable2 — the red-flagged findings are high risk</b></sub>
</p>

## 📊 How is this different from doing it by hand?

| Task | By hand | With Ransack |
|---|---|---|
| Run ffuf/gobuster and read the output | Remember each one's exact syntax, read JSON or plain text | ✅ one click, already sorted and color-coded |
| Know which findings actually matter | Review every path by eye | ✅ flagged automatically with the reason explained |
| Change wordlist or engine | Edit the command by hand every time | ✅ dropdowns in Settings |
| Open a finding in the browser | Copy the URL and paste it elsewhere | ✅ one button |
| Save findings for the report | Copy/paste from the terminal by hand | ✅ `.md` report generated with one click |

<a id="installation"></a>
## ⚙️ Installation

> **Built for Kali Linux** (or similar), which already ships Python3/GTK3
> out of the box. In both options below, the installer handles everything
> else (`ffuf`, `gobuster`, `pywebview`...).

### Option A — As a regular app, no terminal afterwards (recommended)

```bash
git clone https://github.com/Cld3r0n/Ransack.git
cd Ransack
chmod +x install.sh
./install.sh
```

This installs any missing dependencies, generates the icon, and registers
Ransack in Kali's application menu. From then on, just find it by name and
open it with a click, forever, without touching the terminal again.

<p align="center">
  <img src="capturas/ajustes.png" alt="Ransack settings panel" width="85%">
  <br><sub><b>Engine, wordlist, threads and timeout — all from the window itself</b></sub>
</p>

### Option B — Clone and run with Python

If you'd rather launch it from a terminal every time, without going
through the application menu:

```bash
git clone https://github.com/Cld3r0n/Ransack.git
cd Ransack
pip install --user --break-system-packages -r requirements.txt
sudo apt install -y ffuf gobuster
python3 ransack_app.py
```

Both options run the exact same app — the only difference is how you
open it afterwards.

<a id="usage"></a>
## 🧭 Usage

1. Type the target URL at the top (with or without `http(s)://`; if you
   don't include `FUZZ` in the path, it's appended automatically).
2. Click **Scan**. The window doesn't freeze while the engine works, and
   you can **stop it** halfway by clicking the same button.
3. Check the table: use the quick filters (2xx/3xx/4xx/5xx/⚑ Flagged) or
   click a column header to sort.
4. Hover over a ⚑ badge to see why that finding got flagged.
5. Use **Open**/**Copy** on any row to dig into it further.
6. When you're done, click the export icon — a dialog opens to choose
   where to save the `.md` report.

<a id="settings"></a>
## 🔧 Settings

Everything is saved to `~/.config/ransack/config.json` and persists
between sessions.

| Setting | What it is | Notes |
|---|---|---|
| **Engine** | Which tool actually does the fuzzing underneath: ffuf or gobuster | With the same wordlist and target, both find the same thing — the difference is speed, flexibility (ffuf can fuzz any part of the request, not just the path), and gobuster having other modes (subdomains, vhosts) not used here |
| **Wordlist** | The word list tested as paths | Dropdown with two already installed on Kali by default (`dirb/common.txt` fast, `dirb/big.txt` thorough) + "Custom" to type any other path (e.g. if you install SecLists). It's the same wordlist for any engine, it doesn't change between ffuf and gobuster |
| **Threads** | How many requests the engine sends in parallel | More threads = faster scan but more aggressive (can overload the target or trigger a WAF/IDS); fewer threads = slower but more discreet |
| **Timeout** | Max seconds Ransack waits before cancelling a stuck scan | Raise it if you're using a very large wordlist or the target responds slowly |

Changing a setting **doesn't affect a scan already in progress** — the
external engine already launched with whatever values were set at that
moment; the change only applies to the next scan you run.

<a id="architecture"></a>
## 🧩 Architecture

| File | What it does |
|---|---|
| `config.py` | Persistent settings (engine, wordlist, threads, timeout) |
| `scan_engine.py` | Actually launches ffuf/gobuster, normalizes their output to the same format, and allows cancelling them mid-scan |
| `recommendations.py` | Detects patterns of interest in found paths and flags them |
| `report.py` | Puts the findings together into a `.md` report |
| `ransack_app.py` | Orchestrator — the `Api` class that connects everything to the interface |
| `ui/index.html` | The whole interface (HTML/CSS/JS with pywebview) |
| `install.sh` | Installs dependencies + icon + menu entry, in one go |

<a id="limitations"></a>
## ⚠️ Limitations

- Scanning is always manual, one at a time — no queue or scheduling.
- No automatic recursion (if it finds `/admin/`, it won't fuzz inside
  that folder on its own) — you'd need to launch a second scan pointing
  there.
- The interesting-findings detection is a list of known patterns, not a
  real vulnerability analysis — it's a shortcut for prioritizing, not a
  security verdict.
- dirsearch isn't included as a third engine on purpose: its JSON output
  has changed shape across versions, and I'd rather not risk guessing the
  parser without being able to test it live.
- Built and tested against lab machines (Metasploitable2); always use it
  in environments you're authorized to test.

## 📄 License

MIT — use, copy and modify as you like, with attribution.
