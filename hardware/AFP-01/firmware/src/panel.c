#include "panel.h"
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include <limits.h>

_Static_assert(MAX_ACCEL >= 1 && MAX_ACCEL <= 3,"invalid acceleration limit");
// Host frames are flat ASCII-token objects. No dynamic allocation or unescaping.
enum key {V,TYPE,SESSION,HEART,REV,GAIN,MUTE,STANDBY,MIXER,LINK,CODEC,CHANNELS,RATE,AUDIO,SEQ,RESULT,KEYS};
static const char *const keys[KEYS]={
    "v","type","session","heartbeat_ms","rev","volume_db_x10","muted","standby",
    "mixer","earc","codec","channels","sample_rate_hz","audio_active","seq","result"};
typedef struct {char val[KEYS][34]; unsigned seen,strings;} Frame;
static void space(char **s){while(**s==' '||**s=='\t'||**s=='\r')++*s;}
static bool token(char **s,char *dest,bool quoted){
    int n=0;
    if(quoted)++*s;
    for(;;){
        char c=**s;
        if(!((c>='A'&&c<='Z')||(c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='_'||c=='-'))break;
        if(n==32)return false;
        dest[n++]=c;++*s;
    }
    dest[n]=0;
    if(quoted&&*(*s)++!='"')return false;
    return n>0;
}
static bool parse(Frame *f,char *s){
    space(&s);if(*s++!='{')return false;
    for(;;){
        char name[34];
        space(&s);if(*s!='"'||!token(&s,name,true))return false;
        int k=0;while(k<KEYS&&strcmp(keys[k],name))++k;
        if(k==KEYS||(f->seen&(1u<<k)))return false;
        f->seen|=1u<<k;
        space(&s);if(*s++!=':')return false;
        space(&s);bool q=*s=='"';if(q)f->strings|=1u<<k;
        if(!token(&s,f->val[k],q))return false;
        space(&s);
        if(*s=='}'){++s;space(&s);return *s==0;}
        if(*s++!=',')return false;
    }
}
static int number(const char *s,int lo,int hi){
    bool minus=*s=='-';if(minus)++s;
    if(!*s||(s[0]=='0'&&s[1]))return INT_MIN;
    int64_t n=0;
    for(;*s;++s){
        if(*s<'0'||*s>'9')return INT_MIN;
        n=n*10+(*s-'0');
        if(n>INT_MAX)return INT_MIN;
    }
    if(minus)n=-n;
    return n<lo||n>hi?INT_MIN:(int)n;
}
static bool choice(const char *s,const char *opts){
    size_t n=strlen(s);
    while(*opts){
        size_t m=strcspn(opts," ");
        if(n==m&&!memcmp(s,opts,m))return true;
        opts+=m;if(*opts)opts++;
    }
    return false;
}
int quad(unsigned a,unsigned b){
    // A is bit 0. CW 00 -> 01 -> 11 -> 10 -> 00. 2 flags a skipped transition.
    static const int8_t step[16]={0,1,-1,2, -1,0,2,1, 1,2,0,-1, 2,-1,1,0};
    return step[(a&3)*4+(b&3)];
}
static void clear_inputs(Panel *p,uint32_t now){
    p->baseline=false;p->armed=false;p->long_sent=false;
    p->direction=p->ticks=p->speed=p->remainder=0;p->window=now;
}
void disconnect(Panel *p,uint32_t now){
    if(*p->session)strcpy(p->previous,p->session);
    p->failed=p->failed||p->online||*p->session;
    p->online=false;p->session[0]=0;p->used=0;p->discard=false;
    p->hello=now-1000u;p->activity=now;
    clear_inputs(p,now);
}
static void expire(Panel *p,uint32_t now){
    if(*p->session&&now-p->stamp>=OFFLINE_MS)disconnect(p,now);
}
#define BIT(k) (1u<<(k))
#define BASE (BIT(V)|BIT(TYPE)|BIT(SESSION))
#define STR (BIT(TYPE)|BIT(SESSION))
static void process(Panel *p,uint32_t now,Send send){
    static Frame f; // Single foreground parser, no IRQ access. Keep scratch off stack.
    memset(&f,0,sizeof f);
    if(!parse(&f,p->rx)||strcmp(f.val[V],"1"))return;
    char (*v)[34]=f.val;
    if(!strcmp(v[TYPE],"welcome")){
        if(f.seen!=(BASE|BIT(HEART))||f.strings!=STR||number(v[HEART],100,1000)<0)return;
        if(*p->session||!strcmp(p->previous,v[SESSION]))return;
        disconnect(p,now);strcpy(p->session,v[SESSION]);
        p->seq=p->last_ack=0;p->stamp=now;p->failed=false;
        return;
    }
    if(!*p->session||strcmp(v[SESSION],p->session))return;
    int seq=number(v[SEQ],1,INT_MAX);
    if(!strcmp(v[TYPE],"ping")&&f.seen==(BASE|BIT(SEQ))&&f.strings==STR&&seq>0){
        char msg[128];
        snprintf(msg,sizeof msg,"{\"v\":1,\"type\":\"pong\",\"session\":\"%s\",\"seq\":%d}\n",p->session,seq);
        if(!send(msg))++p->lost;
        return; // A ping alone does not make a stale mixer snapshot current.
    }
    int rev=number(v[REV],0,INT_MAX);
    if(rev<0)return;
    if(!strcmp(v[TYPE],"ack")){
        if(f.seen==(BASE|BIT(SEQ)|BIT(RESULT)|BIT(REV))&&f.strings==(STR|BIT(RESULT))&&
           seq>0&&(uint32_t)seq<=p->seq&&(uint32_t)seq>p->last_ack&&choice(v[RESULT],"applied rejected unavailable"))
            p->last_ack=(uint32_t)seq;
        return;
    }
    if(strcmp(v[TYPE],"state")||f.seen!=(BIT(SEQ)-1-BIT(HEART))||
       f.strings!=(STR|BIT(MIXER)|BIT(LINK)|BIT(CODEC)))return;
    if(!choice(v[MUTE],"true false")||!choice(v[STANDBY],"true false")||
       !choice(v[AUDIO],"true false")||!choice(v[MIXER],"online offline unknown")||
       !choice(v[LINK],"earc arc disconnected negotiating unknown")||
       !choice(v[CODEC],"PCM AC3 EAC3 DTS TRUEHD ATMOS UNKNOWN")||
       !choice(v[RATE],"null 32000 44100 48000 88200 96000 176400 192000"))return;
    State s={0};
    s.rev=rev;s.gain=!strcmp(v[GAIN],"null")?INT_MIN:number(v[GAIN],-1200,120);
    s.channels=!strcmp(v[CHANNELS],"null")?0:number(v[CHANNELS],1,32);
    if((s.gain==INT_MIN&&strcmp(v[GAIN],"null"))||s.channels<0)return;
    s.rate=atoi(v[RATE]);s.audio=v[AUDIO][0]=='t';s.standby=v[STANDBY][0]=='t';s.muted=v[MUTE][0]=='t';
    strcpy(s.codec,v[CODEC]);strcpy(s.mixer,v[MIXER]);strcpy(s.link,v[LINK]);
    if(p->online&&s.rev<p->state.rev)return;
    if(p->online&&s.rev==p->state.rev){
        const State *o=&p->state;
        if(o->gain==s.gain&&o->channels==s.channels&&o->rate==s.rate&&o->muted==s.muted&&
           o->standby==s.standby&&o->audio==s.audio&&!strcmp(o->link,s.link)&&
           !strcmp(o->codec,s.codec)&&!strcmp(o->mixer,s.mixer))p->stamp=now;
        return;
    }
    if(!p->online||s.standby!=p->state.standby||strcmp(s.mixer,p->state.mixer)||
       (s.gain==INT_MIN)!=(p->state.gain==INT_MIN))clear_inputs(p,now);
    if(!p->online||s.standby!=p->state.standby||s.muted!=p->state.muted||
       s.gain!=p->state.gain||strcmp(s.mixer,p->state.mixer))p->activity=now;
    p->online=true;p->state=s;p->stamp=now;
}
void receive(Panel *p,uint32_t now,uint8_t c,Send send){
    expire(p,now);
    if(c=='\n'){
        if(p->used&&p->rx[p->used-1]=='\r')--p->used;
        if(!p->discard&&p->used<=FRAME){
            p->rx[p->used]=0;process(p,now,send);
        }
        p->used=0;p->discard=false;
    }else if(!c||c>127||p->used>=FRAME+1)p->discard=true;
    else if(!p->discard)p->rx[p->used++]=(char)c;
}
static void command(Panel *p,const char *action,int delta,uint32_t now,Send send){
    if(p->seq==INT_MAX){disconnect(p,now);return;}
    char msg[200],suffix[40]="";
    if(delta)snprintf(suffix,sizeof suffix,",\"delta_db_x10\":%d",delta);
    snprintf(msg,sizeof msg,"{\"v\":1,\"type\":\"command\",\"session\":\"%s\",\"seq\":%lu,\"action\":\"%s\"%s}\n",
             p->session,(unsigned long)++p->seq,action,suffix);
    if(!send(msg))++p->lost; // Never replay a toggle or spill a burst into the next time slice.
}
void service(Panel *p,uint32_t now,bool down,int counts,Send send,uint32_t boot){
    expire(p,now);
    if(!p->online){
        if(!*p->session&&now-p->hello>=1000){
            char msg[192];
            snprintf(msg,sizeof msg,"{\"v\":1,\"type\":\"hello\",\"device\":\"AFP-01\",\"fw\":\"" FW_VERSION
                     "\",\"boot_id\":\"%08lx\",\"cap\":[\"encoder\",\"button\",\"oled\"]}\n",(unsigned long)boot);
            if(send(msg))p->hello=now;
        }
        return;
    }
    if(!p->baseline){
        p->baseline=true;p->raw=p->down=down;p->changed=now;
        p->armed=false;p->window=now;return;
    }
    if(counts||down!=p->raw)p->activity=now;
    if(down!=p->raw){p->raw=down;p->changed=now;}
    if(now-p->changed>=30){
        if(p->down!=p->raw){
            p->down=p->raw;
            if(p->down){p->pressed=p->changed;p->long_sent=false;}
            else if(p->armed&&!p->long_sent){
                if(p->changed-p->pressed>=1500)command(p,"toggle_standby",0,now,send);
                else if(!p->state.standby&&!strcmp(p->state.mixer,"online"))command(p,"toggle_mute",0,now,send);
            }
        }
        if(!p->raw)p->armed=true;
    }
    if(p->armed&&p->down&&down&&!p->long_sent&&now-p->pressed>=1500){
        p->long_sent=true;command(p,"toggle_standby",0,now,send);
    }
    if(p->state.standby||p->state.gain==INT_MIN||strcmp(p->state.mixer,"online"))return;
    uint32_t elapsed=now-p->window;
    if(elapsed>=30||counts>32||counts< -32){
        p->direction=p->ticks=p->speed=p->remainder=0;p->window=now;return;
    }
    p->ticks+=counts;
    if(elapsed<12)return;
    int t=p->ticks;p->ticks=0;p->window=now;
    if(t>32||t< -32){p->remainder=0;return;}
    if(t){
        int dir=t<0?-1:1;
        if(dir!=p->direction)p->speed=0;
        p->direction=dir;
    }
    p->speed=(3*p->speed+abs(t)*1000/(int)elapsed)/4;
    int mult=p->speed>=360?3:p->speed>=160?2:1;
    if(mult>MAX_ACCEL)mult=MAX_ACCEL;
    int total=p->remainder+t*mult,steps=total/8;
    p->remainder=total%8;
    if(steps>4)steps=4;
    if(steps< -4)steps=-4;
    if(steps)command(p,"volume_delta",steps*5,now,send);
}
