"""Create a checked public ZIP from an explicit allowlist; never deletes inputs."""
from pathlib import Path
import hashlib, json, zipfile
from check_site import check

ROOT=Path(__file__).resolve().parents[1]
FILES=['index.html','evidence.html','sources.html','companion.html','article.md','evidence.md','sources.md',
       'site.json','citation.bib','references.bib','README.md','VALIDATION.md','LICENSE',
       'THIRD_PARTY_NOTICES.md','requirements.txt','package.json','package-lock.json',
       '.nojekyll','.gitignore','.gitattributes']
DIRS=['assets','companion','evidence','tools']

def main():
    check()
    entries=[ROOT/n for n in FILES]
    for name in DIRS:
        entries += [p for p in (ROOT/name).rglob('*') if p.is_file() and
                    '__pycache__' not in p.parts and p.name != 'collect_evidence.py' and p.suffix not in ('.pyc','.pyo')]
    entries=sorted(set(entries),key=lambda p:p.relative_to(ROOT).as_posix())
    for p in entries:
        assert p.is_file() and p.resolve().is_relative_to(ROOT)
    manifest={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in entries}
    out=ROOT/'release'; out.mkdir(exist_ok=True)
    archive=out/'grpo-mechanism-audit.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in entries:z.write(p,p.relative_to(ROOT).as_posix())
        z.writestr('release-manifest.json',json.dumps({'algorithm':'sha256','files':manifest},indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
        assert not any(x.startswith(('.preview/','node_modules/','release/')) for x in z.namelist())
    sha=hashlib.sha256(archive.read_bytes()).hexdigest()
    (out/'SHA256SUMS.txt').write_text(sha+'  '+archive.name+'\n',encoding='utf-8')
    print(f'Packaged {len(entries)} files, {archive.stat().st_size/1048576:.2f} MiB: {archive}')
    print('Every packaged byte was hash-verified. Planning documents and installed dependencies excluded.')

if __name__=='__main__':main()
