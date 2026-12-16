/* SPDX-License-Identifier: Apache-2.0 */
#include <stdint.h>
#include <stddef.h>
int rice_encode(const int16_t *,size_t,unsigned,uint8_t *,size_t,size_t *);
int rice_decode(const uint8_t *,size_t,unsigned,int16_t *,size_t);

int rice_pack_block(const int16_t *src,size_t n,uint8_t *dst,size_t cap,size_t *written)
{
    uint32_t costs[15]={0};
    *written=0;
    if(!n || n>1024 || cap<1) return -1;
    for(size_t i=0;i<n;i++){
        int32_t v=src[i];
        if(v < -16383 || v > 16383) return -1;
        uint32_t u=v<0?(uint32_t)(-2*v-1):(uint32_t)(2*v);
        for(unsigned k=0;k<15;k++,u>>=1) costs[k]+=u+1+k;
    }
    unsigned best=0;
    for(unsigned k=1;k<15;k++) if(costs[k]<costs[best]) best=k;
    size_t bytes=(costs[best]+7)/8;
    if(bytes>=2*n){
        if(cap<1+2*n) return -1;
        dst[0]=255;
        for(size_t i=0;i<n;i++){
            uint16_t u=(uint16_t)src[i];
            dst[1+2*i]=(uint8_t)u;
            dst[2+2*i]=(uint8_t)(u>>8);
        }
        *written=1+2*n;
    }else{
        if(cap<1+bytes) return -1;
        dst[0]=(uint8_t)best;
        size_t used;
        if(rice_encode(src,n,best,dst+1,bytes,&used)) return -1;
        *written=1+used;
    }
    return 0;
}
int rice_unpack_block(const uint8_t *src,size_t len,int16_t *dst,size_t n)
{
    if(!n || n>1024 || !len || len>1+2*n) return -1;
    if(src[0]!=255) return rice_decode(src+1,len-1,src[0],dst,n);
    if(len!=1+2*n) return -1;
    for(size_t i=0;i<n;i++){
        uint32_t u=src[1+2*i]|((uint32_t)src[2+2*i]<<8);
        int32_t v=u>=32768?(int32_t)u-65536:(int32_t)u;
        if(v < -16383 || v > 16383) return -1;
        dst[i]=(int16_t)v;
    }
    return 0;
}
