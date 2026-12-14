"""Check local review artifacts. No network access, never orders or releases."""
import csv,hashlib,json,re,sys,subprocess,tempfile,zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image
from pypdf import PdfReader
from design import ROOT,A,H
if not __debug__:sys.exit("Assertions required")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks=A/'checks';fab=A/'fab';ass=A/'assembly';mech=ROOT/'mechanical';docs=ROOT/'docs'
log=checks/'package.log'
def note(*a):
    print(*a,flush=True)
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
def run(*args):
    note('>',subprocess.list2cmdline(list(map(str,args))))
    r=subprocess.run(args,capture_output=True,encoding='utf8',errors='replace')
    note(r.stdout,r.stderr,'exit',r.returncode)
    r.check_returncode()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def checkhash(p):
    for line in p.read_text().splitlines():
        digest,s=line.split('  ',1)
        assert sha(p.parent/s)==digest,s
log.write_text('AFP-01 A / ENGINEERING REVIEW / HOLD\n')
with tempfile.TemporaryDirectory() as td:
    run('kicad-cli','sch','erc','--exit-code-violations','-o',Path(td)/'erc',H/'AFP-01.kicad_sch')
    run('kicad-cli','pcb','drc','--refill-zones','--schematic-parity','--all-track-errors',
        '--exit-code-violations','-o',Path(td)/'drc',H/'AFP-01.kicad_pcb')
refs=docs/'refs'
sources=rows(refs/'sources.csv')
assert {r['file'] for r in sources}=={p.name for p in refs.iterdir() if p.name not in ['sources.csv','README.md']}
for r in sources:
    p=refs/r['file'];assert sha(p)==r['sha256'].lower(),p
    if p.suffix=='.zip':
        with zipfile.ZipFile(p) as z:assert z.testzip() is None
    if p.suffix=='.pdf':assert p.read_bytes().startswith(b'%PDF')
note(len(sources),'references verified by SHA-256, nested zip CRC checked')
models=re.findall(r'\(model\s+"([^"]+)"',(H/'AFP-01.kicad_pcb').read_text(encoding='utf8'))
assert models
for ref in models:
    assert ref.startswith('$'+'{KIPRJMOD}/') and (H/ref.split('/',1)[1]).is_file(),ref
note(len(models),'portable model paths',len(set(models)),'distinct')
for file in ['bom.csv','bom-delta.csv']:assert rows(ass/file)==rows(H/file)
parts={}
for row in rows(ass/'bom.csv'):
    refs=row['refs'].split()
    assert len(refs)==int(row['qty_per_board'])
    for ref in refs:
        assert ref not in parts
        parts[ref]=row
nodes=ET.parse(checks/'net.xml').findall('components/comp')
for comp in nodes:
    r=comp.attrib['ref'];actual={x.attrib['name']:x.text for x in comp.findall('fields/field')}
    assert actual.get('MPN')==parts[r]['MPN'],(r,actual,parts[r])
    assert actual['Assembly']==parts[r]['state'],r
smd=rows(ass/'smd.csv')
assert len(smd)==38 and all(r['Side']=='top' for r in smd)
assert {r['Ref'] for r in smd}=={r for r,p in parts.items() if p['state'] in ('OWN','BUY') and r not in ('DISP1','J2M','ENC1','SW1','J2')}
assert parts['JP1']['state']=='OPEN' and parts['SW2']['state']=='DNP'
note(len(nodes),'BOM MPN and population checks, 38 SMT placements, JP1 OPEN and SW2 DNP')
job=json.loads((fab/'AFP-01-job.gbrjob').read_text())
assert {p.name for p in fab.glob('*.gbr')}=={p['Path'] for p in job['FilesAttributes']}
assert len(list(fab.glob('*.gbr')))==10 and len(list(fab.glob('*.drl')))==2
assert len(list(fab.glob('*.svg')))==2
assert (checks/'AFP-01.d356').stat().st_size>10000
for p in A.glob('*.pdf'):assert len(PdfReader(p).pages)==1
assert len(list(A.glob('*.pdf')))==3
for p in A.rglob('*.png'):
    im=Image.open(p)
    if p.parent.name=='renders':
        # KiCad 10.0.6 emitted 4792 x 2072 for the requested 4800 x 2100.
        note(p.name,im.size)
        expected=(3200,1600) if p.name.startswith('enclosure') else (4792,2072)
        assert im.size==expected
    im.verify()
assert 'No component overlap flagged' in (checks/'clearance.log').read_text()
assert 'Total interference flags: 0' in (checks/'assembly.log').read_text()
assert 'USB nominal return samples solid' in (checks/'cam.log').read_text()
assert '100% tests passed' in (checks/'tests.log').read_text()
assert 'UF2 byte comparison passed' in (checks/'build.log').read_text()
checkhash(A/'firmware/SHA256SUMS')
note('Job paths, drills, IPC, single-page PDFs, images, test summaries and firmware hashes verified')
def bundle(label,files):
    path=A/f'AFP-01-A-{label}-REVIEW.zip'
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(set(files)):
            assert p.is_file() and p.stat().st_size,p
            name=p.relative_to(A if p.is_relative_to(A) else ROOT)
            z.write(p,name.as_posix())
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        note(path.name,len(z.namelist()),'files CRC OK')
bundle('fabrication',[*fab.iterdir(),checks/'drill.rpt',checks/'AFP-01.d356'])
bundle('assembly',[*ass.iterdir(),*A.glob('*.pdf'),*A.glob('placement*.png'),*A.glob('renders/*.png'),
                   docs/'pin-map.md',docs/'mechanical-stack.md',docs/'hardware-validation.md',docs/'power-budget.md'])
bundle('mechanical',[*mech.glob('*.step'),*mech.glob('*.dxf'),*mech.glob('*.stl'),docs/'mechanical-stack.md',
                     ass/'mechanical-hardware.csv',checks/'assembly.log',checks/'clearance.log',H/'libraries/models/LICENSE.txt',H/'libraries/models/README.md'])
manifest=A/'SHA256SUMS'
items=[p for p in A.rglob('*') if p.is_file() and p not in (manifest,log)]
assert all(p.stat().st_size for p in items)
manifest.write_text(''.join(f'{sha(p)}  {p.relative_to(A).as_posix()}\n' for p in sorted(items)))
checkhash(manifest)
note('SHA256SUMS readback OK for',len(items),'files. Manifest and this log excluded. REVIEW ONLY.')
