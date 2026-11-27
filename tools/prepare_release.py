"""Set author-selected publication metadata and refresh the local release."""
from pathlib import Path
from datetime import date
from urllib.parse import urlsplit
import argparse, json, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--url', required=True, help='Actual final public article URL')
    p.add_argument('--date', required=True, help='Actual publication date, YYYY-MM-DD')
    args = p.parse_args()
    published = date.fromisoformat(args.date).isoformat()
    url = urlsplit(args.url)
    if url.scheme != 'https' or not url.netloc or url.query or url.fragment:
        p.error('Use a complete HTTPS article URL without query or fragment.')
    cfg_path = ROOT / 'site.json'
    cfg = json.loads(cfg_path.read_text(encoding='utf-8'))
    cfg.update(canonical_url=args.url, publication_date=published)
    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    for script in ['build_site.py', 'check_site.py', 'package_site.py']:
        subprocess.run([sys.executable, '-B', str(ROOT/'tools'/script)], cwd=ROOT, check=True)
    print('Prepared local publication metadata and ZIP. Nothing was pushed or deployed.')

if __name__ == '__main__':
    main()
