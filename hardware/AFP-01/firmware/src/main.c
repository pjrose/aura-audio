#include <string.h>
#include "pico/stdlib.h"
#include "pico/rand.h"
#include "hardware/spi.h"
#include "hardware/watchdog.h"
#include "hardware/sync.h"
#include "tusb.h"
#include "device/dcd.h"
#include "panel.h"
#include "power.h"
enum { A=2,B=3,SELECT_N=13,KEY=14,DC=16,CS=17,SCK=18,TX=19,RES=20,BOOST=21,AUX=22,REG=26 };
static Panel panel;
static Power power;
static volatile bool bus_reset,session_reset;
static volatile int motion;
static volatile unsigned errors,prev;
static uint8_t pixels[8192];
static size_t offset=sizeof pixels;
static uint32_t refresh;
static bool lit,dirty,fixture_pending,was_dtr;
static uint8_t contrast;
static uint32_t ms(void){return to_ms_since_boot(get_absolute_time());}
static inline unsigned sample(void){return (gpio_get_all()>>A)&3;}
static void edges(uint gpio,uint32_t events){
    (void)gpio;(void)events;
    unsigned ab=sample();
    int d=quad(prev,ab);prev=ab;
    if(d==2){errors++;return;}
    if(motion>-64&&motion<64)motion+=d;
}
static int take_counts(void){
    uint32_t s=save_and_disable_interrupts();
    int value=motion;motion=0;panel.invalid=errors;
    restore_interrupts(s);
    return value;
}
void tud_event_hook_cb(uint8_t port,uint32_t event,bool irq){
    (void)port;(void)irq;
    if(event==DCD_EVENT_BUS_RESET||event==DCD_EVENT_UNPLUGGED)bus_reset=true;
}
void tud_mount_cb(void){session_reset=true;}
void tud_umount_cb(void){bus_reset=true;}
void tud_suspend_cb(bool wake){(void)wake;bus_reset=true;}
void tud_resume_cb(void){session_reset=true;}
void tud_cdc_line_state_cb(uint8_t itf,bool dtr,bool rts){
    (void)itf;(void)rts;
    if(was_dtr!=dtr)session_reset=true;
    was_dtr=dtr;
}
static bool send(const char *s){
    size_t n=strlen(s);
    if(bus_reset||session_reset||!tud_cdc_connected()||tud_cdc_write_available()<n)return false;
    bool ok=tud_cdc_write(s,n)==n;tud_cdc_write_flush();return ok;
}
// No busy/ready pin. Bounded transfers finish from the SPI clock even with J2 empty.
static void write_spi(bool data,const uint8_t *src,size_t n){
    gpio_put(CS,0);gpio_put(DC,data);
    spi_write_blocking(spi0,src,n);gpio_put(CS,1);
}
static void cmd(uint8_t op){write_spi(false,&op,1);}
static void param(uint8_t op,uint8_t a){cmd(op);write_spi(true,&a,1);}
static void pair(uint8_t op,uint8_t a,uint8_t b){
    uint8_t args[]={a,b};cmd(op);write_spi(true,args,2);
}
static void init_panel(void){
    param(0xfd,0x12);cmd(0xae);
    pair(0x15,0x1c,0x5b);pair(0x75,0,0x3f);
    param(0xb3,0x91);param(0xca,0x3f);param(0xa2,0);param(0xa1,0);
    pair(0xa0,0x14,0x11);param(0xb5,0);param(0xab,1);pair(0xb4,0xa0,0xfd);
    param(0xc1,0x9f);param(0xc7,DISPLAY_FIXTURE?15:8);cmd(0xb9);
    param(0xb1,0xe2);pair(0xd1,0xa2,0x20);param(0xbb,0x1f);
    param(0xb6,8);param(0xbe,7);cmd(0xa6);cmd(0xa9);
    fixture_pending=DISPLAY_FIXTURE;
    lit=false;contrast=DISPLAY_FIXTURE?15:8;offset=sizeof pixels;dirty=true;
}
static void power_step(uint32_t now,bool configured){
    Phase old=power.phase,phase=advance(&power,now,configured);
    if(old==phase)return;
    switch(phase){
    case OFF:
        if(old==DISPLAY)cmd(0xae);
        gpio_put(CS,1);gpio_put(BOOST,0);gpio_put(RES,0);
        gpio_put(REG,0);gpio_put(AUX,0);lit=false;offset=sizeof pixels;
        break;
    case CHARGING:gpio_put(AUX,1);break;
    case RESET_HIGH:gpio_put(REG,1);gpio_put(RES,1);break;
    case RAMPING:gpio_put(BOOST,1);break;
    case DISPLAY:init_panel();break;
    }
}
static void draw(uint32_t now){
    static uint8_t next[8192];
    uint32_t idle=now-panel.activity;
    if(idle>600000)panel.activity=now-600000;
    if(!panel.online&&idle>=OFFLINE_MS)panel.failed=true;
    if(offset<sizeof pixels){
        write_spi(true,pixels+offset,64);offset+=64;
        if(offset==sizeof pixels&&!lit){cmd(0xaf);lit=true;}
        return;
    }
    if(!dirty&&now-refresh<15)return;
    refresh=now;
    uint8_t level=brightness(&panel,now);
    if(!level){
        if(lit){cmd(0xae);lit=false;}
        dirty=false;return;
    }
    if(now-power.since>=10000)fixture_pending=false;
    if(fixture_pending)level=15;
    if(contrast!=level){param(0xc7,level);contrast=level;}
    if(fixture_pending)pattern(next,now-power.since<5000);
    else screen(&panel,now,next);
    if(lit&&!dirty&&!memcmp(next,pixels,sizeof pixels))return;
    dirty=false;memcpy(pixels,next,sizeof pixels);
    pair(0x15,0x1c,0x5b);pair(0x75,0,63);cmd(0x5c);offset=0;
}
int main(void){
    const uint inputs[]={A,B,KEY,SELECT_N},outputs[]={AUX,REG,BOOST,CS,RES,DC};
    for(unsigned i=0;i<count_of(outputs);i++){
        uint pin=outputs[i];gpio_init(pin);gpio_put(pin,pin==CS);gpio_set_dir(pin,GPIO_OUT);
    }
    for(unsigned i=0;i<count_of(inputs);i++){gpio_init(inputs[i]);gpio_disable_pulls(inputs[i]);}
    spi_init(spi0,2000000);spi_set_format(spi0,8,SPI_CPOL_0,SPI_CPHA_0,SPI_MSB_FIRST);
    gpio_set_function(SCK,GPIO_FUNC_SPI);gpio_set_function(TX,GPIO_FUNC_SPI);
    gpio_set_slew_rate(SCK,GPIO_SLEW_RATE_SLOW);gpio_set_slew_rate(TX,GPIO_SLEW_RATE_SLOW);
    prev=sample();
    gpio_set_irq_enabled_with_callback(A,GPIO_IRQ_EDGE_RISE|GPIO_IRQ_EDGE_FALL,true,edges);
    gpio_set_irq_enabled(B,GPIO_IRQ_EDGE_RISE|GPIO_IRQ_EDGE_FALL,true);
    uint32_t boot=get_rand_32();
    watchdog_enable(1500,true);
    if(!tusb_init())for(;;)tight_loop_contents();
    disconnect(&panel,ms());
    for(;;){
        tud_task_ext(0,false);
        uint32_t now=ms();
        bool active=tud_mounted()&&!tud_suspended();
        if(bus_reset||session_reset){
            uint32_t saved=save_and_disable_interrupts();
            bool reset=bus_reset;bus_reset=session_reset=false;
            restore_interrupts(saved);
            if(reset)power_step(now,false);
            disconnect(&panel,now);take_counts();
            if(tud_mounted()){tud_cdc_write_clear();tud_cdc_read_flush();}
        }
        power_step(now,active);
        int n=take_counts();
        if(active&&tud_cdc_connected()){
            bool connected=panel.online;
            uint8_t b[128];uint32_t size=tud_cdc_read(b,sizeof b);
            for(unsigned i=0;i<size;i++)receive(&panel,now,b[i],send);
            if(power.phase==DISPLAY)service(&panel,now,!gpio_get(KEY),n,send,boot);
            if(connected&&!panel.online)tud_cdc_write_clear();
        }else if(panel.online||panel.session[0])disconnect(&panel,now);
        if(power.phase==DISPLAY)draw(now);
        if(!bus_reset&&!session_reset&&tud_inited())watchdog_update();
        if(tud_suspended())sleep_ms(2);
    }
}
