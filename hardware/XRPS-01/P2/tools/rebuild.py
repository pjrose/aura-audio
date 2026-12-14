"""P2 routing study. Run on a saved copy with KiCad closed. Replaces generated P2 files only."""
import os,sys,subprocess,shutil
from pathlib import Path
from hashlib import sha256
root=Path(__file__).resolve().parents[1]
os.chdir(root)
cli=os.environ.get('KICAD_CLI') or shutil.which('kicad-cli') or 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
def run(*args):subprocess.run(args,check=True)
def generate(*names):
    for n in names:run(sys.executable,'tools/'+n+'.py')
for d in ['hardware/libraries/models','hardware/libraries/XRPS.pretty','output/checks','output/views','output/pdf']:
    Path(d).mkdir(parents=True,exist_ok=True)
run(cli,'version')
s='hardware/XRPS-01.kicad_sch'
b='hardware/XRPS-01.kicad_pcb'
generate('bom','schematic')
run(cli,'sch','export','netlist','--format','kicadxml','-o','output/checks/net.xml',s)
generate('models','board')
run(cli,'sch','erc','--severity-all','--exit-code-violations','-o','output/checks/ERC.rpt',s)
run(cli,'pcb','drc','--refill-zones','--save-board','--schematic-parity','--all-track-errors',
    '--severity-all','--exit-code-violations','-o','output/checks/DRC.rpt',b)
run(cli,'sch','export','pdf','-o','output/pdf/XRPS-01-P2-schematic.pdf',s)
generate('drawing','drop')
run(cli,'pcb','export','step','--force','--drill-origin','-o','output/XRPS-01-P2-ENVELOPE.step',b)
for side in ['top','bottom']:
    run(cli,'pcb','render','--side',side,'--width','2400','--height','1440','--quality','high','--background','opaque',
        '--use-board-stackup-colors','--zoom','1.15','-o','output/views/'+side+'.png',b)
generate('verify')
dst=Path('output/checks/study.sha256')
allfiles=[p for p in sorted(Path('.').rglob('*')) if p.is_file() and p!=dst and (p.parts[0] in
    ('hardware','output','tools') or p.name in ('BOM.csv','pinout.csv')) and p.suffix not in ('.pyc','.kicad_prl','.lck','.zip') and 'backups' not in str(p)]
dst.write_text(''.join(sha256(p.read_bytes()).hexdigest()+'  '+p.as_posix()+'\n' for p in allfiles),encoding='utf-8')
