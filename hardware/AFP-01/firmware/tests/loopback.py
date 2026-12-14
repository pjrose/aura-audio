"""Round-trip between the production C protocol/input logic and Python mock. No serial hardware."""
import subprocess,sys,random,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from mock_host import Host,encode,validator
h=Host()
rng=random.Random(424242)
now=0
def step(value=None,key=0,count=0,dt=0):
    global now
    now+=dt
    frame=b'\n' if value is None else encode(value)
    pipe.stdin.write(f'{now} {key} {count} '.encode()+frame)
    pipe.stdin.flush()
    replies=[]
    while True:
        raw=pipe.stdout.readline()
        assert raw
        if raw.startswith(b'='):break
        msg=json.loads(raw);validator.validate(msg)
        replies.append(msg)
    return replies,list(map(int,raw.split()[1:]))
def check(snapshot):
    s=h.state
    assert snapshot==[1,s['volume_db_x10'],s['muted'],s['standby'],h.rev],snapshot
with subprocess.Popen([sys.argv[1]],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as pipe:
    hello,off=step()
    assert not off[0]
    welcome,state=h.process(hello[0])
    assert not step(welcome)[1][0]
    check(step(state)[1])
    assert step(h.frame('ping',seq=12))[0]==[h.frame('pong',seq=12)]
    for k in range(1000):
        if k%10==0:
            h.edit(volume_db_x10=rng.randrange(-550,-120))
            check(step(h.snapshot())[1])
        req,snapshot=step(count=rng.choice((-8,8)),dt=12)
        check(snapshot)
        assert len(req)==1 and req[0]['seq']==k+1
        h.state_first=bool(k%2);h.drop=k%17==0
        replies=h.process(req[0])
        assert not h.process(req[0])
        for reply in replies:_,snapshot=step(reply)
        check(snapshot)
    old=h.snapshot()
    assert step(None,0,0,31)[0]==[]
    step(None,1,0,1);step(None,1,0,30);step(None,0,0,18)
    mute,_=step(None,0,0,31)
    assert mute[0]['action']=='toggle_mute'
    for reply in h.process(mute[0]):_,snapshot=step(reply)
    check(snapshot)
    hello,off=step(count=8,dt=3000)
    assert not off[0] and len(hello)==1
    for reply in h.process(hello[0]):_,snapshot=step(reply,1,16)
    check(snapshot)
    req,snapshot=step(old,1,0,1600)
    assert not req
    check(snapshot)
    pipe.stdin.close()
    assert pipe.wait(timeout=3)==0
print('C to mock round trip OK. 1000 motions with duplicate attempts, 100 external edits, dropped ACKs, mute, timeout and stale snapshot.')
