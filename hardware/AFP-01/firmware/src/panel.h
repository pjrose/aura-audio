#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#ifndef MAX_ACCEL
#define MAX_ACCEL 3
#endif
#define FW_VERSION "0.1.0"
#define FRAME 512
#define OFFLINE_MS 3000u
typedef struct {
    int gain, channels, rate;
    bool muted, standby, audio;
    char mixer[10], link[15], codec[9];
    uint32_t rev;
} State;
typedef struct {
    char session[33], previous[33], rx[FRAME+2];
    uint16_t used;
    bool discard, online, failed, raw, down, armed, long_sent, baseline;
    uint32_t stamp, hello, seq, activity, changed, pressed, window, invalid, lost, last_ack;
    int ticks, remainder, speed, direction;
    State state;
} Panel;
typedef bool (*Send)(const char *);
void disconnect(Panel *p, uint32_t now);
void receive(Panel *p, uint32_t now, uint8_t byte, Send send);
void service(Panel *p, uint32_t now, bool down, int counts, Send send, uint32_t boot);
int quad(unsigned prev,unsigned next);
void pattern(uint8_t *fb,bool white);
uint8_t brightness(const Panel *p,uint32_t now);
void screen(const Panel *p, uint32_t now, uint8_t *fb);
