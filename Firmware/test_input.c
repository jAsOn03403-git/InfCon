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
    Switch k[6]={0};
    for(int i=0;i<6;i++)assert(debounce(&k[i],true,123456));
    for(int i=0;i<6;i++)assert(debounce(&k[i],false,125456));
    for(int i=0;i<6;i++)assert(!debounce(&k[i],false,127456));
    assert(debounce(k,true,UINT32_MAX-1000));
    assert(debounce(k,false,100));
    assert(!debounce(k,false,4000));
    puts("PASS  Six simultaneous presses, 4 ms debounce and timer wrap");
}
