#pragma once
#include <stdbool.h>
#include <stdint.h>
typedef enum {OFF,CHARGING,RESET_HIGH,RAMPING,DISPLAY} Phase;
typedef struct {Phase phase;uint32_t since;} Power;
Phase advance(Power *p,uint32_t now,bool active);
