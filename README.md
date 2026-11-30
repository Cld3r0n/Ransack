<p align="center">
  <img src="banner.png" alt="Ransack" width="100%">
</p>

<h1 align="center">Ransack</h1>
<p align="center"><i>Web recon GUI for redteam: hidden paths, virtual hosts and technologies, in one window.</i></p>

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
  <a href="#whats-new"><img src="https://img.shields.io/badge/what's_new-1a1a1a?style=for-the-badge"></a>
  <a href="#installation"><img src="https://img.shields.io/badge/installation-1a1a1a?style=for-the-badge"></a>
  <a href="#usage"><img src="https://img.shields.io/badge/usage-1a1a1a?style=for-the-badge"></a>
  <a href="#settings"><img src="https://img.shields.io/badge/settings-1a1a1a?style=for-the-badge"></a>
  <a href="#limitations"><img src="https://img.shields.io/badge/limitations-1a1a1a?style=for-the-badge"></a>
</p>

<br>

<a id="what-is-it"></a>
## 📋 What is it

**Ransack** is a desktop app for the **web recon phase** of a pentest. You
give it a URL, choose what you want to find, and it shows you the results
in a live table, with the findings that actually matter already flagged.

It has three modes, switched with one click:

| Mode | What it finds | How |
|---|---|---|
| 🗂️ **Paths** | Files and folders that exist on the server even if nothing links to them: admin panels, backups, `.git`, `.env`, forgotten config files... | `ffuf` or `gobuster` with a wordlist |
| 🌐 **Vhosts** | Other websites hidden on the same server and IP, which only answer by name: `dev.target.htb`, `admin.target.htb`... | `gobuster vhost` |
| 🧬 **Technologies** | What software and versions run behind the site: Apache 2.2.8, PHP 5.2, WordPress 6.4... with the `searchsploit` command ready to copy | Built-in detection, Wappalyzer-style |

> It doesn't invent a new recon technique: it uses the same tools everyone
> already uses. What it adds is everything around them: a sortable,
> filterable table instead of text scrolling by in a terminal, no need to
> remember each tool's syntax, and a flag on what's worth looking at first,
> with the reason why. It's built with people starting out in redteam in
> mind.

