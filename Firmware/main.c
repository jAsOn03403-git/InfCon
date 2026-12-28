#include "pico/stdlib.h"
#include "hardware/adc.h"
#include "tusb.h"
#include "input.h"
#include <string.h>

static const uint8_t pins[]={29,28,27,4,3,2,14};
static const uint8_t keys[]={HID_KEY_S,HID_KEY_D,HID_KEY_F,HID_KEY_J,HID_KEY_K,HID_KEY_L,HID_KEY_ESCAPE};
// TinyUSB test VID for a private prototype only. Allocate IDs before distribution.
static const tusb_desc_device_t device={
    .bLength=sizeof(tusb_desc_device_t), .bDescriptorType=TUSB_DESC_DEVICE,
    .bcdUSB=0x0200, .bMaxPacketSize0=64, .idVendor=0xcafe, .idProduct=0x60a7,
    .bcdDevice=0x0110, .iManufacturer=1, .iProduct=2, .bNumConfigurations=1
};
static const uint8_t keyboard[]={
    0x05,0x01, 0x09,0x06, 0xA1,0x01, // Generic Desktop, keyboard
    0x05,0x07, 0x19,0xE0, 0x29,0xE7, // modifiers
    0x15,0, 0x25,1, 0x75,1, 0x95,8, 0x81,2,
    0x95,1, 0x75,8, 0x81,1,          // constant byte
    0x19,0, 0x29,0x65, 0x15,0, 0x25,0x65,
    0x75,8, 0x95,PULSE_KEYS, 0x81,0, 0xC0
};
static const uint8_t mouse[]={TUD_HID_REPORT_DESC_MOUSE()};
static const uint8_t config[]={
    TUD_CONFIG_DESCRIPTOR(1,2,0,TUD_CONFIG_DESC_LEN+2*TUD_HID_DESC_LEN,0,100),
    TUD_HID_DESCRIPTOR(0,0,HID_ITF_PROTOCOL_NONE,sizeof keyboard,0x81,16,1),
    TUD_HID_DESCRIPTOR(1,0,HID_ITF_PROTOCOL_NONE,sizeof mouse,0x82,16,1)
};
uint8_t const *tud_descriptor_device_cb(void){return (const uint8_t*)&device;}
uint8_t const *tud_descriptor_configuration_cb(uint8_t i){(void)i; return config;}
uint8_t const *tud_hid_descriptor_report_cb(uint8_t i){return i?mouse:keyboard;}
uint16_t const *tud_descriptor_string_cb(uint8_t i,uint16_t lang) {
    (void)lang;
    static uint16_t desc[32];
    if(i>2)return NULL;
    unsigned len=1;
    if(i==0)desc[1]=0x0409;
    else {
        const char *s=i==1?"Pulse":"Pulse 06 v1.1 + Esc";
        len=strlen(s);for(unsigned k=0;k<len;++k)desc[k+1]=s[k];
    }
    desc[0]=(TUSB_DESC_STRING<<8)|(2+2*len);return desc;
}
static uint8_t reports[PULSE_REPORT_LEN];
_Static_assert(sizeof reports<=CFG_TUD_HID_EP_BUFSIZE, "USB payload");
_Static_assert(sizeof pins==PULSE_KEYS && sizeof keys==PULSE_KEYS,"key count");
static bool refresh=true;
static Slider slider;
void tud_mount_cb(void){refresh=true;slider.initialized=false;}
void tud_resume_cb(void){refresh=true;slider.initialized=false;}
uint16_t tud_hid_get_report_cb(uint8_t i,uint8_t id,hid_report_type_t type,uint8_t *buf,uint16_t size){
    (void)id;
    if(type!=HID_REPORT_TYPE_INPUT)return 0;
    uint16_t n=i?5:sizeof reports; if(n>size)n=size;
    if(i)memset(buf,0,n);else memcpy(buf,reports,n);
    return n;
}
void tud_hid_set_report_cb(uint8_t i,uint8_t id,hid_report_type_t t,uint8_t const *b,uint16_t n){
    (void)i;(void)id;(void)t;(void)b;(void)n;
}
int main(void){
    // WS2812 data line. Clock 24 zero bits (black) even on a warm reset.
    gpio_init(16);gpio_put(16,0);gpio_set_dir(16,GPIO_OUT);
    sleep_us(400);
    for (unsigned i=0;i<24;i++) {
        gpio_put(16,1);busy_wait_at_least_cycles(35);gpio_put(16,0);
        busy_wait_at_least_cycles(105);
    }
    sleep_us(400);
    Switch k[PULSE_KEYS]={0};uint8_t sent=0;
    for(int i=0;i<PULSE_KEYS;++i){gpio_init(pins[i]);gpio_set_dir(pins[i],GPIO_IN);gpio_pull_up(pins[i]);}
    adc_init();adc_gpio_init(26);adc_select_input(0);
    tusb_init();
    uint32_t last=time_us_32();
    while(true){
        tud_task();
        uint32_t now=time_us_32();if((uint32_t)(now-last)<500)continue;
        last=now;
        uint8_t mask=0;
        for(int i=0;i<PULSE_KEYS;i++)if(debounce(k+i,!gpio_get(pins[i]),now)){
            mask|=1u<<i;
        }
        pack_keys(reports,keys,mask);
        if(!tud_ready()){refresh=true;slider.initialized=false;continue;}
        if((mask!=sent||refresh)&&tud_hid_n_ready(0)&&tud_hid_n_report(0,0,reports,sizeof reports)){
            sent=mask;refresh=false;
        }
        uint32_t sum=0;
        for(int i=0;i<32;i++)sum+=adc_read();
        sample_x(&slider,(sum+16)/32);
        int dx=next_x(&slider);
        if(dx && tud_hid_n_ready(1) && tud_hid_n_mouse_report(1,0,0,dx,0,0,0))slider.pending-=dx;
    }
}
