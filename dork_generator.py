#!/usr/bin/env python3
"""
Google Dork Generator CLI
A tool for generating Google dork queries for manual security research.
For manual use only — no automation or scraping.
"""

import sys
from datetime import datetime

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    print("colorama not found. Install it with: pip install colorama")
    sys.exit(1)


# ─── Dork Templates ────────────────────────────────────────────────────────────

LOGIN_DORKS = [
    "intitle:login",
    "intitle:\"sign in\"",
    "inurl:login",
    "inurl:signin",
    "inurl:auth",
    "inurl:wp-login.php",
    "inurl:user/login",
    "inurl:account/login",
]

ADMIN_DORKS = [
    "intitle:admin",
    "intitle:\"admin panel\"",
    "intitle:\"administration\"",
    "inurl:admin",
    "inurl:admin/login",
    "inurl:adminpanel",
    "inurl:dashboard",
    "inurl:cpanel",
    "inurl:wp-admin",
    "inurl:administrator",
]

SENSITIVE_FILES = [
    "ext:env",
    "ext:sql",
    "ext:log",
    "ext:bak",
    "ext:config",
    "ext:cfg",
    "ext:ini",
    "ext:xml filetype:xml",
    "ext:json inurl:config",
    "ext:pem",
    "ext:key",
    "ext:ovpn",
]

OPEN_DIRS = [
    'intitle:"index of"',
    'intitle:"index of /"',
    'intitle:"index of /backup"',
    'intitle:"index of /uploads"',
    'intitle:"index of /files"',
    'intitle:"index of" "parent directory"',
    'intitle:"directory listing"',
]

API_DORKS = [
    "inurl:api",
    "inurl:/api/v1",
    "inurl:/api/v2",
    "inurl:/api/v3",
    "inurl:rest/api",
    "inurl:graphql",
    "inurl:swagger",
    "inurl:swagger-ui.html",
    "inurl:api-docs",
    "inurl:openapi.json",
    "ext:json inurl:api",
]

BACKUP_DORKS = [
    "ext:bak",
    "ext:old",
    "ext:zip",
    "ext:tar",
    "ext:gz",
    "ext:7z",
    "ext:rar",
    "ext:sql.gz",
    'intitle:"backup" ext:sql',
    'inurl:backup ext:zip',
]

GENERAL_DORKS = [
    "intext:\"powered by\"",
    'intext:"sql syntax near"',
    'intext:"warning: mysql"',
    'intext:"error in your SQL syntax"',
    'intext:"phpMyAdmin" inurl:phpmyadmin',
    'intitle:"phpinfo()"',
    'inurl:".git" intitle:"index of"',
    'inurl:"robots.txt" ext:txt',
    'inurl:"sitemap.xml"',
]

CATEGORIES = {
    "1": ("Login Pages",    LOGIN_DORKS),
    "2": ("Admin Panels",   ADMIN_DORKS),
    "3": ("Sensitive Files",SENSITIVE_FILES),
    "4": ("Open Directories", OPEN_DIRS),
    "5": ("API / Endpoints",API_DORKS),
    "6": ("Backups",        BACKUP_DORKS),
    "7": ("General Search", GENERAL_DORKS),
}


# ─── Helpers ───────────────────────────────────────────────────────────────────

def banner():
    print(Fore.CYAN + Style.BRIGHT + r"""
  ____             _      ____                           _
 |  _ \  ___  _ __| | __ / ___|  ___ _ __   ___ _ __ ___| |_ ___  _ __
 | | | |/ _ \| '__| |/ / | |  _ / _ \ '_ \ / _ \ '__/ __| __/ _ \| '__|
 | |_| | (_) | |  |   <  | |_| |  __/ | | |  __/ | | (__| || (_) | |
 |____/ \___/|_|  |_|\_\  \____|\___|_| |_|\___|_|  \___|\__\___/|_|
""")
    print(Fore.WHITE + "  Google Dork Generator  |  Manual Use Only  |  No Scraping\n")


def show_menu():
    print(Fore.YELLOW + Style.BRIGHT + "  [ Select Categories ]\n")
    for key, (name, dorks) in CATEGORIES.items():
        print(Fore.CYAN + f"  {key}. " + Fore.WHITE + f"{name} " + Style.DIM + f"({len(dorks)} dorks)")
    print(Fore.CYAN + "\n  A. " + Fore.WHITE + "All categories")
    print()


# ─── Core Functions ────────────────────────────────────────────────────────────