It's a sibling project to **ExploitRadar** (automated nmap triage). They
work on their own or chained together: ExploitRadar finds the open 80/443
port → Ransack digs into what that web server is hiding.
**👉 [github.com/Cld3r0n/ExploitRadar](https://github.com/Cld3r0n/ExploitRadar)**

<p align="center">
  <img src="capturas/portada.png" alt="Ransack just opened" width="85%">
  <br><sub><b>This is how it opens: pick a mode, type a URL, hit Scan</b></sub>
</p>

<a id="whats-new"></a>
## 🆕 What's new in v1.1

Suggested by the community in the comments of the launch post. Thanks! 🙌

- **Vhosts mode**: finds other websites served by the same server and
  flags the juicy ones (`dev`, `staging`, `admin`, `jenkins`, `git`...).
  It ships with its own list of ~140 typical subdomains, so it takes
  seconds instead of minutes.
- **Technologies mode**, Wappalyzer-style: reads what the site already
  says about itself (`Server` and `X-Powered-By` headers, cookies like
  `PHPSESSID`, the `generator` meta tag, the scripts it loads). Each
  exposed version comes with its `searchsploit` command ready to copy, and
  CMSs with their own scanner get the next step flagged (WordPress →
  `wpscan`, Joomla → `joomscan`...).
- **Each mode remembers its last scan**: switch from Technologies to Paths
  and back without losing anything. The report exports whatever mode
  you're looking at.
- **If a scan times out, what was found isn't lost**: you get the partial
  results with a warning.
- **Security fix**: data returned by the scanned server (redirects,
  titles, versions) is always escaped before being shown, so a malicious
  target can't inject code into Ransack's window.

<details>
<summary><b>Why not whatweb or Wappalyzer?</b></summary>
<br>

`whatweb` was the first choice, but the version shipped with Kali (0.6.4)
got stuck at 100% CPU for minutes without even connecting to the target,
and froze the whole machine. Wappalyzer stopped being open source in 2023.
So Technologies mode is built into Ransack: a single HTTP request that
takes well under a second and has no extra dependencies.
</details>

## 🎬 See it in action

<p align="center">
  <img src="capturas/rutas.png" alt="Paths mode against Metasploitable2" width="100%">
  <br><sub><b>🗂️ Paths: real scan against Metasploitable2. Red flags are high-risk findings</b></sub>
</p>

<table>
<tr>
<td align="center" width="50%">
  <img src="capturas/vhosts.png" alt="Vhosts mode" width="100%">
  <br><sub><b>🌐 Vhosts: other websites on the same server</b></sub>
</td>
<td align="center" width="50%">
  <img src="capturas/tecnologias.png" alt="Technologies mode" width="100%">
  <br><sub><b>🧬 Technologies: versions with their searchsploit ready to copy</b></sub>
</td>
</tr>
</table>

## 🚀 Features

- **Three modes in one window**: Paths, Vhosts and Technologies.
- **Two engines in Paths mode**: **ffuf** (faster and more flexible, the
  default) and **gobuster**, switchable in Settings.
- **Color-coded HTTP status** (2xx green, 3xx blue, 4xx orange, 5xx red)
  and quick filters by status family.
- **Automatic flagging of interesting findings** with the reason why: in
  Paths (`.git`, `.env`, panels, backups, config files), in Vhosts (`dev`,
  `admin`, internal tools) and in Technologies (exposed versions, CMSs).
  The ⚑ Flagged filter shows only those.
- **Sortable columns**: click a header.
- **Stop a scan halfway** with the same button you started it with.
- **Open** any result in your real browser or **copy** it, with one click.
- **Markdown report** with the flagged findings first and the full table
  after, ready to attach to a pentest report.
- **Its own window**: custom title bar, icon, drag, resize and maximize.
- **Single instance**: it won't open twice by accident, and it doesn't
  leave processes running in the background when you close it.

## 📊 How is this different from doing it by hand?

| Task | By hand | With Ransack |
|---|---|---|
| Run ffuf/gobuster and read the output | Remember each one's exact syntax, read JSON or plain text | ✅ one click, sorted and color-coded |
| Find hidden vhosts | Build the `gobuster vhost` command and find a subdomain list | ✅ one click, list included |
| Know which versions are running | Read headers with curl, look at the page source | ✅ one click, with `searchsploit` ready |
| Know which findings actually matter | Review every result by eye | ✅ flagged automatically with the reason |
| Save findings for the report | Copy/paste from the terminal | ✅ `.md` report with one click |

<a id="installation"></a>
## ⚙️ Installation

> **Built for Kali Linux** (or similar), which already ships Python 3 and
> GTK3. The installer takes care of everything else (`ffuf`, `gobuster`,
> `pywebview`...).

### Option A: as a regular app (recommended)

```bash
git clone https://github.com/Cld3r0n/Ransack.git
cd Ransack
chmod +x install.sh
./install.sh
```

This installs any missing dependencies, generates the icon and registers
Ransack in Kali's application menu (under *01 - Reconnaissance*). From
then on, just search for "Ransack" and open it with a click, no terminal
needed.

### Option B: run it from the terminal

```bash
git clone https://github.com/Cld3r0n/Ransack.git
cd Ransack
pip install --user --break-system-packages -r requirements.txt
sudo apt install -y ffuf gobuster
python3 ransack_app.py
```

Both options run exactly the same app; the only difference is how you open
it afterwards.

<a id="usage"></a>
## 🧭 Usage

1. Pick the mode at the top: **Paths**, **Vhosts** or **Technologies**.
2. Type the target URL. In Paths mode, if you don't put `FUZZ` in the
   path, it's appended at the end automatically. Vhosts mode needs a
   domain name, not an IP (see below).
3. Click **Scan**. The window doesn't freeze while it works, and the same
   button turns into **Stop** if you want to cancel.
4. Check the table: use the quick filters (2xx/3xx/4xx/5xx/⚑ Flagged) or
   click a column header to sort.
5. Hover over a ⚑ flag to see why that finding was flagged.
6. Use **Open** / **Copy** on any row (in Technologies, **Copy
   searchsploit**) to keep digging.
7. Switch modes whenever you want: each one keeps its last scan.
8. When you're done, click the export icon and choose where to save the
   `.md` report of the mode you're looking at.

### 🌐 Vhosts mode, step by step (if you've never done it)

A **virtual host (vhost)** is another website living on the same server
and IP that only answers if you ask for it by name (`dev.target.htb`,
`admin.target.htb`...). That's why this mode needs a **domain name, not
an IP**: if you give it an IP, Ransack warns you and tells you what to do.

Lab machines (HackTheBox, Metasploitable...) usually don't have a domain
your Kali can resolve, so you give them one yourself in `/etc/hosts`:

1. Add the machine's IP and a name (example with Metasploitable2 at
   `10.0.2.5`):
   ```bash
   echo "10.0.2.5 metasploitable.htb" | sudo tee -a /etc/hosts
   ```
   On HackTheBox, use the domain the machine itself gives you (you often
   see it in a redirect when you open its IP in the browser).
