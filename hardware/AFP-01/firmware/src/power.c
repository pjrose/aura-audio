#include "power.h"
Phase advance(Power *p,uint32_t now,bool active){
    Phase next=p->phase;
    uint32_t age=now-p->since;
    if(!active)next=OFF;
    else switch(next){
        case OFF: next=CHARGING;break;
        case CHARGING: if(age>=25)next=RESET_HIGH;break;
        case RESET_HIGH: if(age>=10)next=RAMPING;break;
        // SSD1322 fig. 8-14 also requires >=300 ms from stable VCI to first command.
        case RAMPING: if(age>=310)next=DISPLAY;break;
        case DISPLAY: break;
    }
    if(next!=p->phase)p->since=now;
    return p->phase=next;
}
