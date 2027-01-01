# _   _                 _ 
# | \ | |               (_)
# |  \| | __ ___   __ _  _ 
# | . ` |/ _` \ \ / /(_)| |
# | |\  | (_| |\ V /  _ | |
# |_| \_|\__,_| \_/  (_)|_|
# 
# Navi Multitool - Developed by glockinhand
# GitHub: https://github.com/glockinhand394/insomnia-multitool

import re
import time
import os
import requests
import threading
from core.display import Theme, get_inpt, print_banner
from core.terminal import horizontal

_PROXY_HOST_RE = re.compile(r"[A-Za-z0-9.-]+")
_IPV4_RE = re.compile(r"(\d{1,3}\.){3}\d{1,3}")


def _clean_proxy(line):
    """Return the bare proxy token from a list line, or None if invalid.

    Accepts host:port and host:port:user:pass / user:pass:host:port,
    with an optional http(s)/socks4/socks5 scheme prefix. Lines such as
    comments, error pages (e.g. "error code: 1015") and other text that
    merely contains a colon are rejected.
    """
    token = line.strip()
    if not token or token.startswith("#"):
        return None
    token = token.split()[0].strip(",;").rstrip("/")
    low = token.lower()
    for prefix in ("http://", "https://", "socks4://", "socks5://"):
        if low.startswith(prefix):
            token = token[len(prefix):]
            break
    token = token.split("/")[0]
    parts = token.split(":")
    if len(parts) == 2:
        host, port = parts
    elif len(parts) == 4:
        if parts[1].isdigit():
            host, port = parts[0], parts[1]
        elif parts[3].isdigit():
            host, port = parts[2], parts[3]
        else:
            return None
    else:
        return None
    if not port.isdigit() or not 1 <= int(port) <= 65535:
        return None
    if not _PROXY_HOST_RE.fullmatch(host):
        return None
    if _IPV4_RE.fullmatch(host) and any(int(o) > 255 for o in host.split(".")):
        return None
    return token


