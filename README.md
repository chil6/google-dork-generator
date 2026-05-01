# Google Dork Generator

A clean, colorful CLI tool to generate Google dork queries for manual security research and reconnaissance.

> **Disclaimer:** This tool is for **educational and authorized security research only**. It generates search queries — it does **not** perform any scraping, crawling, or automated searching. Always obtain proper authorization before testing any system.

---

## Features

- 7 built-in categories with 67+ preset dork templates
- Optional target domain — prepends `site:domain.com` to every dork
- Custom keyword support — auto-generates `intitle:`, `inurl:`, and `intext:` variants
- Multi-category selection (e.g. `1,3,5` or `A` for all)
- Colored terminal output (green dorks, yellow headings, red errors)
- Save results to `dorks.txt` with a timestamp and session metadata
- Deduplication and sorted output
- Graceful `Ctrl+C` handling

---

## Categories

| # | Category        | Example Dorks                          |
|---|-----------------|----------------------------------------|
| 1 | Login Pages     | `intitle:login`, `inurl:signin`        |
| 2 | Admin Panels    | `inurl:admin`, `intitle:"admin panel"` |
| 3 | Sensitive Files | `ext:env`, `ext:sql`, `ext:log`        |
| 4 | Open Directories| `intitle:"index of"`                   |
| 5 | API / Endpoints | `inurl:api`, `inurl:swagger`           |
| 6 | Backups         | `ext:bak`, `ext:zip`, `ext:tar`        |
| 7 | General Search  | `intitle:"phpinfo()"`, `.git` exposure |

---

## Installation

**Requirements:** Python 3.10+

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/google-dork-generator.git
cd google-dork-generator

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the tool
python dork_generator.py
```

---

## Usage

```
python dork_generator.py
```

### Example session

```
  [ Select Categories ]

  1. Login Pages        (8 dorks)
  2. Admin Panels       (10 dorks)
  3. Sensitive Files    (12 dorks)
  4. Open Directories   (7 dorks)
  5. API / Endpoints    (11 dorks)
  6. Backups            (10 dorks)
  7. General Search     (9 dorks)

  A. All categories

  Select categories (e.g. 1,3,5 or A for all): 1,3
  Target domain (leave blank to skip): example.com
  Custom keywords (comma-separated, or leave blank): backup

  [+] Generated Dorks — domain: example.com  (24 total)

  site:example.com ext:bak
  site:example.com ext:config
  site:example.com intext:"backup"
  site:example.com intitle:"backup"
  site:example.com intitle:login
  ...

  Save results to file? (y/n): y
  [✓] Saved 24 dorks to dorks.txt
```

---

## Output file format

When saved, `dorks.txt` includes a metadata header:

```
============================================================
  Google Dork Generator — Output File
  Generated : 2025-01-15 14:32:00
  Domain   : example.com
  Keywords : backup
  Categories: Login Pages, Sensitive Files
  Total dorks: 24
============================================================

site:example.com ext:bak
site:example.com ext:config
...
```

---

## Project structure

```
google-dork-generator/
├── dork_generator.py   # Main CLI tool
├── requirements.txt    # Python dependencies
├── README.md           # This file
├── LICENSE             # MIT License
└── .gitignore          # Python gitignore
```

---

## Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/add-new-category`
3. Commit your changes: `git commit -m "Add: new WordPress-specific dorks"`
4. Push to your branch: `git push origin feature/add-new-category`
5. Open a Pull Request

### Ideas for contribution
- New dork categories (e.g. IoT devices, cloud storage, CMS-specific)
- Export formats (CSV, JSON)
- Filter / search within results
- Dork validation or deduplication improvements

---

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

## Legal notice

This tool generates search query strings only. **You are responsible** for how you use these queries. Unauthorized testing of systems you do not own is illegal. Use responsibly.
