"""Write the JSON Schema and example frames without external dependencies."""
import json
from pathlib import Path
docs=Path(__file__).resolve().parents[1]/'docs'
def num(lo=1,hi=2147483647):return dict(type='integer',minimum=lo,maximum=hi)
def enum(*values):return dict(enum=list(values))
def optional(t):return dict(anyOf=[t,dict(type='null')])
session=dict(type='string',pattern='^[A-Za-z0-9_-]{1,32}$')
rev=num(0)
boolean=dict(type='boolean')
variants=[]
def variant(kind,**fields):
    props=dict(v=dict(const=1),type=dict(const=kind))
    if kind!='hello':props['session']=session
    props.update(fields)
    variants.append(dict(type='object',properties=props,required=list(props),additionalProperties=False))
variant('hello',device=enum('AFP-01','M5Stack'),fw=dict(type='string',maxLength=32),boot_id=session,cap=dict(type='array',uniqueItems=True,items=enum('button','encoder','oled')))
variant('welcome',heartbeat_ms=num(100,1000))
variant('state',rev=rev,volume_db_x10=optional(num(-1200,120)),muted=boolean,standby=boolean,
        mixer=enum('online','offline','unknown'),earc=enum('earc','arc','disconnected','negotiating','unknown'),
        codec=enum('PCM','AC3','EAC3','DTS','TRUEHD','ATMOS','UNKNOWN'),channels=optional(num(1,32)),
        sample_rate_hz=enum(None,32000,44100,48000,88200,96000,176400,192000),audio_active=boolean)
variant('command',seq=num(),action=enum('volume_delta'),delta_db_x10=enum(-20,-15,-10,-5,5,10,15,20))
variant('command',seq=num(),action=enum('toggle_mute','toggle_standby'))
variant('ack',seq=num(),result=enum('applied','rejected','unavailable'),rev=rev)
for t in ['ping','pong']:variant(t,seq=num())
schema={'$schema':'https://json-schema.org/draft/2020-12/schema','title':'AFP-01 CDC v1','oneOf':variants}
(docs/'protocol-v1.schema.json').write_text(json.dumps(schema,indent=2)+'\n')
src=(docs.parent/'audio_front_panel_pcb_spec.md').read_text(encoding='utf8').split('```json\n')[1].split('```')[0]
(docs/'examples.ndjson').write_text(src)