def get_user_input():
    """Collect all user inputs and return as a config dict."""
    show_menu()

    # Category selection
    while True:
        raw = input(Fore.YELLOW + "  Select categories (e.g. 1,3,5 or A for all): " + Fore.WHITE).strip()
        if not raw:
            print(Fore.RED + "  [!] No selection made. Please enter at least one category.\n")
            continue

        if raw.upper() == "A":
            selected_keys = list(CATEGORIES.keys())
            break

        parts = [p.strip() for p in raw.split(",")]
        invalid = [p for p in parts if p not in CATEGORIES]
        if invalid:
            print(Fore.RED + f"  [!] Invalid option(s): {', '.join(invalid)}. Choose from 1-7 or A.\n")
            continue

        selected_keys = list(dict.fromkeys(parts))  # deduplicate, preserve order
        break

    # Domain
    print()
    domain_raw = input(Fore.YELLOW + "  Target domain (leave blank to skip): " + Fore.WHITE).strip()
    domain = sanitize_domain(domain_raw) if domain_raw else ""
    if domain_raw and not domain:
        print(Fore.RED + "  [!] Invalid domain format — domain will be ignored.")

    # Keywords
    print()
    kw_raw = input(Fore.YELLOW + "  Custom keywords (comma-separated, or leave blank): " + Fore.WHITE).strip()
    keywords = [k.strip() for k in kw_raw.split(",") if k.strip()] if kw_raw else []

    return {
        "selected_keys": selected_keys,
        "domain": domain,
        "keywords": keywords,
    }


def sanitize_domain(domain: str) -> str:
    """Strip protocol and trailing slashes; basic validation."""
    domain = domain.lower().strip()
    for prefix in ("https://", "http://", "www."):
        if domain.startswith(prefix):
            domain = domain[len(prefix):]
    domain = domain.rstrip("/")
    # Must contain at least one dot and no spaces
    if "." not in domain or " " in domain:
        return ""
    return domain


def apply_domain(dork: str, domain: str) -> str:
    """Prepend site: operator when a domain is provided."""
    if domain:
        return f"site:{domain} {dork}"
    return dork


def generate_dorks(config: dict) -> list[str]:
    """Build the full dork list from selected categories and keywords."""
    raw_dorks = []

    for key in config["selected_keys"]:
        _, dork_list = CATEGORIES[key]
        raw_dorks.extend(dork_list)

    # Custom keyword dorks
    for kw in config["keywords"]:
        raw_dorks.append(f'intitle:"{kw}"')
        raw_dorks.append(f'inurl:"{kw}"')
        raw_dorks.append(f'intext:"{kw}"')

    # Apply domain, deduplicate, sort
    domain = config["domain"]
    final = sorted(set(apply_domain(d, domain) for d in raw_dorks))
    return final


def display_dorks(dorks: list[str], config: dict):
    """Print dorks to terminal with colored output."""
    print()
    print(Fore.YELLOW + Style.BRIGHT + f"  [+] Generated Dorks" +
          (Fore.WHITE + f" — domain: " + Fore.CYAN + config["domain"] if config["domain"] else "") +
          Fore.YELLOW + f"  ({len(dorks)} total)\n")

    for dork in dorks:
        print(Fore.GREEN + "  " + dork)

    print()


def save_to_file(dorks: list[str], config: dict):
    """Optionally save dorks to dorks.txt with a timestamp header."""
    answer = input(Fore.YELLOW + "  Save results to file? (y/n): " + Fore.WHITE).strip().lower()
    if answer != "y":
        print(Fore.CYAN + "\n  Skipped saving. Goodbye!\n")
        return

    filename = "dorks.txt"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    category_names = [CATEGORIES[k][0] for k in config["selected_keys"]]
    domain_line = f"Domain   : {config['domain']}" if config["domain"] else "Domain   : (none)"
    keywords_line = f"Keywords : {', '.join(config['keywords'])}" if config["keywords"] else "Keywords : (none)"

    header_lines = [
        "=" * 60,
        "  Google Dork Generator — Output File",
        f"  Generated : {timestamp}",
        f"  {domain_line}",
        f"  {keywords_line}",
        f"  Categories: {', '.join(category_names)}",
        f"  Total dorks: {len(dorks)}",
        "=" * 60,
        "",
    ]

    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(header_lines) + "\n")
            f.write("\n".join(dorks) + "\n")
        print(Fore.GREEN + f"\n  [✓] Saved {len(dorks)} dorks to {filename}\n")
    except OSError as e:
        print(Fore.RED + f"\n  [!] Could not save file: {e}\n")


# ─── Entry Point ───────────────────────────────────────────────────────────────

def main():
    banner()

    try:
        config = get_user_input()
    except KeyboardInterrupt:
        print(Fore.RED + "\n\n  [!] Aborted by user.\n")
        sys.exit(0)

    dorks = generate_dorks(config)

    if not dorks:
        print(Fore.RED + "\n  [!] No dorks generated. Check your input.\n")
        sys.exit(1)

    display_dorks(dorks, config)

    try:
        save_to_file(dorks, config)
    except KeyboardInterrupt:
        print(Fore.RED + "\n\n  [!] Aborted by user.\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
