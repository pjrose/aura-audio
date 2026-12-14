// Native harness. Prefix one raw host line with "time_ms button counts ".
#include "panel.h"
#include <stdio.h>
#include <string.h>
static bool send_line(const char *s){return fputs(s,stdout)>=0;}
int main(void){
    Panel p={0};
    disconnect(&p,0);
    char line[1024];
    while(fgets(line,sizeof line,stdin)){
        unsigned t,key;
        int n,used;
        if(sscanf(line,"%u %u %d %n",&t,&key,&n,&used)!=3)return 1;
        for(char *s=line+used;*s;s++)receive(&p,t,*s,send_line);
        service(&p,t,key!=0,n,send_line,0xbeef);
        printf("= %d %d %d %d %u\n",p.online,p.state.gain,p.state.muted,p.state.standby,(unsigned)p.state.rev);
        fflush(stdout);
    }
    return 0;
}
