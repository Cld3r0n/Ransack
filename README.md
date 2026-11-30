<p align="center">
  <img src="banner.png" alt="Ransack" width="100%">
</p>

<h1 align="center">Ransack</h1>
<p align="center"><i>Web recon GUI for redteam: hidden paths, virtual hosts and technologies, with ffuf and gobuster.</i></p>

<p align="center">
  <img src="https://img.shields.io/badge/version-1.1-e11d48?style=for-the-badge">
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

**Ransack** is a desktop GUI for the web recon phase of a pentest. Give it a
URL and pick what you want to find:

- **Paths**: launches `ffuf` or `gobuster` with a wordlist and shows you in
  a live table which routes/files actually exist on that server even if
  they're not linked anywhere visible (admin panels, backups, forgotten
  config files...).
- **Vhosts**: other websites hidden on the same server (`dev.target.htb`,
  `admin.target.htb`...), with `gobuster vhost`.
- **Technologies**: what software and versions run behind the site
  (Apache 2.2.8, PHP 5.2, WordPress...), Wappalyzer-style, and the
  `searchsploit` command ready to copy for each exposed version.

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

## 🆕 What's new in v1.1

Suggested by the community in the comments of the launch post, thanks! 🙌

- **Vhosts mode** (`gobuster vhost`): finds other websites served by the
  same server, and flags the juicy ones (`dev`, `staging`, `admin`,
  `jenkins`, `git`...).
- **Technologies mode**, Wappalyzer-style: identifies server, language,
  OS, CMS and libraries from what the site already says about itself
  (`Server` and `X-Powered-By` headers, cookies like `PHPSESSID`, the
  `generator` meta tag, the scripts it loads). Every exposed version comes
  with its `searchsploit` command ready to copy, and CMSs with their own
  scanner (WordPress → `wpscan`, Joomla → `joomscan`...) are flagged with
  the next step. It's built into Ransack, with a single request that takes
  well under a second: `whatweb` was tested first, but the version shipped
  with Kali (0.6.4) got stuck at 100% CPU without even connecting and froze
  the whole machine, and Wappalyzer stopped being open source in 2023.
- **Security fix**: data returned by the scanned server (redirects,
  titles, versions) is now always escaped before being shown, so a
  malicious target can't inject code into Ransack's window.

## 🚀 What it does

- Three modes in one window: **Paths**, **Vhosts** and **Technologies**,
  switched with one click next to the target field.
- In Paths mode, two swappable engines: **ffuf** (more flexible and
  faster, the default) and **gobuster** (alternative).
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

1. Pick the mode: **Paths**, **Vhosts** or **Technologies**.
2. Type the target URL at the top. In Paths mode, if you don't include
   `FUZZ` in the path, it's appended automatically. Vhosts mode needs a
   domain name (e.g. `http://target.htb`), not an IP.
3. Click **Scan**. The window doesn't freeze while the engine works, and
   you can **stop it** halfway by clicking the same button.
4. Check the table: use the quick filters (2xx/3xx/4xx/5xx/⚑ Flagged) or
   click a column header to sort.
5. Hover over a ⚑ badge to see why that finding got flagged.
6. Use **Open**/**Copy** on any row to dig into it further (in
   Technologies mode, **Copy searchsploit**).
7. When you're done, click the export icon — a dialog opens to choose
   where to save the `.md` report.

### 🧭 Vhosts mode, step by step (if you've never done it)

A **virtual host (vhost)** is another website living on the same server
and IP, which only answers if you ask for it by its name (`dev.target.htb`,
`admin.target.htb`...). That's why this mode needs a **domain name, not an
IP**: if you give it an IP, Ransack warns you and doesn't run the scan.

Lab machines (HackTheBox, Metasploitable...) usually have no real domain
that your Kali can resolve, so you give them one yourself in `/etc/hosts`:

1. Add the machine's IP and a name of your choice (example with
   Metasploitable2 at `10.0.2.5`):
   ```bash
   echo "10.0.2.5 metasploitable.htb" | sudo tee -a /etc/hosts
   ```
   On HackTheBox, use the domain the machine itself shows (you often see
   it in a redirect when you open its IP in the browser).
2. Check that the name works:
   ```bash
   ping -c 2 metasploitable.htb
   ```
   If it replies, you're set.
3. In Ransack, pick **Vhosts**, type `http://metasploitable.htb` and
   click **Scan**.
4. Each vhost found is a new website to investigate: add it to
   `/etc/hosts` too (`10.0.2.5 dev.metasploitable.htb`) and scan it in
   **Paths** and **Technologies** mode.

> **0 vhosts found isn't an error**: it just means that server only hosts
> one website (that's the case with Metasploitable2). By default this
> mode tries ~150 typical subdomains (`dev`, `admin`, `staging`, `api`...);
> for a deeper search, use a bigger subdomain list, like SecLists'
> `subdomains-top1million-5000.txt` (Settings → Wordlist → Custom).

<a id="settings"></a>
## 🔧 Settings

Everything is saved to `~/.config/ransack/config.json` and persists
between sessions.

| Setting | What it is | Notes |
|---|---|---|
| **Engine** | Which tool does the fuzzing underneath in **Paths** mode: ffuf or gobuster | With the same wordlist and target, both find the same thing — the difference is speed and flexibility (ffuf can fuzz any part of the request, not just the path). Vhosts mode always uses `gobuster vhost`, and Technologies uses Ransack's own detection |
| **Wordlist** | The word list tested as paths (and as subdomains in Vhosts mode) | Dropdown with two already installed on Kali by default (`dirb/common.txt` fast, `dirb/big.txt` thorough) + "Custom" to type any other path. In **Vhosts** mode, if you keep one of the dirb lists (they're path lists, not subdomain lists), Ransack uses its own short list instead: `wordlists/vhosts-comunes.txt`, ~150 typical subdomains, done in seconds. Pick "Custom" to use a bigger one, like SecLists' `subdomains-top1million-5000.txt` |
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
| `scan_engine.py` | Actually launches ffuf and gobuster (dir and vhost), detects technologies, normalizes the output, and allows cancelling scans mid-way |
| `recommendations.py` | Detects patterns of interest in found paths, vhosts and technologies, and flags them |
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
- Vhosts mode needs a domain name; if it doesn't resolve (typical on
  HackTheBox), add it to `/etc/hosts` first.
- Technologies mode makes a single request to the main page: it only sees
  what the site reveals there (headers, cookies, code). A site that hides
  its versions won't show them.
- dirsearch isn't included as a third engine on purpose: its JSON output
  has changed shape across versions, and I'd rather not risk guessing the
  parser without being able to test it live.
- Built and tested against lab machines (Metasploitable2); always use it
  in environments you're authorized to test.

## 📄 License

MIT — use, copy and modify as you like, with attribution.
