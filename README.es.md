<p align="center">
  <img src="banner-es.png" alt="Ransack" width="100%">
</p>

<h1 align="center">Ransack</h1>
<p align="center"><i>GUI de recon web para redteam: rutas ocultas, virtual hosts y tecnologías, con ffuf y gobuster.</i></p>

<p align="center">
  <img src="https://img.shields.io/badge/versión-1.1-e11d48?style=for-the-badge">
  <img src="https://img.shields.io/badge/python_3.8+-e11d48?style=for-the-badge">
  <img src="https://img.shields.io/badge/plataforma_linux_(kali)-e11d48?style=for-the-badge">
  <img src="https://img.shields.io/badge/motores_ffuf_%7C_gobuster-e11d48?style=for-the-badge">
  <img src="https://img.shields.io/badge/licencia_MIT-e11d48?style=for-the-badge">
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/🇬🇧_English-1a1a1a?style=for-the-badge"></a>
  <a href="README.es.md"><img src="https://img.shields.io/badge/🇪🇸_Español-e11d48?style=for-the-badge"></a>
</p>

<p align="center">
  <a href="#que-es"><img src="https://img.shields.io/badge/que_es-1a1a1a?style=for-the-badge"></a>
  <a href="#instalacion"><img src="https://img.shields.io/badge/instalacion-1a1a1a?style=for-the-badge"></a>
  <a href="#uso"><img src="https://img.shields.io/badge/uso-1a1a1a?style=for-the-badge"></a>
  <a href="#ajustes"><img src="https://img.shields.io/badge/ajustes-1a1a1a?style=for-the-badge"></a>
  <a href="#arquitectura"><img src="https://img.shields.io/badge/arquitectura-1a1a1a?style=for-the-badge"></a>
  <a href="#limitaciones"><img src="https://img.shields.io/badge/limitaciones-1a1a1a?style=for-the-badge"></a>
</p>

<br>

<a id="que-es"></a>
## 📋 Qué es

**Ransack** es una GUI de escritorio para la fase de reconocimiento web de un
pentest. Le das una URL y eliges qué quieres encontrar:

- **Rutas**: lanza `ffuf` o `gobuster` con una wordlist y te muestra en una
  tabla en vivo qué rutas/ficheros existen de verdad en ese servidor
  aunque no estén enlazados en ningún sitio visible (paneles de admin,
  backups, ficheros de configuración olvidados...).
- **Vhosts**: otras webs escondidas en el mismo servidor
  (`dev.objetivo.htb`, `admin.objetivo.htb`...), con `gobuster vhost`.
- **Tecnologías**: qué software y versiones hay detrás de la web (Apache
  2.2.8, PHP 5.2, WordPress...), al estilo Wappalyzer, y el comando
  `searchsploit` listo para copiar por cada versión expuesta.

> No inventa una técnica nueva de fuzzing — usa las mismas herramientas que
> ya usa todo el mundo. Lo que aporta es la capa alrededor: verlo en una
> tabla ordenable y filtrable en vez de texto desplazándose en la terminal,
> poder cambiar de motor sin acordarte de la sintaxis de cada uno, y que te
> destaque solo qué hallazgos merece la pena mirar primero.

