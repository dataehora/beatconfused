/* Teste de host do MESMO dsp.c que vai para o RP2350 (nao roda no firmware).
 *
 *   gcc -O2 -I../src host_test.c ../src/dsp.c ../src/dsp_tables.c -o host_test && ./host_test vectors
 *
 * Os vetores vem de sim/test_equiv.py (modelo do F1): palavras do PIO, saida da meia-banda
 * 192->96 kHz, saida final de 24 bits, mascara dos LEDs e indice de ganho por ms.
 * Compara bit a bit.  NAO FOI COMPILADO NEM RODADO: a maquina do J nao tem compilador de host
 * (so o arm-none-eabi-gcc do Teensyduino, que compila dsp.c para M33 sem erros, mas nao roda). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "dsp.h"

static void *load(const char *dir, const char *tag, const char *ext, size_t *n)
{
    char path[512];
    snprintf(path, sizeof path, "%s/%s_%s.bin", dir, tag, ext);
    FILE *f = fopen(path, "rb");
    if (!f) { perror(path); exit(2); }
    fseek(f, 0, SEEK_END);
    *n = (size_t)ftell(f);
    fseek(f, 0, SEEK_SET);
    void *p = malloc(*n);
    if (fread(p, 1, *n, f) != *n) { perror("fread"); exit(2); }
    fclose(f);
    return p;
}

static int run(const char *dir, const char *tag)
{
    size_t nw, nf, no, nl, ng;
    uint32_t *words = load(dir, tag, "words", &nw);
    int32_t  *front = load(dir, tag, "front", &nf);     /* (n,2) intercalado */
    int32_t  *out   = load(dir, tag, "out", &no);
    uint16_t *leds  = load(dir, tag, "leds", &nl);
    uint8_t  *gain  = load(dir, tag, "gain", &ng);
    const int nblk = (int)(nw / 4 / DSP_BLOCK_WORDS);
    int bad = 0;

    /* frente: compara a partir do 2o bloco (o F1 trata a historia inicial do sinc como zero) */
    dsp_front_t *fr = malloc(sizeof *fr);
    dsp_front_init(fr);
    for (int b = 0; b < nblk; b++) {
        int32_t a[DSP_FRONT_OUT], c[DSP_FRONT_OUT];
        dsp_front_block(fr, words + (size_t)b * DSP_BLOCK_WORDS, a, c);
        if (b == 0) continue;
        for (int i = 0; i < DSP_FRONT_OUT; i++) {
            const size_t k = ((size_t)b * DSP_FRONT_OUT + i) * 2;
            if (a[i] != front[k] || c[i] != front[k + 1]) { if (bad++ < 5) printf("%s frente: bloco %d amostra %d\n", tag, b, i); }
        }
    }
    free(fr);

    /* tras: alimentada pela saida de referencia da frente, como no teste em Python */
    dsp_back_t *bk = malloc(sizeof *bk);
    dsp_back_init(bk, gain[0]);
    bk->mute_ms_left = 0;
    for (int b = 0; b < nblk; b++) {
        int32_t ia[DSP_FRONT_OUT], ib[DSP_FRONT_OUT], oa[DSP_BACK_OUT], ob[DSP_BACK_OUT];
        for (int i = 0; i < DSP_FRONT_OUT; i++) {
            ia[i] = front[((size_t)b * DSP_FRONT_OUT + i) * 2];
            ib[i] = front[((size_t)b * DSP_FRONT_OUT + i) * 2 + 1];
        }
        bk->gain_idx = gain[b];
        dsp_back_block(bk, ia, ib, oa, ob);
        for (int i = 0; i < DSP_BACK_OUT; i++) {
            const size_t k = ((size_t)b * DSP_BACK_OUT + i) * 2;
            if (oa[i] != out[k] || ob[i] != out[k + 1]) { if (bad++ < 5) printf("%s tras: bloco %d quadro %d\n", tag, b, i); }
        }
        if (bk->leds != leds[b]) { if (bad++ < 5) printf("%s medidor: bloco %d 0x%x != 0x%x\n", tag, b, bk->leds, leds[b]); }
    }
    free(bk);
    printf("%s: %s (%d blocos)\n", tag, bad ? "FALHOU" : "igual bit a bit", nblk);
    (void)no; (void)nl; (void)nf;
    free(words); free(front); free(out); free(leds); free(gain);
    return bad;
}

/* mudo de 50 ms: 50 blocos de saida zero e medidor parado, depois o medidor anda */
static int test_mute(void)
{
    dsp_back_t *bk = malloc(sizeof *bk);
    int32_t z[DSP_FRONT_OUT] = { 0 }, oa[DSP_BACK_OUT], ob[DSP_BACK_OUT];
    int bad = 0;
    dsp_back_init(bk, 8);
    for (int b = 0; b < DSP_MUTE_MS; b++) {
        dsp_back_block(bk, z, z, oa, ob);
        for (int i = 0; i < DSP_BACK_OUT; i++) if (oa[i] || ob[i]) bad++;
        if (bk->leds || bk->meter.t_ms) bad++;
    }
    dsp_back_block(bk, z, z, oa, ob);
    if (bk->mute_ms_left != 0 || bk->meter.t_ms != 1) bad++;
    printf("mudo de %d ms: %s\n", DSP_MUTE_MS, bad ? "FALHOU" : "ok");
    free(bk);
    return bad;
}

int main(int argc, char **argv)
{
    const char *dir = argc > 1 ? argv[1] : "vectors";
    int bad = run(dir, "normal") + run(dir, "corte") + run(dir, "sensor") + test_mute();
    return bad ? 1 : 0;
}
