#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <stdlib.h>
typedef struct {int filter, anchor, pending; bool initialized;} Slider;
static inline void sample_x(Slider *s,int raw) {
    // Q2 running mean. The first sample anchors motion without a cursor jump.
    if(!s->initialized) {
        s->initialized=true; s->filter=raw*4; s->anchor=raw; s->pending=0; return;
    }
    s->filter+=(raw*4-s->filter)/2;
    int change=s->filter/4-s->anchor;
    // Approx. 2048 counts/full stroke. Keep sub-threshold motion in the error.
    if(abs(change)>=10) {
        int step=change/2;
        s->anchor+=2*step;
        s->pending+=step;
    }
}
static inline int next_x(Slider *s) {
    return s->pending>127?127:(s->pending< -127?-127:s->pending);
}
typedef struct {uint32_t changed; bool down;} Switch;
static inline bool debounce(Switch *k,bool now,uint32_t us){
    // Immediate press after lockout, independent keys. Unsigned subtraction wraps safely.
    if(k->down!=now && (uint32_t)(us-k->changed)>=4000) {
        k->changed=us;k->down=now;
    }
    return k->down;
}

#define INFCON_KEYS 7
#define INFCON_REPORT_LEN (2 + INFCON_KEYS)
// Keyboard Input report: modifier, constant padding, seven key usages.
static inline void pack_keys(uint8_t *out, const uint8_t *codes, uint8_t mask) {
    unsigned next=2;
    for (unsigned i=0;i<INFCON_REPORT_LEN;++i) out[i]=0;
    for (unsigned i=0;i<INFCON_KEYS;++i)
        if (mask & (1u<<i)) out[next++]=codes[i];
}
