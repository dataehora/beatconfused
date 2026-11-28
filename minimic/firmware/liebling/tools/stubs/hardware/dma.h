#pragma once
#include "pico/platform.h"
typedef struct { int x; } dma_channel_config;
typedef struct { volatile uint32_t read_addr, write_addr; } dma_ch_t;
typedef struct { volatile uint32_t ints0; dma_ch_t ch[16]; } dma_hw_t;
extern dma_hw_t *dma_hw;
#define DMA_SIZE_32 2
int dma_claim_unused_channel(bool); dma_channel_config dma_channel_get_default_config(uint);
void channel_config_set_transfer_data_size(dma_channel_config*,int); void channel_config_set_read_increment(dma_channel_config*,bool);
void channel_config_set_write_increment(dma_channel_config*,bool); void channel_config_set_dreq(dma_channel_config*,uint); void channel_config_set_chain_to(dma_channel_config*,uint);
void dma_channel_configure(uint,const dma_channel_config*,volatile void*,const volatile void*,uint32_t,bool);
void dma_channel_set_irq0_enabled(uint,bool); void dma_channel_start(uint); void dma_channel_set_write_addr(uint,volatile void*,bool); void dma_channel_set_trans_count(uint,uint32_t,bool);
