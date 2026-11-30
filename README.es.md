<p align="center">
  <img src="banner-es.png" alt="Ransack" width="100%">
</p>

<h1 align="center">Ransack</h1>
<p align="center"><i>GUI de recon web para redteam: rutas ocultas, virtual hosts y tecnologías, en una sola ventana.</i></p>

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
  <a href="#que-es"><img src="https://img.shields.io/badge/qué_es-1a1a1a?style=for-the-badge"></a>
  <a href="#novedades"><img src="https://img.shields.io/badge/novedades-1a1a1a?style=for-the-badge"></a>
  <a href="#instalacion"><img src="https://img.shields.io/badge/instalación-1a1a1a?style=for-the-badge"></a>
  <a href="#uso"><img src="https://img.shields.io/badge/uso-1a1a1a?style=for-the-badge"></a>
  <a href="#ajustes"><img src="https://img.shields.io/badge/ajustes-1a1a1a?style=for-the-badge"></a>
  <a href="#limitaciones"><img src="https://img.shields.io/badge/limitaciones-1a1a1a?style=for-the-badge"></a>
</p>

<br>

<a id="que-es"></a>
## 📋 Qué es

**Ransack** es una app de escritorio para la **fase de reconocimiento web**
de un pentest. Le das una URL, eliges qué quieres encontrar y te enseña los
resultados en una tabla en vivo, con lo que de verdad importa ya marcado.

Tiene tres modos, que se cambian con un clic:

| Modo | Qué encuentra | Cómo |
|---|---|---|
| 🗂️ **Rutas** | Ficheros y carpetas que existen en el servidor aunque nada los enlace: paneles de admin, backups, `.git`, `.env`, configuraciones olvidadas... | `ffuf` o `gobuster` con una wordlist |
| 🌐 **Vhosts** | Otras webs escondidas en el mismo servidor e IP, que solo responden por su nombre: `dev.objetivo.htb`, `admin.objetivo.htb`... | `gobuster vhost` |
| 🧬 **Tecnologías** | Qué software y versiones hay detrás de la web: Apache 2.2.8, PHP 5.2, WordPress 6.4... con el comando `searchsploit` listo para copiar | Detección propia, al estilo Wappalyzer |

> No inventa ninguna técnica de reconocimiento nueva: usa las mismas
> herramientas que ya usa todo el mundo. Lo que aporta es todo lo de
> alrededor: una tabla que se ordena y se filtra en vez de texto pasando
> por la terminal, no tener que acordarte de la sintaxis de cada
> herramienta, y una banderita en lo que merece la pena mirar primero, con
> el porqué. Está pensada para quien empieza en redteam.

