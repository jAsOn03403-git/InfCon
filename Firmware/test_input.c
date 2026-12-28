// Host checks only. Excluded from the UF2 build.
#include <assert.h>
#include <stdio.h>
#include "input.h"
int main(void) {
    Slider s={0};
    sample_x(&s,2048);assert(next_x(&s)==0);
    for(int i=0;i<10000;i++) {
        sample_x(&s,2048+(i%15)-7); assert(next_x(&s)==0);
    }
    puts("PASS  Stationary ADC with +/-7 LSB ripple and startup at mid-stroke");
    int total=0;
    for(int i=0;i<100;i++){
        sample_x(&s,4095);
        int dx=next_x(&s);assert(dx>=0 && dx<=127);
        total+=dx; s.pending-=dx;
    }
    assert(total>=1018 && total<=1024 && s.pending==0);
    for(int i=0;i<100;i++){
        sample_x(&s,0);
        int dx=next_x(&s);assert(dx>=-127 && dx<=0);
        total+=dx; s.pending-=dx;
    }
    assert(total>=-1024 && total<=-1018 && s.pending==0);
    puts("PASS  Direction, HID clamp and draining queued motion in both directions");
    Switch k[INFCON_KEYS]={0};
    for(int i=0;i<INFCON_KEYS;i++)assert(debounce(&k[i],true,123456));
    for(int i=0;i<INFCON_KEYS;i++)assert(debounce(&k[i],false,125456));
    for(int i=0;i<INFCON_KEYS;i++)assert(!debounce(&k[i],false,127456));
    assert(debounce(k,true,UINT32_MAX-1000));
    assert(debounce(k,false,100));
    assert(!debounce(k,false,4000));
    puts("PASS  Seven simultaneous presses, 4 ms debounce and timer wrap");
    const uint8_t usages[]={22,7,9,13,14,15,41};
    for(unsigned state=0;state<128;++state) {
        uint8_t buf[INFCON_REPORT_LEN+2];
        for (unsigned k=0;k<sizeof buf;k++) buf[k]=0xFF;
        pack_keys(buf+1,usages,state);
        assert(buf[0]==255 && buf[sizeof buf-1]==255);
        assert(buf[1]==0 && buf[2]==0);
        unsigned j=3;
        for(unsigned k=0;k<INFCON_KEYS;k++) if(state&(1u<<k)) assert(buf[j++]==usages[k]);
        while(j<sizeof buf-1) assert(buf[j++]==0);
    }
    puts("PASS  128 SDFJKL + Escape combinations, 9-byte keyboard report, guard bytes");
}
