#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

using i64 = int64_t;
using wide = __int128_t;
constexpr i64 d = 2048, side = 96 * d, unit = 100000;
using Point = std::pair<i64, i64>;
using Field = std::map<Point, i64>;

struct Turn {
    i64 p, q, da, db;
    bool operator<(const Turn &b) const { return p * b.q < q * b.p; }
};

void need(bool ok) {
    if (!ok)
        throw std::runtime_error("invalid certificate");
}

wide up(wide a, wide b) {
    need(b > 0 && a >= 0);
    return (a + b - 1) / b;
}

constexpr wide square(wide x) {
    return x * x;
}

// f is affine in reciprocal slope. Bound f^2 by its endpoint secant.
wide piece(i64 a, i64 b, i64 p, i64 q, i64 s, i64 t) {
    i64 width = s * q - p * t;
    need(width >= 0);
    if (!width)
        return 0;
    if (!b)
        return up(square(a) * width, q * t);
    need(p > 0);
    wide left = up(square(wide(a) * p + wide(b) * q), p * p);
    wide right = up(square(wide(a) * s + wide(b) * t), s * s);
    wide mean =
        left >= right ? up(left + right, 2) : up(left * p * t + right * q * s, p * t + q * s);
    return up(mean * width, q * t);
}

wide chart(const Field &field, Point pivot, Point centre, int sign) {
    std::vector<Turn> changes;
    changes.reserve(field.size());
    i64 a = 0, b = 0;
    for (auto [loc, c] : field) {
        if (!c)
            continue;
        c *= sign;
        auto [x, y] = loc;
        i64 A = x - pivot.first, B = sign * (pivot.second - y);
        i64 u = c > 0 ? A : x - centre.first;
        i64 v = c > 0 ? B : sign * (centre.second - y);
        // A negative hinge uses a supporting plane at the box centre.
        need(v || c > 0);
        if (v > 0 || (!v && u > 0)) {
            a += A * c;
            b += B * c;
        }
        if (u * v < 0 && std::abs(v) < std::abs(u)) {
            i64 jump = u > 0 ? c : -c;
            changes.push_back({std::abs(v), std::abs(u), jump * A, jump * B});
        }
    }
    need(!b);
    std::sort(changes.begin(), changes.end());
    i64 p = 0, q = 1;
    wide sum = 0;
    for (auto [s, t, da, db] : changes) {
        sum += piece(a, b, p, q, s, t);
        a += da;
        b += db;
        p = s;
        q = t;
    }
    return sum + piece(a, b, p, q, 1, 1);
}

constexpr wide target = square(unit * side) * 1000000 / 303964;
int boxes = 0;
wide bound(const Field &field, i64 x, i64 y, i64 size) {
    ++boxes;
    wide peak = 0;
    for (i64 a : {x, x + size})
        for (i64 b : {y, y + size}) {
            wide val = 0;
            for (int sign : {1, -1}) {
                val += chart(field, {a, b}, {x + size / 2, y + size / 2}, sign);
                val += chart(field, {b, a}, {y + size / 2, x + size / 2}, sign);
            }
            peak = std::max(peak, val);
            if (peak >= target && size >= 4) {
                wide child_max = 0;
                for (i64 c : {x, x + size / 2})
                    for (i64 e : {y, y + size / 2}) {
                        wide child = bound(field, c, e, size / 2);
                        if (child >= target)
                            return child;
                        child_max = std::max(child_max, child);
                    }
                return child_max;
            }
        }
    return peak;
}

void add(Field &f, i64 x, i64 y, i64 width, i64 g) {
    f[{x, y}] -= g;
    f[{x + width, y}] += g;
    f[{x, y + width}] += g;
    f[{x + width, y + width}] -= g;
}

int main(int argc, char **argv) {
    need(argc == 3);
    std::ifstream base(argv[1]), tiles(argv[2]);
    int n = 0;
    base >> n;
    need(n == 96);
    Field field;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            i64 h;
            need(bool(base >> h));
            add(field, i * d, j * d, d, h);
        }
    wide peak = 0;
    for (int row = 0; row < 301; row++) {
        i64 i, j, h;
        need(bool(tiles >> i >> j >> h));
        need(0 <= j && j <= i && i < 32 && 0 < h && h <= 400000);
        constexpr i64 step = d / 64;
        i64 x = 91 * d - (i + 1) * step, y = 91 * d - (j + 1) * step;
        add(field, x, y, step, h);
        if (i != j)
            add(field, y, x, step, h);
        i64 variation = 0;
        for (auto &entry : field)
            variation += std::abs(entry.second);
        need(variation <= 128324756);
        wide val = bound(field, x, y, step);
        if (val >= target) {
            std::cerr << "unresolved at stage " << row + 1 << '\n';
            return 1;
        }
        peak = std::max(peak, val);
    }
    std::string extra;
    need(!(tiles >> extra));
    auto floor_margin =
        (1000000 * square(unit * side) - 303964 * peak) * 1000000 / square(unit * side);
    std::cout << boxes << " boxes, minimum slack >= " << i64(floor_margin) << " / 10^12\n";
}