Es el proyecto hermano de **ExploitRadar** (triage automático con nmap).
Funcionan por separado o encadenados: ExploitRadar encuentra el puerto
80/443 abierto → Ransack busca lo que esconde ese servidor web.
**👉 [github.com/Cld3r0n/ExploitRadar](https://github.com/Cld3r0n/ExploitRadar)**

<p align="center">
  <img src="capturas/portada.png" alt="Ransack recién abierto" width="85%">
  <br><sub><b>Así se abre: eliges modo, escribes una URL y le das a Escanear</b></sub>
</p>

<a id="novedades"></a>
## 🆕 Novedades de la v1.1

Sugeridas por la comunidad en los comentarios del post de lanzamiento. ¡Gracias! 🙌

- **Modo Vhosts**: encuentra otras webs servidas por el mismo servidor y
  marca las jugosas (`dev`, `staging`, `admin`, `jenkins`, `git`...). Trae
  su propia lista de ~140 subdominios típicos, así que tarda segundos en
  vez de minutos.
- **Modo Tecnologías**, al estilo Wappalyzer: lee lo que la propia web ya
  cuenta de sí misma (cabeceras `Server` y `X-Powered-By`, cookies como
  `PHPSESSID`, la etiqueta `generator`, los scripts que carga). Cada
  versión expuesta trae su comando `searchsploit` listo para copiar, y los
  CMS con escáner propio llevan marcado el siguiente paso (WordPress →
  `wpscan`, Joomla → `joomscan`...).
- **Cada modo recuerda su último escaneo**: pasa de Tecnologías a Rutas y
  vuelve sin perder nada. El informe exporta el modo que estés viendo.
- **Si un escaneo se queda sin tiempo, no se pierde lo encontrado**: te
  enseña los resultados parciales con un aviso.
- **Arreglo de seguridad**: los datos que devuelve el servidor escaneado
  (redirecciones, títulos, versiones) se escapan siempre antes de
  enseñarlos, para que un objetivo malicioso no pueda inyectar código en
  la ventana de Ransack.

<details>
<summary><b>¿Por qué no whatweb ni Wappalyzer?</b></summary>
<br>

La primera opción fue `whatweb`, pero la versión que trae Kali (0.6.4) se
quedaba minutos al 100% de CPU sin llegar a conectar con el objetivo, y
congelaba la máquina entera. Wappalyzer dejó de ser open source en 2023.
Así que el modo Tecnologías va integrado en Ransack: una sola petición
HTTP que tarda menos de un segundo y no necesita instalar nada más.
</details>

## 🎬 En acción

<p align="center">
  <img src="capturas/rutas.png" alt="Modo Rutas contra Metasploitable2" width="100%">
  <br><sub><b>🗂️ Rutas: escaneo real contra Metasploitable2. Las banderitas rojas son hallazgos de riesgo alto</b></sub>
</p>

<table>
<tr>
<td align="center" width="50%">
  <img src="capturas/vhosts.png" alt="Modo Vhosts" width="100%">
  <br><sub><b>🌐 Vhosts: otras webs en el mismo servidor</b></sub>
</td>
<td align="center" width="50%">
  <img src="capturas/tecnologias.png" alt="Modo Tecnologías" width="100%">
  <br><sub><b>🧬 Tecnologías: versiones con su searchsploit listo para copiar</b></sub>
</td>
</tr>
</table>

## 🚀 Qué hace

- **Tres modos en una sola ventana**: Rutas, Vhosts y Tecnologías.
- **Dos motores en el modo Rutas**: **ffuf** (más rápido y flexible, por
  defecto) y **gobuster**, a elegir en Ajustes.
- **Código de color por estado HTTP** (2xx verde, 3xx azul, 4xx naranja,
  5xx rojo) y filtros rápidos por familia.
- **Marca sola los hallazgos interesantes**, con el porqué: en Rutas
  (`.git`, `.env`, paneles, backups, configuraciones), en Vhosts (`dev`,
  `admin`, herramientas internas) y en Tecnologías (versiones expuestas,
  CMS). El filtro ⚑ Destacados enseña solo esos.
- **Columnas ordenables**: clic en la cabecera.
- **Detener un escaneo a mitad** con el mismo botón con el que lo lanzaste.
- **Abrir** cualquier resultado en tu navegador o **copiarlo**, con un clic.
- **Informe en Markdown** con los destacados primero y la tabla completa
  después, listo para adjuntar a un informe de pentest.
- **Ventana propia**: barra de título, icono, mover, redimensionar y
  maximizar, todo hecho a medida.
- **Una sola copia abierta**: no se abre dos veces por error y no deja
  procesos en segundo plano al cerrarla.

## 📊 ¿En qué se diferencia de hacerlo a mano?

| Tarea | A mano | Con Ransack |
|---|---|---|
| Lanzar ffuf/gobuster y leer el resultado | Recordar la sintaxis exacta de cada uno, leer JSON o texto plano | ✅ un clic, ordenado y con colores |
| Encontrar vhosts ocultos | Montar el comando de `gobuster vhost` y buscar una lista de subdominios | ✅ un clic, lista incluida |
| Saber qué versiones hay | Leer cabeceras con curl, mirar el código de la página | ✅ un clic, con el `searchsploit` preparado |
| Saber qué hallazgos importan | Revisar resultado por resultado a ojo | ✅ marcados solos con el motivo |
| Guardarlo para el informe | Copiar y pegar de la terminal | ✅ informe `.md` con un clic |

<a id="instalacion"></a>
## ⚙️ Instalación

> **Pensado para Kali Linux** (o similar), que ya trae Python 3 y GTK3. El
> instalador se encarga de todo lo demás (`ffuf`, `gobuster`,
> `pywebview`...).

### Opción A: como una app normal (recomendado)

```bash
git clone https://github.com/Cld3r0n/Ransack.git
cd Ransack
chmod +x install.sh
./install.sh
```

Instala las dependencias que falten, genera el icono y registra Ransack en
el menú de aplicaciones de Kali (en *01 - Reconnaissance*). A partir de
ahí, búscalo por su nombre y ábrelo con un clic, sin terminal.

### Opción B: desde la terminal

```bash
git clone https://github.com/Cld3r0n/Ransack.git
cd Ransack
pip install --user --break-system-packages -r requirements.txt
sudo apt install -y ffuf gobuster
python3 ransack_app.py
```

Las dos opciones abren exactamente la misma app; solo cambia cómo la abres
después.

<a id="uso"></a>
## 🧭 Uso

1. Elige el modo arriba: **Rutas**, **Vhosts** o **Tecnologías**.
2. Escribe la URL del objetivo. En el modo Rutas, si no pones `FUZZ` en la
   ruta, se añade solo al final. El modo Vhosts necesita un nombre de
   dominio, no una IP (mira más abajo).
3. Dale a **Escanear**. La ventana no se bloquea mientras trabaja, y el
   mismo botón se convierte en **Detener** por si quieres cancelarlo.
4. Revisa la tabla: usa los filtros rápidos (2xx/3xx/4xx/5xx/⚑ Destacados)
   o haz clic en una cabecera para ordenar.
5. Pasa el ratón por encima de una banderita ⚑ para ver por qué se marcó.
6. Usa **Abrir** / **Copiar** en cualquier fila (en Tecnologías, **Copiar
   searchsploit**) para seguir tirando del hilo.
7. Cambia de modo cuando quieras: cada uno guarda su último escaneo.
8. Cuando acabes, pulsa el icono de exportar y elige dónde guardar el
   informe `.md` del modo que estés viendo.

### 🌐 Modo Vhosts, paso a paso (si nunca lo has hecho)

Un **virtual host (vhost)** es otra web que vive en el mismo servidor y la
misma IP, y que solo responde si la pides por su nombre
(`dev.objetivo.htb`, `admin.objetivo.htb`...). Por eso este modo necesita
un **nombre de dominio, no una IP**: si le das una IP, Ransack te avisa y
te dice qué hacer.

Las máquinas de laboratorio (HackTheBox, Metasploitable...) no suelen
tener un dominio que tu Kali sepa resolver, así que se lo das tú en
`/etc/hosts`:

1. Añade la IP de la máquina y un nombre (ejemplo con Metasploitable2 en
   `10.0.2.5`):
   ```bash
   echo "10.0.2.5 metasploitable.htb" | sudo tee -a /etc/hosts
   ```
   En HackTheBox, usa el dominio que te da la propia máquina (muchas veces
   lo ves en una redirección al abrir su IP en el navegador).
2. Comprueba que el nombre funciona:
   ```bash
   ping -c 2 metasploitable.htb
   ```
3. En Ransack, elige **Vhosts**, escribe `http://metasploitable.htb` y
   dale a **Escanear**.
4. Cada vhost que encuentre es una web nueva que investigar: añádelo
   también a `/etc/hosts` (`10.0.2.5 dev.metasploitable.htb`) y escanéalo
   en los modos **Rutas** y **Tecnologías**.

> **0 vhosts encontrados no es un error**: solo significa que ese servidor
> tiene una única web (es el caso de Metasploitable2).

<a id="ajustes"></a>
## 🔧 Ajustes

Se guardan en `~/.config/ransack/config.json` y se mantienen entre
sesiones.

| Ajuste | Qué es | Notas |
|---|---|---|
| **Motor** | Qué herramienta hace el fuzzing en el modo **Rutas**: ffuf o gobuster | Con la misma wordlist y objetivo encuentran lo mismo; ffuf es más rápido y puede fuzzear cualquier parte de la petición. Vhosts usa siempre `gobuster vhost`, y Tecnologías la detección propia de Ransack |
| **Wordlist** | La lista de palabras que se prueba | Dos que trae Kali (`dirb/common.txt` rápida, `dirb/big.txt` completa) o "Personalizada" para cualquier otra. Esas listas de dirb son de **rutas**, no de subdominios, así que en el modo Vhosts Ransack usa la suya (`wordlists/vhosts-comunes.txt`, ~140 subdominios típicos). Elige "Personalizada" para usar una más grande, como `subdomains-top1million-5000.txt` de SecLists |
| **Hilos** | Cuántas peticiones se mandan a la vez | Más hilos = más rápido pero más ruidoso (puede saturar el objetivo o saltar un WAF); menos = más lento pero más discreto |
| **Timeout** | Segundos máximos antes de cortar un escaneo | Si se agota, igualmente ves lo encontrado hasta ese momento. Súbelo con wordlists grandes u objetivos lentos |

Cambiar un ajuste no afecta a un escaneo que ya está en marcha: se aplica
al siguiente.

## 🧩 Arquitectura

| Archivo | Qué hace |
|---|---|
| `ransack_app.py` | Orquestador: la clase `Api` que conecta todo con la interfaz |
| `scan_engine.py` | Lanza ffuf y gobuster (dir y vhost), detecta tecnologías, normaliza los resultados y permite cancelar a mitad |
| `recommendations.py` | Marca las rutas, vhosts y tecnologías interesantes, con el motivo |
| `report.py` | Genera el informe `.md` de cada modo |
| `config.py` | Ajustes persistentes |
| `ui/index.html` | Toda la interfaz (HTML/CSS/JS con pywebview) |
| `wordlists/vhosts-comunes.txt` | Lista corta de subdominios típicos para el modo Vhosts |
| `install.sh` | Instala dependencias, icono y entrada de menú de un tirón |

<a id="limitaciones"></a>
## ⚠️ Limitaciones

- Un escaneo cada vez, lanzado a mano: no hay cola ni programación.
- No hace recursividad: si encuentra `/admin/`, no fuzzea dentro por su
  cuenta. Lanza un segundo escaneo apuntando ahí.
- Las banderitas se basan en patrones conocidos, no en un análisis real de
  vulnerabilidades: sirven para priorizar, no son un veredicto de
  seguridad.
- El modo Vhosts necesita un nombre de dominio; si no resuelve, añádelo
  antes a `/etc/hosts`.
- El modo Tecnologías solo mira la página principal (una petición): una
  web que oculta sus versiones no las va a enseñar.
- ffuf solo escribe sus resultados al final, así que si se agota el tiempo
  no hay resultados parciales (con gobuster sí).
- Hecho y probado contra máquinas de laboratorio (Metasploitable2). Úsalo
  solo en sistemas que tengas permiso para auditar.

## 📄 Licencia

MIT: úsalo, cópialo y modifícalo como quieras, citando la autoría.
