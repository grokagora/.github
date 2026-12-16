/* Compile with cc -std=c99 -O3 score.c -o score. Input is a stream of
   concatenated, MSB-first 500-bit clips. Output is signed little-endian i64. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

enum { PAIR_BYTES = 125, PIECES = 47, WIDTH = 9 };
static int8_t term[1 << 20];

/* Ten comparisons at each of ten lags fit in a 20-bit key. Each term
   is in [-60, 60] since both positive and negative weights total six. */
static void prepare(void) {
    static const int weights[10] = {-1, 2, 2, -1, -2, -1, 1, 1, 0, -1};
    unsigned char count[1024] = {0};
    for (unsigned i = 1; i < 1024; ++i)
        count[i] = count[i >> 1] + (i & 1);
    for (uint32_t key = 0; key < (1u << 20); ++key) {
        int value = 0;
        for (int d = 1; d <= 10; ++d) {
            unsigned mask = ((key >> 10) ^ (key >> (10 - d))) & 1023;
            value += weights[d - 1] * count[mask];
        }
        term[key] = (int8_t)value;
    }
}

static int64_t score(const uint8_t *clip, unsigned shift) {
    int piece[PIECES];
    for (unsigned i = 0; i < PIECES; ++i) {
        unsigned bit = shift + 11 + 10 * i;
        const uint8_t *p = clip + (bit >> 3);
        uint32_t word = ((uint32_t)p[0] << 24) | ((uint32_t)p[1] << 16)
                      | ((uint32_t)p[2] << 8) | p[3];
        piece[i] = term[(word >> (12 - (bit & 7))) & 0xfffff];
    }
    int window = 0;
    for (unsigned i = 0; i < WIDTH; ++i)
        window += piece[i];
    int best = window;
    int total = window;
    for (unsigned i = WIDTH; i < PIECES; ++i) {
        window += piece[i] - piece[i - WIDTH];
        if (window > best)
            best = window;
        total += window;
    }
    return INT64_C(100000) * best + total;
}

static int convert(FILE *input) {
    static uint8_t in[4096 * PAIR_BYTES], out[4096 * 16];
    prepare();
    size_t bytes;
    while ((bytes = fread(in, 1, sizeof in, input)) != 0) {
        size_t tail = bytes % PAIR_BYTES;
        if (tail && (tail != 63 || (in[bytes - 1] & 15))) {
            fputs("Invalid clip length or nonzero padding\n", stderr);
            return EXIT_FAILURE;
        }
        size_t n = 2 * (bytes / PAIR_BYTES) + (tail != 0);
        for (size_t i = 0; i < n; ++i) {
            /* The second clip in each pair starts halfway through byte 62. */
            size_t pos = (i / 2) * PAIR_BYTES + (i & 1) * 62;
            uint64_t value = (uint64_t)score(in + pos, 4 * (i & 1));
            for (unsigned j = 0; j < 8; ++j)
                out[i * 8 + j] = (uint8_t)(value >> (8 * j));
        }
        if (fwrite(out, 8, n, stdout) != n) {
            perror("writing scores");
            return EXIT_FAILURE;
        }
    }
    if (ferror(input)) {
        perror("reading clips");
        return EXIT_FAILURE;
    }
    if (fflush(stdout) != 0) {
        perror("flushing scores");
        return EXIT_FAILURE;
    }
    return EXIT_SUCCESS;
}

int main(int argc, char **argv) {
    if (argc != 2) {
        fputs("Usage: score INPUT.bits > OUTPUT.i64le\n", stderr);
        return EXIT_FAILURE;
    }
    FILE *input = fopen(argv[1], "rb");
    if (!input) {
        perror("opening input");
        return EXIT_FAILURE;
    }
    int result = convert(input);
    fclose(input);
    return result;
}
