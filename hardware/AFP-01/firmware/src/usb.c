#include "tusb.h"
#include "pico/unique_id.h"
#include <string.h>
static const tusb_desc_device_t device={
 .bLength=sizeof(tusb_desc_device_t),.bDescriptorType=TUSB_DESC_DEVICE,.bcdUSB=0x0200,
 .bDeviceClass=TUSB_CLASS_MISC,.bDeviceSubClass=MISC_SUBCLASS_COMMON,.bDeviceProtocol=MISC_PROTOCOL_IAD,
 .bMaxPacketSize0=64,.idVendor=0x2e8a,.idProduct=0x0009,.bcdDevice=0x0100,
 .iManufacturer=1,.iProduct=2,.iSerialNumber=3,.bNumConfigurations=1
};
static const uint8_t config[]={
 TUD_CONFIG_DESCRIPTOR(1,2,0,TUD_CONFIG_DESC_LEN+TUD_CDC_DESC_LEN,0,400),
 TUD_CDC_DESCRIPTOR(0,4,0x81,8,0x02,0x82,64)
};
const uint8_t *tud_descriptor_device_cb(void){return (const uint8_t *)&device;}
const uint8_t *tud_descriptor_configuration_cb(uint8_t i){return i?NULL:config;}
const uint16_t *tud_descriptor_string_cb(uint8_t i,uint16_t lang){
 (void)lang;
 static uint16_t str[33];
 static char serial[2*PICO_UNIQUE_BOARD_ID_SIZE_BYTES+1];
 const char *strings[]={"","Aura Audio","AFP-01",serial,"Panel CDC"};
 if(i>=5)return NULL;
 if(i==3)pico_get_unique_board_id_string(serial,sizeof serial);
 size_t n=i?strlen(strings[i]):1;
 if(!i)str[1]=0x409;
 else for(size_t j=0;j<n;j++)str[j+1]=strings[i][j];
 str[0]=(TUSB_DESC_STRING<<8)|(2*n+2);
 return str;
}
