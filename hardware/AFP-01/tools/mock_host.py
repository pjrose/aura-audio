"""Serial simulator, no network or audio side effects. python mock_host.py --help"""
import argparse,json,sys,secrets,time
from pathlib import Path
import jsonschema
from collections import deque
from threading import Thread
schema=json.loads((Path(__file__).resolve().parents[1]/'docs/protocol-v1.schema.json').read_text())
validator=jsonschema.Draft202012Validator(schema)
def encode(obj):
    validator.validate(obj)
    data=json.dumps(obj,separators=(',',':'),allow_nan=False).encode()
    if len(data)>512:raise ValueError('oversize')
    return data+b'\n'
def strict_pairs(pairs):
    obj=dict(pairs)
    if len(obj)!=len(pairs):raise ValueError('duplicate')
    return obj
def invalid(_):raise ValueError('integer tokens only')
class Lines:
    def __init__(self):
        self.b=bytearray()
        self.discard=False
    def feed(self,data):
        for c in data:
            if c==10:
                raw=self.b.removesuffix(b'\r')
                self.b.clear()
                ok=not self.discard and len(raw)<=512
                self.discard=False
                if ok:
                    try:
                        obj=json.loads(raw.decode(),object_pairs_hook=strict_pairs,parse_float=invalid,parse_constant=invalid)
                        if validator.is_valid(obj):yield obj
                    except (ValueError,RecursionError):pass
            elif len(self.b)>=513:self.discard=True
            elif not self.discard:self.b.append(c)
class Host:
    def __init__(self,cap=-100):
        self.session=None
        self.state=dict(volume_db_x10=-325,muted=False,standby=False,mixer='online',earc='earc',codec='PCM',
                        channels=6,sample_rate_hz=48000,audio_active=True)
        self.rev=1
        self.cap=cap
        self.drop=False
        self.state_first=False
        self.high=0
    def frame(self,t,**fields):
        return dict(type=t,v=1,session=self.session,**fields)
    def snapshot(self):
        return self.frame('state',rev=self.rev,**self.state)
    def edit(self,**fields):
        new=self.state|fields
        if new.get('volume_db_x10') is not None:new['volume_db_x10']=min(new['volume_db_x10'],self.cap)
        validator.validate(self.frame('state',rev=self.rev+1,**new))
        self.state=new;self.rev+=1
    def process(self,msg):
        if not validator.is_valid(msg):return []
        if msg['type']=='hello':
            self.session=secrets.token_hex(12)
            self.high=0
            return [self.frame('welcome',heartbeat_ms=1000),self.snapshot()]
        if msg['session']!=self.session:return []
        if msg['type']=='ping':return [self.frame('pong',seq=msg['seq'])]
        if msg['type']!='command' or msg['seq']<=self.high:return []
        self.high=msg['seq']
        s=self.state
        action=msg['action']
        result='applied'
        if action=='toggle_standby':self.edit(standby=not s['standby'])
        elif s['standby'] or s['mixer']!='online':result='unavailable'
        elif action=='toggle_mute':self.edit(muted=not s['muted'])
        elif s['volume_db_x10'] is None:result='unavailable'
        else:self.edit(volume_db_x10=max(-1200,s['volume_db_x10']+msg['delta_db_x10']))
        ack=self.frame('ack',seq=self.high,result=result,rev=self.rev)
        if self.drop:
            self.drop=False
            return [self.snapshot()]
        return [self.snapshot(),ack] if self.state_first else [ack,self.snapshot()]

def main():
    import serial
    ap=argparse.ArgumentParser(description='AFP simulator: use a serial by-id path, no real mixer')
    ap.add_argument('port')
    ap.add_argument('--script',type=Path,help='each line "seconds instruction", elapsed since port opened')
    ap.add_argument('--state',type=json.loads,default={},help='initial JSON state changes')
    opts=ap.parse_args()
    host=Host();lines=Lines()
    actions=deque()
    script=deque((float(t),op) for t,op in (s.split(maxsplit=1) for s in opts.script.read_text().splitlines() if s.strip())) if opts.script else deque()
    def console():
        for line in sys.stdin:actions.append(line.strip())
    Thread(target=console,daemon=True).start()
    print('state {JSON patch}, pause N, disconnect N, malformed, oversize, drop, reverse, quit',flush=True)
    with serial.Serial(opts.port,115200,timeout=.02,write_timeout=.2) as port:
        start=time.monotonic();until=next_state=0
        while True:
            now=time.monotonic()
            if script and now-start>=script[0][0]:actions.append(script.popleft()[1])
            if actions:
                line=actions.popleft()
                op,_,args=line.partition(' ')
                if op=='quit':return
                if op in ('pause','disconnect'):
                    host.session=None;until=now+float(args)
                    if op=='disconnect':port.dtr=False
                elif op=='malformed':port.write(b'{"v":,}\n')
                elif op=='oversize':port.write(b' '*540+b'{}\n')
                elif op=='drop':host.drop=True
                elif op=='reverse':host.state_first=not host.state_first
                elif op=='state' and host.session:
                    try:host.edit(**json.loads(args));next_state=0
                    except (TypeError,ValueError,jsonschema.ValidationError) as e:print(str(e)[:140])
            if now>=until and not port.dtr:port.dtr=True
            for msg in lines.feed(port.read(max(1,min(1024,port.in_waiting)))):
                if now<until:continue
                print(round(now-start,4),msg,flush=True)
                replies=host.process(msg)
                if msg['type']=='hello' and opts.state:
                    host.edit(**opts.state);replies[-1]=host.snapshot();opts.state={}
                for reply in replies:port.write(encode(reply))
                if replies:next_state=now+.8
            if host.session and now>=next_state:
                port.write(encode(host.snapshot()));next_state=now+.8
if __name__=='__main__':main()