Nace como proyecto hermano de **ExploitRadar** (triage automatizado con
nmap) — se usan de forma independiente o encadenados: ExploitRadar
encuentra el puerto 80/443 abierto → Ransack busca lo que esconde ese
servidor web. Puedes visitarlo aquí: **👉 [github.com/Cld3r0n/ExploitRadar](https://github.com/Cld3r0n/ExploitRadar)**

<p align="center">
  <img src="capturas/portada.png" alt="Ransack recién abierto" width="85%">
  <br><sub><b>Así se abre — sin esperar a nada, sin terminal de por medio</b></sub>
</p>

## 🆕 Novedades de la v1.1

Sugeridas por la comunidad en los comentarios del post de lanzamiento, ¡gracias! 🙌

- **Modo Vhosts** (`gobuster vhost`): encuentra otras webs servidas por el
  mismo servidor y marca las jugosas (`dev`, `staging`, `admin`,
  `jenkins`, `git`...).
- **Modo Tecnologías**, al estilo Wappalyzer: identifica servidor,
  lenguaje, sistema operativo, CMS y librerías a partir de lo que la propia
  web ya cuenta de sí misma (cabeceras `Server` y `X-Powered-By`, cookies
  como `PHPSESSID`, la etiqueta `generator`, los scripts que carga). Cada
  versión expuesta trae su comando `searchsploit` listo para copiar, y los
  CMS con escáner propio (WordPress → `wpscan`, Joomla → `joomscan`...) se
  marcan con el siguiente paso. Va integrado en Ransack, con una sola
  petición que tarda menos de un segundo: primero se probó `whatweb`, pero
  la versión de Kali (0.6.4) se quedaba al 100% de CPU sin llegar a
  conectar y colgaba la máquina entera, y Wappalyzer dejó de ser open
  source en 2023.
- **Arreglo de seguridad**: los datos que devuelve el servidor escaneado
  (redirecciones, títulos, versiones) ahora se escapan siempre antes de
  mostrarlos, para que un objetivo malicioso no pueda inyectar código en
  la ventana de Ransack.

## 🚀 Qué hace

- Tres modos en la misma ventana: **Rutas**, **Vhosts** y
  **Tecnologías**, que se cambian con un clic junto al campo del objetivo.
- En el modo Rutas, dos motores intercambiables: **ffuf** (más flexible y
  rápido, por defecto) y **gobuster** (alternativa).
- Resultados en vivo en una tabla con código de color por estado HTTP
  (200 verde, 301/302 azul, 403 naranja, 5xx rojo).
- Filtros rápidos por familia de código (2xx/3xx/4xx/5xx) y por columna
  (ordena haciendo clic en la cabecera).
- **Detener un escaneo a mitad** con un clic (el propio botón de Escanear
  se convierte en Detener) — sin esperar a que acabe o salte el timeout.
- **Detección automática de hallazgos interesantes**: rutas como `.git`,
  `.env`, paneles de administración, backups o ficheros de configuración se
  marcan con una banderita y una explicación de por qué importan — un
  filtro propio ("⚑ Destacados") las agrupa aparte del resto.
- Botón para **abrir** cualquier resultado en tu navegador real, o
  **copiarlo** al portapapeles.
- **Exporta un informe** en Markdown con los hallazgos destacados primero y
  la tabla completa después, listo para adjuntar a un reporte de pentest.
- Ventana propia, sin el aspecto genérico de una app de escritorio: barra de
  título, icono, mover/redimensionar y maximizar, todo hecho a medida.

<p align="center">
  <img src="capturas/escaneo.png" alt="Ransack con un escaneo real contra Metasploitable2" width="100%">
  <br><sub><b>Escaneo real contra Metasploitable2 — los hallazgos con banderita roja son de riesgo alto</b></sub>
</p>

## 📊 ¿En qué se diferencia de hacerlo a mano?

| Tarea | A mano | Con Ransack |
|---|---|---|
| Lanzar ffuf/gobuster y leer el resultado | Recordar la sintaxis exacta de cada uno, leer JSON o texto plano | ✅ un clic, tabla ya ordenada y con colores |
| Saber qué hallazgos importan de verdad | Revisar ruta por ruta a ojo | ✅ se marcan solos con el motivo explicado |
| Cambiar de wordlist o de motor | Editar el comando a mano cada vez | ✅ desplegables en Ajustes |
| Abrir un hallazgo en el navegador | Copiar la URL y pegarla aparte | ✅ un botón |
| Guardar lo encontrado para el informe | Copiar/pegar de la terminal a mano | ✅ informe `.md` generado con un clic |

<a id="instalacion"></a>
## ⚙️ Instalación

> **Pensado para Kali Linux** (o similar), que ya trae Python3/GTK3 de
> serie. En ambas opciones de abajo, el propio instalador se encarga de
> todo lo demás (`ffuf`, `gobuster`, `pywebview`...).

### Opción A — Como una app normal, sin terminal después (recomendado)

```bash
git clone https://github.com/Cld3r0n/Ransack.git
cd Ransack
chmod +x install.sh
./install.sh
```

Esto instala todas las dependencias que falten, genera el icono, y
registra Ransack en el menú de aplicaciones de Kali. A partir de ahí,
búscalo por su nombre y ábrelo con un clic, para siempre, sin volver a
tocar la terminal.

<p align="center">
  <img src="capturas/ajustes.png" alt="Panel de ajustes de Ransack" width="85%">
  <br><sub><b>Motor, wordlist, hilos y timeout — todo desde la propia ventana</b></sub>
</p>

### Opción B — Clonar y ejecutar con Python

Si prefieres lanzarlo directo desde terminal cada vez, sin pasar por el
menú de aplicaciones:

```bash
git clone https://github.com/Cld3r0n/Ransack.git
cd Ransack
pip install --user --break-system-packages -r requirements.txt
sudo apt install -y ffuf gobuster
python3 ransack_app.py
```

Las dos opciones usan exactamente la misma app — la diferencia es solo
cómo la abres después.

<a id="uso"></a>
## 🧭 Uso

1. Elige el modo: **Rutas**, **Vhosts** o **Tecnologías**.
2. Escribe la URL objetivo arriba. En el modo Rutas, si no pones `FUZZ`
   en la ruta, se añade solo al final. El modo Vhosts necesita un nombre
   de dominio (ej. `http://objetivo.htb`), no una IP.
3. Dale a **Escanear**. La ventana no se bloquea mientras el motor
   trabaja, y puedes **detenerlo** a mitad pulsando el mismo botón.
4. Revisa la tabla: usa los filtros rápidos (2xx/3xx/4xx/5xx/⚑ Destacados) o
   haz clic en una cabecera de columna para ordenar.
5. Pasa el ratón por encima de una banderita ⚑ para ver por qué se marcó
   ese hallazgo.
6. Usa **Abrir**/**Copiar** en cualquier fila para investigarla más (en el
   modo Tecnologías, **Copiar searchsploit**).
7. Cuando termines, pulsa el icono de exportar — se abre un diálogo para
   elegir dónde guardar el informe `.md`.

### 🧭 Modo Vhosts, paso a paso (si nunca lo has hecho)

Un **virtual host (vhost)** es otra web que vive en el mismo servidor y la
misma IP, y que solo responde si la pides por su nombre
(`dev.objetivo.htb`, `admin.objetivo.htb`...). Por eso este modo necesita
un **nombre de dominio, no una IP**: si le das una IP, Ransack te avisa y
no lanza el escaneo.

Las máquinas de laboratorio (HackTheBox, Metasploitable...) no suelen
tener un dominio real que tu Kali sepa resolver, así que se lo das tú en
`/etc/hosts`:

1. Añade la IP de la máquina y un nombre que elijas (ejemplo con
   Metasploitable2 en `10.0.2.5`):
   ```bash
   echo "10.0.2.5 metasploitable.htb" | sudo tee -a /etc/hosts
   ```
   En HackTheBox, usa el dominio que te indica la propia máquina (muchas
   veces lo ves en una redirección al abrir su IP en el navegador).
2. Comprueba que el nombre funciona:
   ```bash
   ping -c 2 metasploitable.htb
   ```
   Si responde, ya está.
3. En Ransack, elige **Vhosts**, escribe `http://metasploitable.htb` y
   dale a **Escanear**.
4. Cada vhost que encuentre es una web nueva que investigar: añádelo
   también a `/etc/hosts` (`10.0.2.5 dev.metasploitable.htb`) y escanéalo
   en modo **Rutas** y **Tecnologías**.

> **0 vhosts encontrados no es un error**: solo significa que ese servidor
> tiene una única web (es el caso de Metasploitable2). Por defecto este
> modo prueba ~150 subdominios típicos (`dev`, `admin`, `staging`,
> `api`...); para una búsqueda más a fondo, usa una lista de subdominios
> más grande, como `subdomains-top1million-5000.txt` de SecLists (Ajustes
> → Wordlist → Personalizada).

<a id="ajustes"></a>
## 🔧 Ajustes

Todo se guarda en `~/.config/ransack/config.json` y se mantiene entre
sesiones.

| Ajuste | Qué es | Notas |
|---|---|---|
| **Motor** | Qué herramienta hace el fuzzing por debajo en el modo **Rutas**: ffuf o gobuster | Con la misma wordlist y objetivo, los dos encuentran lo mismo — la diferencia está en velocidad y flexibilidad (ffuf puede fuzzear cualquier parte de la petición, no solo la ruta). El modo Vhosts usa siempre `gobuster vhost`, y Tecnologías usa la detección propia de Ransack |
| **Wordlist** | El fichero de palabras que se prueba como ruta (y como subdominio en el modo Vhosts) | Desplegable con dos ya instaladas en Kali de serie (`dirb/common.txt` rápida, `dirb/big.txt` completa) + "Personalizada" para meter cualquier otra ruta a mano. En el modo **Vhosts**, si dejas una de las de dirb (son listas de rutas, no de subdominios), Ransack usa en su lugar su propia lista corta: `wordlists/vhosts-comunes.txt`, ~150 subdominios típicos, en segundos. Elige "Personalizada" para usar una más grande, como `subdomains-top1million-5000.txt` de SecLists |
| **Hilos** | Cuántas peticiones manda el motor en paralelo | Más hilos = escaneo más rápido pero más agresivo (puede saturar el objetivo o disparar un WAF/IDS); menos hilos = más lento pero más discreto |
| **Timeout** | Segundos máximos que espera Ransack antes de cancelar un escaneo colgado | Súbelo si usas una wordlist muy grande o el objetivo responde lento |

Cambiar un ajuste **no afecta a un escaneo ya en marcha** — el motor externo
ya se lanzó con los valores que tocaban en ese momento; el cambio solo se
aplica al siguiente escaneo que lances.

<a id="arquitectura"></a>
## 🧩 Arquitectura

| Archivo | Qué hace |
|---|---|
| `config.py` | Ajustes persistentes (motor, wordlist, hilos, timeout) |
| `scan_engine.py` | Lanza de verdad ffuf y gobuster (dir y vhost), detecta tecnologías, normaliza los resultados y permite cancelar a mitad |
| `recommendations.py` | Detecta patrones de interés en rutas, vhosts y tecnologías, y los marca |
| `report.py` | Junta los hallazgos en un informe `.md` |
| `ransack_app.py` | Orquestador — la clase `Api` que conecta todo con la interfaz |
| `ui/index.html` | La interfaz entera (HTML/CSS/JS con pywebview) |
| `install.sh` | Instala dependencias + icono + entrada de menú, de un tirón |

<a id="limitaciones"></a>
## ⚠️ Limitaciones

- El escaneo es siempre manual, uno por uno — no hay cola ni programación
  de escaneos.
- No hace recursividad automática (si encuentra `/admin/`, no vuelve a
  fuzzear dentro de esa carpeta solo) — tocaría lanzar un segundo escaneo
  apuntando ahí.
- La detección de hallazgos interesantes es una lista de patrones conocidos,
  no un análisis real de vulnerabilidades — es un atajo para priorizar,
  no un veredicto de seguridad.
- El modo Vhosts necesita un nombre de dominio; si no resuelve (lo típico
  en HackTheBox), añádelo antes a `/etc/hosts`.
- El modo Tecnologías hace una sola petición a la página principal: solo
  ve lo que la web revela ahí (cabeceras, cookies, código). Una web que
  oculta sus versiones no las va a enseñar.
- dirsearch no está como tercer motor a propósito: su salida JSON cambia
  de forma entre versiones y prefiero no arriesgarme a adivinar el parser.
- Pensado y probado contra máquinas de laboratorio (Metasploitable2);
  úsalo siempre en entornos para los que tengas autorización.

## 📄 Licencia

MIT — usa, copia y modifica lo que quieras, con atribución.
