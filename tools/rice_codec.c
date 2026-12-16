/* SPDX-License-Identifier: Apache-2.0 */
/* Host reference, MSB first, zero padding, no container. */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <assert.h>

int rice_encode(const int16_t *src, size_t n, unsigned k,
                uint8_t *dst, size_t cap, size_t *written)
{
    size_t pos=0;
    if(k>14 || cap>SIZE_MAX/8) return -1;
    *written=0;
    memset(dst,0,cap);
    for(size_t i=0;i<n;i++){
        int32_t v=src[i];
        if(v < -16383 || v > 16383) return -1;
        uint32_t u=v<0 ? (uint32_t)(-2*v-1):(uint32_t)(2*v);
        size_t q=u>>k;
        if(q+1+k > cap*8-pos) return -1;
        pos+=q;
        dst[pos/8]|=(uint8_t)(128u>>(pos%8)); pos++;
        for(unsigned j=k;j>0;j--){
            if((u>>(j-1))&1u) dst[pos/8]|=(uint8_t)(128u>>(pos%8));
            pos++;
        }
    }
    *written=pos/8+(pos%8!=0);
    return 0;
}

int rice_decode(const uint8_t *src,size_t len,unsigned k,
                int16_t *dst,size_t n)
{
    size_t pos=0;
    if(k>14 || len>SIZE_MAX/8) return -1;
    for(size_t i=0;i<n;i++){
        uint32_t q=0;
        for(;;){
            if(pos>=len*8) return -1;
            unsigned b=(src[pos/8]>>(7-pos%8))&1u; pos++;
            if(b) break;
            if(++q>(32766u>>k)) return -1;
        }
        uint32_t u=q;
        for(unsigned j=0;j<k;j++){
            if(pos>=len*8) return -1;
            u=(u<<1)|((src[pos/8]>>(7-pos%8))&1u); pos++;
        }
        if(u>32766) return -1;
        dst[i]=(int16_t)((u&1)?-(int32_t)(u/2)-1:(int32_t)(u/2));
    }
    if(len*8-pos>=8) return -1;
    while(pos<len*8){
        if((src[pos/8]>>(7-pos%8))&1u) return -1;
        pos++;
    }
    return 0;
}

#ifdef RICE_SELFTEST
int main(void){
    const int16_t in[]={0,1,-1,16383,-16383,17,-42};
    int16_t out[7];
    static uint8_t buf[10000];
    size_t len;
    for(unsigned k=0;k<=14;k++){
        assert(rice_encode(in,7,k,buf,sizeof buf,&len)==0);
        assert(rice_decode(buf,len,k,out,7)==0);
        assert(memcmp(in,out,sizeof in)==0);
        assert(rice_decode(buf,len-1,k,out,7)!=0);
    }
    assert(rice_encode(in,7,0,buf,1,&len)!=0);
    return 0;
}
#endif