2. Check that the name works:
   ```bash
   ping -c 2 metasploitable.htb
   ```
3. In Ransack, choose **Vhosts**, type `http://metasploitable.htb` and
   click **Scan**.
4. Every vhost found is a new website to investigate: add it to
   `/etc/hosts` too (`10.0.2.5 dev.metasploitable.htb`) and scan it in
   **Paths** and **Technologies** mode.

> **0 vhosts found is not an error**: it just means that server hosts a
> single website (that's the case with Metasploitable2).

<a id="settings"></a>
## 🔧 Settings

Saved in `~/.config/ransack/config.json` and kept between sessions.

| Setting | What it is | Notes |
|---|---|---|
| **Engine** | Which tool does the fuzzing in **Paths** mode: ffuf or gobuster | With the same wordlist and target, both find the same things; ffuf is faster and can fuzz any part of the request. Vhosts always uses `gobuster vhost`, and Technologies uses Ransack's own detection |
| **Wordlist** | The list of words tested | Two lists that come with Kali (`dirb/common.txt` fast, `dirb/big.txt` thorough) or "Custom" for any other. Those dirb lists are **paths**, not subdomains, so in Vhosts mode Ransack uses its own list instead (`wordlists/vhosts-comunes.txt`, ~140 typical subdomains). Pick "Custom" to use a bigger one, like SecLists' `subdomains-top1million-5000.txt` |
| **Threads** | How many requests are sent in parallel | More threads = faster but noisier (it can overload the target or trigger a WAF); fewer = slower but more discreet |
| **Timeout** | Max seconds before a scan is stopped | If it runs out, you still get what was found so far. Raise it for big wordlists or slow targets |

Changing a setting doesn't affect a scan already running; it applies to the
next one.

## 🧩 Architecture

| File | What it does |
|---|---|
| `ransack_app.py` | Orchestrator: the `Api` class that connects everything to the interface |
| `scan_engine.py` | Runs ffuf and gobuster (dir and vhost), detects technologies, normalizes the results and lets you cancel mid-scan |
| `recommendations.py` | Flags interesting paths, vhosts and technologies, with the reason |
| `report.py` | Builds the `.md` report for each mode |
| `config.py` | Persistent settings |
| `ui/index.html` | The whole interface (HTML/CSS/JS with pywebview) |
| `wordlists/vhosts-comunes.txt` | Short list of typical subdomains for Vhosts mode |
| `install.sh` | Installs dependencies, icon and menu entry in one go |

<a id="limitations"></a>
## ⚠️ Limitations

- One scan at a time, launched by hand: no queue or scheduling.
- No automatic recursion: if it finds `/admin/`, it won't fuzz inside it
  on its own. Launch a second scan pointing there.
- Flagging is based on known patterns, not on real vulnerability
  analysis: it helps you prioritize, it's not a security verdict.
- Vhosts mode needs a domain name; if it doesn't resolve, add it to
  `/etc/hosts` first.
- Technologies mode looks at the main page only (one request): a site that
  hides its versions won't reveal them.
- ffuf only writes its results at the end, so if it times out there are
  no partial results (gobuster does keep them).
- Built and tested against lab machines (Metasploitable2). Use it only on
  systems you're authorized to test.

## 📄 License

MIT: use, copy and modify it as you like, with attribution.
