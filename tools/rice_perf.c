/* SPDX-License-Identifier: Apache-2.0 */
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <time.h>
#include <string.h>
int rice_pack_block(const int16_t *,size_t,uint8_t *,size_t,size_t *);
int rice_unpack_block(const uint8_t *,size_t,int16_t *,size_t);
int main(void){
    static int16_t src[64][1024], decoded[1024];
    static uint8_t dst[2049];
    uint32_t rng=500;
    for(unsigned mode=0;mode<3;mode++){
        for(unsigned b=0;b<64;b++) for(unsigned i=0;i<1024;i++){
            rng=rng*1664525u+1013904223u;
            src[b][i]=mode==0?0:mode==1?(int16_t)((rng>>24)%33-16):(int16_t)((int32_t)(rng>>18)-8192);
        }
        size_t total=0, len=0;
        clock_t start=clock();
        for(unsigned rep=0;rep<128;rep++) for(unsigned b=0;b<64;b++){
            if(rice_pack_block(src[b],1024,dst,sizeof dst,&len)) return 1;
            total+=len;
        }
        double sec=(double)(clock()-start)/CLOCKS_PER_SEC;
        for(unsigned b=0;b<64;b++){
            if(rice_pack_block(src[b],1024,dst,sizeof dst,&len) ||
               rice_unpack_block(dst,len,decoded,1024) ||
               memcmp(src[b],decoded,sizeof decoded)) return 1;
        }
        double samples=128.0*64*1024;
        printf("mode=%u bytes=%zu bits/sample=%.3f CPU seconds=%.6f Msamples/s=%.3f\n",mode,total,8*total/samples,sec,sec>0?samples/sec/1e6:0);
    }
    return 0;
}
