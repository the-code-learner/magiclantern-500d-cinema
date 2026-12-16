/* SPDX-License-Identifier: Apache-2.0 */
/* Host reference: count Rice bits, not a complete bitstream codec. */
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <assert.h>

static uint32_t zigzag(int32_t x)
{
    return x < 0 ? (uint32_t)(-2 * x - 1) : (uint32_t)(2 * x);
}

static uint64_t rice_bits(const uint16_t *p, size_t width, size_t n,
                          unsigned shift, unsigned k)
{
    uint64_t total = 0;
    for (size_t i = 0; i < n; ++i) {
        int32_t v = p[i] >> shift;
        int32_t pred = i % width >= 2 ? p[i-2] >> shift : 0;
        uint32_t u = zigzag(v - pred);
        total += (u >> k) + 1u + k;
    }
    return total;
}

int main(void)
{
    const uint16_t zero[] = {0,0,0,0};
    const uint16_t flat[] = {100,100,100,100};
    const uint16_t edge[] = {0,16383,16383,0};
    assert(zigzag(-1)==1 && zigzag(1)==2);
    assert(rice_bits(zero,4,4,0,0)==4);
    assert(rice_bits(flat,4,4,0,0)==404);
    assert(rice_bits(edge,4,4,0,0)==98301);
    for (unsigned shift=0; shift<=4; ++shift) {
        uint64_t best = UINT64_MAX;
        unsigned best_k = 0;
        for (unsigned k=0; k<=14; ++k) {
            uint64_t bits = rice_bits(edge,4,4,shift,k);
            if (bits < best) { best=bits; best_k=k; }
        }
        printf("shift=%u k=%u bits=%llu\n",shift,best_k,
               (unsigned long long)best);
    }
    return 0;
}
