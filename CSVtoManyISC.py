import os, re, zipfile, csv
from datetime import datetime, timedelta
import hashlib

INPUT_FILE  = 'Skoleruten 2025-26.csv'
OUT_DIR     = 'Skoleruten_per_skole'
ZIP_NAME    = 'Skoleruten 2025-26 per skole.zip'

WEEKEND_LABELS = {'lørdag','søndag','lordag','sondag'}

def ics_escape(text: str) -> str:
    return (text.replace("\\", "\\\\")
                .replace(";", "\\;")
                .replace(",", "\\,")
                .replace("\n", "\\n"))

def sanitize_filename(name: str) -> str:
    name = re.sub(r'[\\/:*?"<>|]', '_', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name or "Ukjent"

def read_rows(path):
    # Auto-detect delimiter
    with open(path, 'r', encoding='utf-8-sig', newline='') as f:
        sample = f.read(4096)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=',;|\t|')
        except csv.Error:
            class _D(csv.excel): delimiter = ','
            dialect = _D()
        rdr = csv.reader(f, dialect)
        rows = list(rdr)
    if not rows:
        raise ValueError("File is empty")
    headers = [h.strip().lower() for h in rows[0]]
    idx = {h:i for i,h in enumerate(headers)}
    required = ['dato','skole','elevdag','laeredag','sfodag','kommentar']
    if not all(h in idx for h in required):
        raise ValueError(f"Missing columns. Found: {headers}")
    data = rows[1:]
    return idx, data

def build_ics_for_school(school, entries):
    # Calendar name/description displayed in the client (Outlook/Apple/Google)
    cal_name = f"{school} skolerute 2025-26"
    cal_desc = f"Skolerute for {school} 2025-26"

    now_utc = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

    lines = [
        "BEGIN:VCALENDAR",
        "PRODID:-//Skoleruten//per-skole//NO",
        "VERSION:2.0",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"NAME:{ics_escape(cal_name)}",
        f"X-WR-CALNAME:{ics_escape(cal_name)}",
        f"X-WR-CALDESC:{ics_escape(cal_desc)}",
        "X-WR-TIMEZONE:Europe/Oslo",
    ]

    # Here we add all events
    for e in sorted(entries, key=lambda x: x['dato']):
        date = e['dato']
        dtstart = date.strftime("%Y%m%d")
        dtend   = (date + timedelta(days=1)).strftime("%Y%m%d")
        summary = ics_escape(e['kommentar'] or 'Skolerute')
        desc    = ics_escape(
            f"Skole: {school}\nElevdag: {e['elev']}\nLæredag: {e['laer']}\nSFO-dag: {e['sfo']}"
        )
        uid_src = f"{dtstart}-{school}-{summary}"
        uid     = hashlib.md5(uid_src.encode("utf-8")).hexdigest() + "@skoleruten"

        lines += [
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{now_utc}",
            f"DTSTART;VALUE=DATE:{dtstart}",
            f"DTEND;VALUE=DATE:{dtend}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:{desc}",
            "TRANSP:TRANSPARENT",
            "END:VEVENT",
        ]

    lines.append("END:VCALENDAR")
    return "\n".join(lines)

def main():
    idx, data = read_rows(INPUT_FILE)
    per_school = {}

    for r in data:
        def get(col):
            i = idx[col]
            return r[i].strip() if i < len(r) and r[i] is not None else ''

        kommentar = get('kommentar')
        kommentar_clean = kommentar.strip()
        # skip pure weekend day lines
        if kommentar_clean and kommentar_clean.lower() in WEEKEND_LABELS:
            continue

        date_str = get('dato')
        if not date_str:
            continue
        d = datetime.strptime(date_str, '%Y-%m-%d')

        elev = get('elevdag').strip().lower()
        laer = get('laeredag').strip().lower()
        sfo  = get('sfodag').strip().lower()
        school = get('skole') or 'Ukjent'

        # Inclusion rule:
        # - comment exists -> include (overrides everything)
        # - otherwise: include ONLY if elevdag == yes
        include = False
        if kommentar_clean:
            include = True
            summary = kommentar_clean
        else:
            if elev in {'ja', 'yes', 'y', 'true', '1'}:
                include = True
                summary = 'Vanlig Skoledag'
            else:
                include = False

        if not include:
            continue

        entry = {
            'dato': d,
            'kommentar': summary,  # save clean title without school name
            'elev': elev,
            'laer': laer,
            'sfo': sfo,
        }
        per_school.setdefault(school, []).append(entry)

    os.makedirs(OUT_DIR, exist_ok=True)
    ics_files = []
    for school, entries in per_school.items():
        content = build_ics_for_school(school, entries)
        fname = f"{sanitize_filename(school)} skolerute 2025-26.ics"
        fpath = os.path.join(OUT_DIR, fname)
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(content)
        ics_files.append(fpath)

    # Create ZIP
    with zipfile.ZipFile(ZIP_NAME, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for f in ics_files:
            zf.write(f, arcname=os.path.basename(f))

    print(f"Created {len(ics_files)} files and packaged in '{ZIP_NAME}'")

if __name__ == "__main__":
    main()
