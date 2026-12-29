"""Check every unpacked delivery file against SHA256SUMS.txt. No dependencies."""
from pathlib import Path
import hashlib,sys
root=Path(__file__).resolve().parents[1]
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for data in iter(lambda:f.read(2**20),b''): h.update(data)
    return h.hexdigest()
def main():
    rows=(root/'SHA256SUMS.txt').read_text('utf-8').splitlines()
    errors=[]
    for row in rows:
        expected,rel=row.split('  ',1)
        p=(root/rel).resolve()
        if not p.is_relative_to(root):raise ValueError('Not a project file')
        if not p.is_file() or digest(p)!=expected:errors.append(rel)
    if errors:
        print('Missing or changed:',*errors,sep='\n')
        return 1
    print('OK:',len(rows),'files match the delivery checksums.')
    return 0
if __name__=='__main__':sys.exit(main())
