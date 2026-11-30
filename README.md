# AstroStatus
 Check the status of you favorites astronomical services!

When you use several services in your daily life codes is very normal get errors. Trying to avoid this errors doing a correct seleccition of the avaible services is easier if you have ``AstroStatus``. Within a single run script in your terminal you will available to know every astronomical service status (also their common mirrors.)

## Features
- **No external dependencies**: Just runs out of the box with standar Python ($\ge 3.9$, or $\ge 3.7$ with `from __future__ import annotations`)
- **Concurrent checks:** Queries all services in parallel via `ThreadPoolExecutor`.
- **VOSI XML validation:** Parses `<vosi:available>` tags to detect scheduled maintenance or backend outages even when a server returns HTTP 200.
- **Mirror support:** Optionally includes common international mirrors (Harvard CfA, IDIA, ARI Heidelberg).
- **Real-time terminal UI:** Live Unicode progress bar and color-coded latency table.

## Installation
1. Clone the repository: 
```bash
   git clone git@github.com:AstroNiko/astrostatus.git
   cd astrostatus
   ```

2. Make it executable!:
```bash
chmod +x astrostatus.py
mkdir -p ~/.local/bin
ln -sf "$(pwd)/astrostatus.py" ~/.local/bin/astrostatus
```

`Ensure ~/.local/bin is in your $PATH (if not already configured):`
```bash
export PATH="$HOME/.local/bin:$PATH"
```
## Usage

Check the primary services with default settings (6s timeout):

```bash
astrostatus
```
Output:
```text
SERVICE                    STATUS       LATENCY    DETAIL
---------------------------------------------------------------------------
SIMBAD (CDS)               [FAIL]         2209 ms   HTTP ERROR 404
VizieR (CDS)               [FAIL]        10366 ms   Connection error (timed out)
Gaia Archive (ESA)         [FAIL]         1342 ms   Invalid XML answer
NASA Exoplanet Archive     [ OK ]         1282 ms   Operative (VOSI: true)

```

Include common mirror servers:

```bash
astrostatus -m
# or
astrostatus --mirrors
```

Set a custom request timeout (in seconds):

```bash
astrostatus -t 3.5
# or
astrostatus --timeout 3.5
```

Combine flags:

```bash
astrostatus -m -t 4
```

## AI Declaration

Developed with AI assistance for Python standard library optimization and terminal UI formatting; all code and astronomical archive endpoints were reviewed and tested by the author.