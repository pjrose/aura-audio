"""Build twice, compare UF2 and exercise the native firmware plus serial simulator."""
from pathlib import Path
import sys,os,hashlib,subprocess,shutil,tempfile
from PIL import Image
root=Path(__file__).resolve().parents[1]
a=root/'artifacts/revA'
out=a/'firmware'
out.mkdir(parents=True,exist_ok=True)
(a/'checks').mkdir(exist_ok=True)
sdk=Path(os.environ['PICO_SDK_PATH']).resolve()
tiny=sdk/'lib/tinyusb'
picodir=os.environ.get('picotool_DIR') or Path(shutil.which('picotool')).parent
os.environ['SOURCE_DATE_EPOCH']='1797206400'
def run(*argv):
    args=list(map(str,argv))
    print('>',subprocess.list2cmdline(args),file=log,flush=True)
    proc=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace')
    print(proc.stdout,'exit',proc.returncode,file=log,flush=True)
    if proc.returncode:print(proc.stdout[-1600:])
    proc.check_returncode()
    return proc.stdout.strip()
def configure(d,*args):
    run('cmake','-S',root/'firmware','-B',d,'-G','Ninja','-DCMAKE_BUILD_TYPE=Release',*args)
    run('cmake','--build',d,'--parallel','8')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
work=root.parents[1]/'.work'
work.mkdir(exist_ok=True)
if not __debug__:sys.exit('Run with assertions enabled')
with tempfile.TemporaryDirectory(dir=work,prefix='verify-') as tmp:
    base=Path(tmp)
    with (a/'checks/tests.log').open('w',encoding='utf8') as log:
        run('gcc','--version')
        run(sys.executable,'--version')
        d=base/'native'
        configure(d,'-DNATIVE=ON',f'-DPython3_EXECUTABLE={sys.executable}')
        run('ctest','--test-dir',d,'-V','--output-on-failure')
        Image.open(d/'gain.pgm').save(a/'checks/framebuffer.png')
    with (a/'checks/build.log').open('w',encoding='utf8') as log:
        print('SOURCE_DATE_EPOCH',os.environ['SOURCE_DATE_EPOCH'],file=log)
        for tool in ['arm-none-eabi-gcc','cmake','ninja']:run(tool,'--version')
        run('picotool','version')
        for repo,expected in [(sdk,'079c6f39023649b154152db30f1d781e884879bc'),(tiny,'86ad6e56c1700e85f1c5678607a762cfe3aa2f47')]:
            assert run('git','-C',repo,'rev-parse','HEAD')==expected
            assert not run('git','-C',repo,'status','--porcelain','--untracked-files=no')
        for name in ['first','second']:
            d=base/name
            configure(d,f'-Dpicotool_DIR={picodir}')
            run('arm-none-eabi-size',d/'afp.elf')
            run('picotool','info','-a',d/'afp.uf2')
            print(name,digest(d/'afp.uf2'),file=log)
        assert (base/'first/afp.uf2').read_bytes()==(base/'second/afp.uf2').read_bytes()
        print('Two independent build directories, UF2 byte comparison passed.',file=log)
        for file in ['afp.uf2','afp.elf','afp.elf.map']:shutil.copyfile(d/file,out/file)
        # Compile the bench-only option separately and keep it out of the release directory.
        configure(base/'fixture',f'-Dpicotool_DIR={picodir}','-DDISPLAY_FIXTURE=ON','-DMAX_ACCEL=1')
        run('picotool','info',base/'fixture/afp.uf2')
        print('Bench-only fixture compiled separately',digest(base/'fixture/afp.uf2'),file=log)
        shutil.copyfile(sdk/'LICENSE.TXT',out/'PICO-SDK-LICENSE.txt')
        shutil.copyfile(tiny/'LICENSE',out/'TINYUSB-LICENSE.txt')
        (out/'SHA256SUMS').write_text(''.join(f'{digest(f)}  {f.name}\n' for f in sorted(out.glob('afp.*'))))
print('Firmware verified',digest(out/'afp.uf2'))
