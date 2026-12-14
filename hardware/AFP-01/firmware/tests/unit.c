#include "panel.h"
#include "power.h"
#include <stdio.h>
#include <assert.h>
#include <limits.h>
#include <string.h>
static Panel p;
static char last[256];
static unsigned messages;
static bool full;
static bool write_line(const char *s){
    if(full)return false;
    assert(strlen(s)<sizeof last);
    strcpy(last,s);messages++;return true;
}
static void bytes(uint32_t t,const char *b){
    while(*b)receive(&p,t,(uint8_t)*b++,write_line);
}
static void tick(uint32_t t,bool key,int count){service(&p,t,key,count,write_line,123);}
#define WELCOME "{\"v\":1,\"type\":\"welcome\",\"session\":\"s1\",\"heartbeat_ms\":1000}\r\n"
#define START "{\"v\":1,\"type\":\"state\",\"session\":\"s1\",\"rev\":"
#define REST ",\"mixer\":\"online\",\"earc\":\"earc\",\"codec\":\"PCM\",\"channels\":6,\"sample_rate_hz\":48000,\"audio_active\":true}\n"
#define NORMAL ",\"volume_db_x10\":-325,\"muted\":false,\"standby\":false" REST
#define STATE START "43" NORMAL
static void start(void){
    memset(&p,0,sizeof p);messages=0;last[0]=0;
    disconnect(&p,0);tick(0,false,32);
    assert(messages==1&&strstr(last,"hello"));
    bytes(0,WELCOME);assert(!p.online);bytes(0,STATE);assert(p.online);
    assert(p.state.rev==43&&p.state.gain==-325);
    messages=0;
}
static void spin(void){
    int q[]={0,1,3,2},sum=0;
    for(int i=0;i<256;i++){
        unsigned a=q[i%4],b=q[(i+1)%4];
        assert(!quad(a,a)&&quad(a,a^3)==2&&quad(b,a)==-1);
        sum+=quad(a,b);
    }
    assert(sum==256);
    for(int direction=-1;direction<=1;direction+=2){
        start();tick(0,false,-20);
        for(int i=1;i<=256;i++){
            if(!(i%60))bytes(i*12,STATE);
            tick(i*12,false,direction);
        }
        assert(messages==32&&!p.remainder);
        assert(strstr(last,direction>0?"\"delta_db_x10\":5}":"\"delta_db_x10\":-5}"));
    }
    start();tick(0,false,0);tick(12,false,-7);tick(24,false,7);
    assert(!messages&&!p.remainder);
    tick(36,false,32);assert(strstr(last,"\"delta_db_x10\":20"));
    full=true;tick(48,false,32);full=false;tick(60,false,0);
    assert(p.lost==1&&messages==1);
    for(int i=6;i<20;i++)tick(12*i,false,6);
    assert(p.speed>=360);
    tick(250,false,7);tick(280,false,0);assert(!p.remainder&&!p.ticks);
    puts("Quadrature, +/-16 dB per slow turn, invalid transitions, rate, reversal and no backlog OK");
}
static void presses(void){
    start();tick(0,true,0);tick(2000,true,0);tick(2001,false,0);tick(2031,false,0);
    assert(!messages);
    tick(2040,true,0);tick(2044,false,0);tick(2050,true,0);tick(2080,true,0);
    tick(2100,false,0);tick(2129,false,0);assert(!messages);
    tick(2130,false,0);assert(messages==1&&strstr(last,"toggle_mute"));
    for(int i=0;i<100;i++){
        start();tick(0,false,0);tick(30,false,0);tick(50,true,0);tick(80,true,0);
        tick(1549,true,0);assert(!messages);
        tick(1550,true,0);assert(messages==1&&strstr(last,"toggle_standby"));
        tick(1800,false,0);tick(1900,false,0);assert(messages==1);
        start();tick(0,false,0);tick(30,false,0);tick(50,true,0);tick(80,true,0);
        tick(1549,false,0);tick(1579,false,0);assert(messages==1&&strstr(last,"toggle_mute"));
    }
    puts("Held startup, bounce, 100 simulated short and 100 long boundary cases OK");
}
static void protocol(void){
    start();tick(0,false,0);tick(12,false,8);
    assert(p.seq==1);
    bytes(25,"{\"type\":\"ack\",\"session\":\"s1\",\"v\":1,\"seq\":1,\"result\":\"applied\",\"rev\":44}\n");
    assert(p.last_ack==1&&p.state.rev==43);
    bytes(30,START "44,\"volume_db_x10\":-320,\"muted\":true,\"standby\":false" REST);
    assert(p.state.muted&&p.state.gain==-320);
    bytes(32,STATE);bytes(33,START "44" NORMAL);assert(p.state.gain==-320&&p.stamp==30);
    bytes(34,WELCOME);assert(p.seq==1);
    bytes(41,START "45,\"volume_db_x10\":null,\"muted\":false,\"standby\":true" REST);
    tick(44,false,8);tick(56,false,8);assert(messages==1&&p.state.gain==INT_MIN);
    bytes(42,"{\"type\":\"ping\",\"v\":1,\"session\":\"s1\",\"seq\":8}\n");
    assert(messages==2&&strstr(last,"pong"));
    tick(3041,false,1);assert(!p.online&&!p.remainder&&strstr(last,"hello"));
    bytes(3041,WELCOME STATE);assert(!p.online);
    bytes(3042,"{\"type\":\"welcome\",\"session\":\"s2\",\"v\":1,\"heartbeat_ms\":500}\n");
    bytes(3043,STATE);assert(!p.online);
    char msg[]=STATE;strstr(msg,"s1")[1]='2';bytes(3044,msg);assert(p.online);
    tick(3044,true,32);tick(3056,true,0);assert(!p.seq);
    disconnect(&p,3060);assert(!p.online);
    puts("ACK/state order, stale rev, session replacement, null gain, standby, heartbeat expiry OK");
}
static void malformed(void){
    start();
    const char *bad[]={
        START "2147483648" NORMAL,START "44.1" NORMAL,START "044" NORMAL,START "44e0" NORMAL,
        START "44,\"v\":1" NORMAL,START "44,\"extra\":true" NORMAL,START "44}\n",
        START "44,\"volume_db_x10\":-1201,\"muted\":true,\"standby\":false" REST,
        START "44,\"volume_db_x10\":NaN,\"muted\":true,\"standby\":false" REST,
        START "44,\"volume_db_x10\":\"-325\",\"muted\":true,\"standby\":false" REST,
        START "44,\"volume_db_x10\":0,\"muted\":1,\"standby\":false" REST,
        START "44,\"volume_db_x10\":0,\"muted\":true,\"standby\":false,\"channels\":0" REST,
        "{\"v\":1,\"type\":\"welcome\",\"session\":\"xx\",\"heartbeat_ms\":1001}\n",
        "{,}\n","{\n","[]\n","{\"v\":1,}\n","{\"v\":1,\"type\":\"ping\"}\n","{\"\xff\":1}\n"};
    for(size_t i=0;i<sizeof bad/sizeof *bad;i++){
        bytes(20,bad[i]);assert(p.online&&p.stamp==0&&!messages);
    }
    char s[]=START "44" NORMAL;
    char tmp[sizeof s];
    const char *wrong[]={"PCM","48000","online","earc\",\"codec","6,\"sample","true}"};
    for(size_t i=0;i<sizeof wrong/sizeof *wrong;i++){
        strcpy(tmp,s);*strstr(tmp,wrong[i])='Z';bytes(30,tmp);assert(p.stamp==0);
    }
    for(int i=0;i<513;i++)receive(&p,50,' ',write_line);
    bytes(50,s);assert(p.state.rev==43);
    receive(&p,51,0,write_line);bytes(51,s);assert(p.state.rev==43);
    for(size_t i=strlen(s)-1;i<512;i++)receive(&p,52,' ',write_line);
    bytes(52,s);assert(p.state.rev==44);
    uint32_t seed=1;
    for(int i=0;i<200000;i++){
        seed=seed*1664525u+1013904223u;
        receive(&p,60,(uint8_t)(seed>>24),write_line);
    }
    assert(p.state.rev==44&&!messages);
    puts("Malformed frames, oversize discard, invalid enums/ranges, 512-byte boundary and deterministic noise OK");
}
static void display(void){
    start();
    uint8_t frame[8194]={11};frame[8193]=21;
    for(int i=-1200;i<=120;i++){
        p.state.gain=i;screen(&p,(uint32_t)(i+1200)*15000,frame+1);
        assert(frame[0]==11&&frame[8193]==21);
    }
    FILE *f=fopen("gain.pgm","wb");assert(f);
    p.state.gain=-325;screen(&p,30000,frame+1);fprintf(f,"P5\n256 64\n255\n");
    for(int i=1;i<=8192;i++){fputc(17*(frame[i]>>4),f);fputc(17*(frame[i]&15),f);}
    fclose(f);
    pattern(frame+1,true);
    for(int i=1;i<=8192;i++)assert(frame[i]==255);
    pattern(frame+1,false);
    for(int i=0;i<16;i++)assert(frame[1+32*128+8*i+1]==17*i);
    assert(frame[0]==11&&frame[8193]==21);
    p.activity=UINT32_MAX-1000;
    assert(brightness(&p,p.activity+59999)==8);
    assert(brightness(&p,p.activity+60000)==2);
    assert(!brightness(&p,p.activity+60000*BLANK_MINUTES));
    p.state.standby=true;
    assert(brightness(&p,p.activity+4999)==8&&!brightness(&p,p.activity+5000));
    puts("White/ramp fixtures, standby, dim and blank across rollover OK");
    Power x={0};
    uint32_t now=UINT32_MAX-30;
    assert(advance(&x,now,false)==OFF);assert(advance(&x,now,true)==CHARGING);
    assert(advance(&x,now+24,true)==CHARGING);assert(advance(&x,now+25,true)==RESET_HIGH);
    assert(advance(&x,now+34,true)==RESET_HIGH);assert(advance(&x,now+35,true)==RAMPING);
    assert(advance(&x,now+344,true)==RAMPING);assert(advance(&x,now+345,true)==DISPLAY);
    assert(advance(&x,now+346,false)==OFF);assert(advance(&x,now+347,true)==CHARGING);
    puts("Framebuffer range guards and gated power order across 32-bit clock rollover OK");
}
int main(void){spin();presses();protocol();malformed();display();return 0;}
