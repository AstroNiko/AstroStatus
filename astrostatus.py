#!/usr/bin/env python3
#================================
#        Server status for:
#           Simbad
#           Vizier
#           Gaia
#================================
#   By: Nikola Salazar

"""
This code run automatically a set of petitions to different Oficial or 
mirror ULR of the main astronomical services (at least for me) in your terminal

"""
import sys
import time
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse

#You can add more Primary services here:
PRIMARY_SERVICES = {
    "SIMBAD (CDS)": "https://simbad.cds.unistra.fr/simbad/sim-tap/availability",
    "VizieR (CDS)": "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/availability",
    "Gaia Archive (ESA)": "https://gea.esac.esa.int/tap-server/tap/availability",
    "NASA Exoplanet Archive": "https://exoplanetarchive.ipac.caltech.edu/TAP/availability",
}
#You can add more mirrors here:
MIRROR_SERVICES = {
    "SIMBAD (Mirror Harvard)": "https://simbad.cfa.harvard.edu/simbad/sim-tap/availability",
    "SIMBAD (Mirror IDIA)": "https://simbad.idia.ac.za/simbad/sim-tap/availability",
    "VizieR (Mirror Harvard)": "https://vizier.cfa.harvard.edu/viz-bin/VizieR",
    "VizieR (Mirror IDIA)": "https://vizier.idia.ac.za/viz-bin/VizieR",
    "Gaia (Mirror ARI)": "https://gaia.ari.uni-heidelberg.de/tap/availability",
}

def cli():
    """
    Command line inputs
    Get parameters from command line

    Returns
    ---------
    Arguments passed by command line
    """

    parser = argparse.ArgumentParser()
    parser.add_argument("-t", "--timeout", type=float, default=6,help="Time that the code wait for an answer from the servers")
    parser.add_argument("-m","--mirrors",action="store_true", help= "Request also to the mos common mirrors.")
    return parser.parse_args()

def check_service(name: str, url: str, timeout: float = 6.0) -> tuple[str, bool, str, float]:
    start = time.perf_counter()  # counter
    req = urllib.request.Request(url, headers={"User-Agent": "AstroStatusMonitor/1.0"}) # 'request identifier'
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            elapsed_ms = (time.perf_counter() - start) * 1000  # latency in ms
            status_code = resp.getcode()  # Ask for the code of the url
            body = resp.read().decode("utf-8", errors="ignore")

            if status_code != 200:
                return name, False, f"HTTP {status_code}", elapsed_ms

            if url.endswith("/availability"):
                try:
                    root = ET.fromstring(body)
                    avail_node = next(
                        (el for el in root.iter() if el.tag.endswith("available")),
                        None
                    )
                    if avail_node is not None:
                        is_up = (avail_node.text or "").strip().lower() == "true"
                        detail = "Operative (VOSI: true)" if is_up else "Maintenance/Down (VOSI: false)"
                        return name, is_up, detail, elapsed_ms
                except ET.ParseError:
                    return name, False, "Invalid XML answer", elapsed_ms

            return name, True, "Operativo (HTTP 200)", elapsed_ms

    except urllib.error.HTTPError as e:
        elapsed_ms = (time.perf_counter() - start) * 1000
        return name, False, f"HTTP ERROR {e.code}", elapsed_ms
    except urllib.error.URLError as e:
        elapsed_ms = (time.perf_counter() - start) * 1000
        return name, False, f"Connection error ({e.reason})", elapsed_ms
    except TimeoutError:
        elapsed_ms = (time.perf_counter() - start) * 1000
        return name, False, f"Timeout (>{timeout}s)", elapsed_ms


def render_progress(completed: int, total: int, last_service: str = "", width: int = 28) -> None:
    fraction = completed / total
    filled = int(width * fraction)
    bar = "█" * filled + "░" * (width - filled)
    percent = int(fraction * 100)
    status = f"Checking... ({last_service})" if completed < total else "Completed"
    sys.stdout.write(f"\r\033[K[{bar}] {percent:>3}% ({completed}/{total}) {status}")
    sys.stdout.flush()


def main():
    args = cli()
    targets = dict(PRIMARY_SERVICES)
    if args.mirrors:
        targets.update(MIRROR_SERVICES)

    total = len(targets)
    results = {}
    print()
    render_progress(0, total, "initializing")

    with ThreadPoolExecutor(max_workers=total) as executor:
        future_to_name = {
            executor.submit(check_service, name, url, args.timeout): name
            for name, url in targets.items()
        }

        for completed, future in enumerate(as_completed(future_to_name), start=1):
            name, is_up, detail, ms = future.result()
            results[name] = (is_up, detail, ms)
            render_progress(completed, total, name)

    # Clear progress bar before printing the final table
    sys.stdout.write("\r\033[K")
    sys.stdout.flush()

    print(f"{'SERVICE':<26} {'STATUS':<12} {'LATENCY':<10} {'DETAIL'}")
    print("-" * 75)

    for name in targets:
        is_up, detail, ms = results[name]
        badge = "\033[92m[ OK ]\033[0m" if is_up else "\033[91m[FAIL]\033[0m"
        print(f"{name:<26} {badge:<21} {ms:>6.0f} ms   {detail}")
    print()


if __name__ == "__main__":
    main()