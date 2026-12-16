/* Score the packed pulse train and its exact reflection by direct sparse summation. */
#include <math.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

enum { WIDTH = 500, PAD = 112, MAX_LEN = 225 };

struct wave {
    int length;
    double real[MAX_LEN], imag[MAX_LEN];
};

static void init(struct wave *wave, int start, int end, int length) {
    double sum = 0;
    const double pi = acos(-1.0);
    wave->length = length;
    for (int j = 0; j < length; j++) {
        const double t = (double) j / (length - 1);
        const double distance = fmin(t, 1 - t);
        const double amp = distance >= .25 ? 1 : .5 - .5 * cos(4 * pi * distance);
        const double angle = 2*pi*j*(start + (end-start)*j/(2.0*length))/100;
        wave->real[length-1-j] = amp * cos(angle);
        wave->imag[length-1-j] = amp * sin(angle);
        sum += amp * amp;
    }
    const double scale = sqrt(sum);
    for (int j = 0; j < length; j++) {
        wave->real[j] /= scale;
        wave->imag[j] /= scale;
    }
}

static double score(const struct wave *bank, const int *set, int count) {
    double peak = 0;
    if (!count) return 0;
    for (int b = 0; b < 3; b++) {
        double real[WIDTH + 2 * PAD] = {0};
        double imag[WIDTH + 2 * PAD] = {0};
        const int n = bank[b].length;
        for (int i = 0; i < count; i++) {
            int k = set[i] + PAD - (n - 1) / 2;
            for (int j = 0; j < n; j++) {
                real[k+j] += bank[b].real[j];
                imag[k+j] += bank[b].imag[j];
            }
        }
        for (int k = PAD; k < PAD + WIDTH; k++) {
            double value = real[k]*real[k] + imag[k]*imag[k];
            if (value > peak) peak = value;
        }
    }
    return peak;
}

int main(int argc, char **argv) {
    if (argc != 2) return EXIT_FAILURE;
    FILE *f = fopen(argv[1], "rb");
    if (!f) return EXIT_FAILURE;
    struct wave bank[3];
    init(bank, 30, 15, 225);
    init(bank+1, 28, 16, 120);
    init(bank+2, 24, 15, 90);
    unsigned char buffer[125];
    size_t read;
    while ((read = fread(buffer, 1, sizeof buffer, f))) {
        if (read != 125 && (read != 63 || (buffer[62] & 15))) return EXIT_FAILURE;
        for (int side = 0; side < (read == 125 ? 2 : 1); side++) {
            int idx[WIDTH], reverse[WIDTH], n = 0;
            for (int t = 0; t < WIDTH; t++) {
                int i = side * WIDTH + t;
                if ((buffer[i/8] >> (7 - i%8)) & 1) {
                    idx[n] = t;
                    reverse[n++] = WIDTH-1-t;
                }
            }
            double out[2] = {score(bank, idx, n), score(bank, reverse, n)};
            if (fwrite(out, sizeof(double), 2, stdout) != 2) return EXIT_FAILURE;
        }
    }
    return ferror(f) || fflush(stdout) || fclose(f) ? EXIT_FAILURE : EXIT_SUCCESS;
}
