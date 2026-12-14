"""Check the actual editable KiCad sources (no regeneration) and export REVIEW evidence."""
import sys,shutil,subprocess,hashlib
from pathlib import Path
from design import H,A,ROOT
B=H/'AFP-01.kicad_pcb'; C=H/'AFP-01.kicad_sch'
def run(*args):
    cmd=['kicad-cli',*map(str,args)]
    r=subprocess.run(cmd,cwd=H,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace')
    log.write(subprocess.list2cmdline(cmd).replace(str(ROOT),'..')+'\nexit '+str(r.returncode)+'\n'+r.stdout.replace(str(ROOT),'..')+'\n');log.flush()
    print(' '.join(cmd[1:3]),r.returncode,r.stdout.strip().splitlines()[-1:] if not r.returncode else r.stdout[-800:],flush=True)
    r.check_returncode()
for d in ('checks','renders','copper-and-plane-review','fab','assembly'):(A/d).mkdir(exist_ok=True,parents=True)
with open(A/'checks/kicad.log','w',encoding='utf8') as log:
    run('version')
    run('sch','erc','--exit-code-violations','-o',A/'checks/erc.rpt',C)
    run('pcb','drc','--all-track-errors','--refill-zones','--schematic-parity','--exit-code-violations','-o',A/'checks/drc.rpt',B)
    run('sch','export','netlist','--format','kicadxml','-o',A/'checks/net.xml',C)
    run('sch','export','pdf','-o',A/'schematic.pdf',C)
    layers='F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'
    run('pcb','export','gerbers','--layers',layers,'--check-zones','--no-protel-ext','-o',str(A/'fab')+'/',B)
    run('pcb','export','drill','--excellon-separate-th','--generate-map','--map-format','svg','--generate-report','--report-path',A/'checks/drill.rpt','-o',str(A/'fab')+'/',B)
    run('pcb','export','ipcd356','-o',A/'checks/AFP-01.d356',B)
    for mode,args in [('smd',['--smd-only','--exclude-dnp']),('all',[])]:
        run('pcb','export','pos','--format','csv','--units','mm','--use-drill-file-origin',*args,'-o',A/f'assembly/{mode}.csv',B)
    for file in ['bom.csv','bom-delta.csv']:shutil.copyfile(H/file,A/'assembly'/file)
    for side,tag in [('F','top'),('B','bottom')]:
        run('pcb','export','pdf','--mode-single','--black-and-white','--layers',f'{side}.Silkscreen,{side}.Fab,{side}.Cu,Edge.Cuts','--drill-shape-opt','2','--scale','1',*(['--mirror'] if side=='B' else []),'-o',A/f'assembly-{tag}.pdf',B)
    from placement import annotate
    for tag in ('top','bottom'):annotate(tag)
    log.write("1:1 assembly annotations and pdftoppm PNG exports, exit 0\n")
    if '--fast' not in sys.argv:
        for side,name,angle,zoom in [('top','rear','0,0,0',1.94),('bottom','controls','0,0,0',1.94),('top','inside','-24,0,-6',1.80),('bottom','shaft','-34,0,5',1.74)]:
            run('pcb','render','--side',side,'--quality','high','--background','opaque','--use-board-stackup-colors','--width','4800','--height','2100','--rotate',angle,'--zoom',zoom,'-o',A/f'renders/{name}.png',B)
        run('pcb','export','step','-f','--no-extra-pad-thickness','--user-origin','40x124mm','--no-dnp','-o',ROOT/'mechanical/carrier.step',B)
assert all(f.stat().st_size>0 for f in A.rglob('*') if f.is_file())
