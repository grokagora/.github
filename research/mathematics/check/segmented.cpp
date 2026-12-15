#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>

struct Progression {
    uint64_t next, step;
};

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    const auto size = std::stoull(argv[1]);
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::vector<Progression> marks;
    Progression p;
    while (std::cin >> p.next >> p.step) {
        if (p.next >= p.step || size % p.step) return 1;
        marks.push_back(p);
    }
    if (!std::cin.eof() || marks.empty()) return 1;

    constexpr uint64_t width = 1 << 23;
    std::vector<uint8_t> block(width);
    for (uint64_t left = 0; left < size; left += width) {
        const auto right = std::min<uint64_t>(size, left + width);
        std::fill(block.begin(), block.end(), 1);
        for (auto &mark : marks) {
            for (; mark.next < right; mark.next += mark.step)
                block[mark.next - left] = 0;
        }
        for (uint64_t k = left; k < right; k++) {
            if (!block[k - left]) continue;
            uint64_t value = 24 * k + 1;
            for (int j = 0; j < 8; j++, value >>= 8)
                if (std::putchar(value & 255) == EOF) return 1;
        }
    }
    return std::fflush(stdout) != 0;
}
