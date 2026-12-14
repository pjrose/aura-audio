#include "panel.h"
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

_Static_assert(BLANK_MINUTES>=5&&BLANK_MINUTES<=10,"invalid inactivity interval");
uint8_t brightness(const Panel *p,uint32_t now){
    uint32_t idle=now-p->activity;
    if(idle>=BLANK_MINUTES*60000u||(p->online&&p->state.standby&&idle>=5000))return 0;
    return idle>=60000?2:8;
}
void pattern(uint8_t *fb,bool white){
    // One-pixel border, rising left-to-right ramp and a top-left orientation mark.
    if(white){memset(fb,255,8192);return;}
    for(int y=0;y<64;y++)for(int x=0;x<128;x++){
        uint8_t pair=(x/8)*17;
        if(x==0)pair|=0xf0;
        if(y==0||y==63||(x<4&&y<8))pair=0xff;
        if(x>=124&&x<127&&y>=3&&y<9)pair=0;
        fb[y*128+x]=pair;
    }
}
// Original 5x7 raster, rows from the top. RAM packs the left pixel high.
static const char alphabet[]="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ-. de";
static const uint8_t font[][7]={
 {14,17,17,17,17,17,14},{4,12,4,4,4,4,14},{14,17,1,2,4,8,31},{30,1,1,14,1,1,30},
 {2,6,10,18,31,2,2},{31,16,16,30,1,1,30},{14,16,16,30,17,17,14},{31,1,2,4,8,8,8},
 {14,17,17,14,17,17,14},{14,17,17,15,1,1,14},
 {14,17,17,31,17,17,17},{30,17,17,30,17,17,30},{15,16,16,16,16,16,15},
 {30,17,17,17,17,17,30},{31,16,16,30,16,16,31},{31,16,16,30,16,16,16},
 {14,17,16,23,17,17,14},{17,17,17,31,17,17,17},{14,4,4,4,4,4,14},
 {7,2,2,2,2,18,12},{17,18,20,24,20,18,17},{16,16,16,16,16,16,31},
 {17,27,21,21,17,17,17},{17,25,25,21,19,19,17},{14,17,17,17,17,17,14},
 {30,17,17,30,16,16,16},{14,17,17,17,21,18,13},{30,17,17,30,20,18,17},
 {15,16,16,14,1,1,30},{31,4,4,4,4,4,4},{17,17,17,17,17,17,14},
 {17,17,17,17,17,10,4},{17,17,17,21,21,27,17},{17,17,10,4,10,17,17},
 {17,17,10,4,4,4,4},{31,1,2,4,8,16,31},{0,0,0,31,0,0,0},{0,0,0,0,0,6,6},{0},
 {1,1,15,17,17,17,15},{0,0,14,17,31,16,15}
};
static void line(uint8_t *b,const char *t,int y,int scale,int dx,uint8_t level){
    int x=(256-(int)strlen(t)*6*scale+scale)/2+dx;
    for(;*t;t++,x+=6*scale){
        char c=*t;if(c>='a'&&c<='z'&&!(c=='e'&&!strncmp(t,"eARC",4))&&!(c=='d'&&t[1]=='B'))c-=32;
        const char *g=strchr(alphabet,c);if(!g)continue;
        for(int j=0;j<scale*7;j++)for(int i=0;i<scale*5;i++){
            if(!(font[g-alphabet][j/scale]&(16>>(i/scale))))continue;
            if((unsigned)(x+i)<256&&(unsigned)(y+j)<64)
                b[(y+j)*128+(x+i)/2]|=level<<(((x+i)&1)?0:4);
        }
    }
}
void screen(const Panel *p,uint32_t now,uint8_t *b){
    memset(b,0,8192);
    int dx=(int)(now/15000%5)-2;
    const State *s=&p->state;
    const char *msg=!p->online?(p->failed?"HOST OFFLINE":"CONNECTING"):
        s->standby?"STANDBY":strcmp(s->mixer,"online")?"MIXER OFFLINE":s->muted?"MUTED":NULL;
    if(msg)line(b,msg,21,strlen(msg)>9?3:4,dx,12);
    else {
        char db[20]="--";
        if(s->gain!=INT_MIN)snprintf(db,sizeof db,"%s%d.%d",s->gain<0?"-":"",abs(s->gain)/10,abs(s->gain)%10);
        line(b,db,3,5,dx,14);
    }
    if(!p->online||s->standby)return;
    char status[48],ch[10]="--";
    if(s->channels)snprintf(ch,sizeof ch,"%d",s->channels);
    const char *link=!strcmp(s->link,"earc")?"eARC":!strcmp(s->link,"unknown")?"--":s->link;
    if(!s->audio)snprintf(status,sizeof status,"%s%s",link,!strcmp(s->link,"disconnected")?"":"  NO AUDIO");
    else snprintf(status,sizeof status,"%s %s %sCH",link,!strcmp(s->codec,"UNKNOWN")?"--":s->codec,ch);
    line(b,status,48,strlen(status)>20?1:2,dx,9);
    if(!msg)line(b,"dB",23,2,109,8);
}