def scrape_proxies_menu():
    cl = Theme.get_colors()
    print_banner()
    print(horizontal(cl["head"], "  [ PROXY SCRAPER ]\n"))
    print(horizontal(cl["num"], "  [1] ") + horizontal(cl["txt"], "Scrape HTTP Proxies"))
    print(horizontal(cl["num"], "  [2] ") + horizontal(cl["txt"], "Scrape SOCKS4 Proxies"))
    print(horizontal(cl["num"], "  [3] ") + horizontal(cl["txt"], "Scrape SOCKS5 Proxies"))
    print(horizontal(cl["num"], "  [4] ") + horizontal(cl["txt"], "Scrape All (HTTP, SOCKS4, SOCKS5)"))
    print(horizontal(cl["num"], "  [5] ") + horizontal(cl["txt"], "Scrape Residential Proxies"))
    print(horizontal(cl["num"], "  [6] ") + horizontal(cl["txt"], "Return"))

    choice = get_inpt("navi@proxyscraper:~# ").strip()

    if choice == "6":
        return

    protocols = []
    if choice == "1":
        protocols = ["http"]
    elif choice == "2":
        protocols = ["socks4"]
    elif choice == "3":
        protocols = ["socks5"]
    elif choice == "4":
        protocols = ["http", "socks4", "socks5"]
    elif choice == "5":
        protocols = ["residential"]
    else:
        print(horizontal(cl["num"], "  [!] Invalid Option."))
        time.sleep(1.2)
        return

    print(horizontal(cl["txt"], "\n  Save with protocol prefix? (example: http://1.2.3.4:80)"))
    prefix_choice = get_inpt("  (y/n): ").strip().lower() == "y"

    print(horizontal(cl["num"], "\n  [>] Scraper initialized. Fetching lists..."))

    sources = {
        "http": [
            "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=10000&country=all&ssl=yes&anonymity=all",
            "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/http.txt",
            "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
            "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt",
            "https://raw.githubusercontent.com/roosterkid/openproxylist/main/HTTPS_RAW.txt",
            "https://raw.githubusercontent.com/proxifly/free-proxy-list/main/proxies/protocols/http/data.txt",
            "https://raw.githubusercontent.com/mmpx12/proxy-list/master/http.txt",
            "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-http.txt",
            "https://raw.githubusercontent.com/xyzs996/free-proxy-health-list/main/http.txt",
            "https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/http.txt",
            "https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/https.txt"
        ],
        "socks4": [
            "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=socks4&timeout=10000&country=all&ssl=yes&anonymity=all",
            "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/socks4.txt",
            "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks4.txt",
            "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks4.txt",
            "https://raw.githubusercontent.com/roosterkid/openproxylist/main/SOCKS4_RAW.txt",
            "https://raw.githubusercontent.com/proxifly/free-proxy-list/main/proxies/protocols/socks4/data.txt",
            "https://raw.githubusercontent.com/mmpx12/proxy-list/master/socks4.txt",
            "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-socks4.txt",
            "https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/socks4.txt"
        ],
        "socks5": [
            "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=socks5&timeout=10000&country=all&ssl=yes&anonymity=all",
            "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/socks5.txt",
            "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt",
            "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks5.txt",
            "https://raw.githubusercontent.com/hookzof/socks5_list/master/proxy.txt",
            "https://raw.githubusercontent.com/roosterkid/openproxylist/main/SOCKS5_RAW.txt",
            "https://raw.githubusercontent.com/proxifly/free-proxy-list/main/proxies/protocols/socks5/data.txt",
            "https://raw.githubusercontent.com/mmpx12/proxy-list/master/socks5.txt",
            "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-socks5.txt",
            "https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/socks5.txt"
        ],
        "residential": [
            "https://raw.githubusercontent.com/solproxy/sol-free-proxy-list/main/residential.txt"
        ]
    }

    scraped_proxies = []
    failed_sources = []
    scraped_lock = threading.Lock()
    print_lock = threading.Lock()

    def fetch_source(proto, url):
        # Residential lists are plain HTTP proxies; "residential://" is not
        # a scheme anything downstream (proxy checker included) understands.
        effective_proto = "http" if proto == "residential" else proto
        try:
            resp = requests.get(
                url, timeout=10, headers={"User-Agent": "Mozilla/5.0"}
            )
            resp.raise_for_status()
        except Exception as e:
            with print_lock:
                print(horizontal(cl["num"], f"  [!] Failed: {url[:60]}... ({str(e)[:60]})"))
            with scraped_lock:
                failed_sources.append(url)
            return

        count = 0
        for line in resp.text.splitlines():
            clean = _clean_proxy(line)
            if clean is None:
                continue
            formatted = f"{effective_proto}://{clean}" if prefix_choice else clean
            with scraped_lock:
                scraped_proxies.append(formatted)
                count += 1
        with print_lock:
            print(horizontal(cl["head"], f"  [+] Fetched {count} proxies from: ") + horizontal(cl["txt"], url[:60] + "..."))

    threads = []
    for proto in protocols:
        for url in sources[proto]:
            t = threading.Thread(target=fetch_source, args=(proto, url))
            t.start()
            threads.append(t)

    for t in threads:
        t.join()

    unique_proxies = sorted(set(scraped_proxies))

    if failed_sources:
        print(horizontal(cl["num"], f"  [!] Sources failed: {len(failed_sources)}/{len(threads)}"))

    if not unique_proxies:
        print(horizontal(cl["num"], "\n  [!] No proxies scraped from any source."))
        print(horizontal(cl["num"], "  [!] input/proxies.txt left unchanged."))
        input(horizontal(cl["head"], "\n  Press Enter..."))
        return

    output_dir = "input"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    output_file = os.path.join(output_dir, "proxies.txt")
    with open(output_file, "w", encoding="utf-8") as f:
        for p in unique_proxies:
            f.write(p + "\n")

    print(horizontal(cl["head"], f"\n  [=] Scraping Completed!"))
    print(horizontal(cl["head"], f"  [+] Scraped: {len(scraped_proxies)} total, {len(unique_proxies)} unique."))
    print(horizontal(cl["txt"], f"  [+] Saved to {output_file}"))

    input(horizontal(cl["head"], "\n  Press Enter..."))
