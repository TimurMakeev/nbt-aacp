/* i386 Neutrino libusbdi.so.2 compatibility declarations. See QNX 6.5 SP1
 * USB Library Reference: usbd_connect, usbd_attach, usbd_io and descriptor
 * accessors. No implementation, controller or device simulation. */
#pragma once
#include "posix_nbt.h"
typedef uint16_t _Uint16t;
typedef uint32_t _Uint32t;
struct usbd_connection;
struct usbd_device;
struct usbd_urb;
struct usbd_pipe;
struct usbd_desc_node;
typedef struct { uint32_t vendor, device, dclass, subclass, protocol; } usbd_device_ident_t;
typedef struct {
    uint8_t path, devno;
    uint16_t generation;
    usbd_device_ident_t ident;
    uint32_t config, iface, alternate;
} usbd_device_instance_t;
typedef void (*nbt_device_cb)(struct usbd_connection *, usbd_device_instance_t *);
typedef void (*nbt_usb_cb)(struct usbd_urb *,struct usbd_pipe *,void *);
typedef struct {
    uint32_t nentries;
    nbt_device_cb insertion, removal;
    void (*event)(struct usbd_connection *, usbd_device_instance_t *, uint16_t);
} usbd_funcs_t;
typedef struct {
    const char *path;
    uint16_t vusb, vusbd;
    uint32_t flags;
    int argc;
    char **argv;
    uint32_t evtbufsz;
    usbd_device_ident_t *ident;
    usbd_funcs_t *funcs;
    uint16_t connect_wait;
    uint8_t reserved[14];
} usbd_connect_parm_t;
typedef struct {
    uint8_t bLength, bDescriptorType, bInterfaceNumber, bAlternateSetting, bNumEndpoints;
    uint8_t bInterfaceClass, bInterfaceSubClass, bInterfaceProtocol, iInterface;
} usbd_interface_descriptor_t;
typedef struct __attribute__((packed)) {
    uint8_t bLength, bDescriptorType, bEndpointAddress, bmAttributes;
    uint16_t wMaxPacketSize;
    uint8_t bInterval;
} usbd_endpoint_descriptor_t;
typedef union {
    usbd_endpoint_descriptor_t endpoint;
    usbd_interface_descriptor_t interface;
} usbd_descriptors_t;
typedef struct nbt_usb_configuration usbd_configuration_descriptor_t;
_Static_assert(sizeof(usbd_device_instance_t)==36 && sizeof(usbd_connect_parm_t)==48, "USB ABI");
_Static_assert(offsetof(usbd_connect_parm_t,connect_wait)==32, "USB callback layout");
#define USB_VERSION 0x0110
#define USBD_VERSION 0x0101
#define _USBDI_NFUNCS 3
#define USBD_CONNECT_WILDCARD UINT32_MAX
#define USBD_TIME_INFINITY UINT32_MAX
#define USBD_URB_STATUS_MASK 0xff000000u
#define USBD_STATUS_CMP 0x01000000u
#define USBD_STATUS_CMP_ERR 0x02000000u
#define USBD_STATUS_ABORTED 0x08000000u
#define URB_DIR_NONE 0
#define URB_DIR_IN 1
#define URB_DIR_OUT 2
#define URB_SHORT_XFER_OK 4
#define USB_DESC_DEVICE 1
#define USB_DESC_ENDPOINT 5
#define USB_ATTRIB_BULK 2
#define USB_ENDPOINT_IN 0x80
#define USB_TYPE_VENDOR 0x40
#define USB_RECIPIENT_DEVICE 0
#define USB_DIRECTION_DEVICE 0
#define USB_DIRECTION_HOST 0x80
int usbd_connect(usbd_connect_parm_t *,struct usbd_connection **);
int usbd_disconnect(struct usbd_connection *);
int usbd_attach(struct usbd_connection *,usbd_device_instance_t *,size_t,struct usbd_device **);
int usbd_detach(struct usbd_device *);
usbd_descriptors_t *usbd_parse_descriptors(struct usbd_device *,struct usbd_desc_node *,uint8_t,int,struct usbd_desc_node **);
usbd_configuration_descriptor_t *usbd_configuration_descriptor(struct usbd_device *,uint8_t,struct usbd_desc_node **);
usbd_interface_descriptor_t *usbd_interface_descriptor(struct usbd_device *,uint8_t,uint8_t,uint8_t,struct usbd_desc_node **);
char *usbd_string(struct usbd_device *,uint8_t,uint16_t);
int usbd_select_config(struct usbd_device *,uint8_t);
int usbd_select_interface(struct usbd_device *,uint8_t,uint8_t);
int usbd_open_pipe(struct usbd_device *,usbd_descriptors_t *,struct usbd_pipe **);
int usbd_close_pipe(struct usbd_pipe *);
int usbd_abort_pipe(struct usbd_pipe *);
int usbd_reset_device(struct usbd_device *);
void *usbd_alloc(size_t);
void usbd_free(void *);
struct usbd_urb *usbd_alloc_urb(struct usbd_urb *);
void usbd_free_urb(struct usbd_urb *);
int usbd_setup_vendor(struct usbd_urb *,uint32_t,uint16_t,uint16_t,uint16_t,uint16_t,void *,uint32_t);
int usbd_setup_bulk(struct usbd_urb *,uint32_t,void *,uint32_t);
int usbd_setup_interrupt(struct usbd_urb *,uint32_t,void *,uint32_t);
int usbd_urb_status(struct usbd_urb *,uint32_t *,uint32_t *);
int usbd_io(struct usbd_urb *,struct usbd_pipe *,nbt_usb_cb,void *,uint32_t);
