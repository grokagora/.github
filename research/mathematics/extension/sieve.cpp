#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <unordered_map>
#include <utility>
#include <vector>

using namespace std;
using U = uint64_t;
using Wide = unsigned __int128;
constexpr U cutoff = 100000;
constexpr U objective = 25878772920, unresolved = 2101514;
const vector<int> primes = [] {
    vector<int> list;
    for (int p = 2; p <= int(cutoff); p++) {
        bool ok = true;
        for (int d : list) {
            if (d * d > p) break;
            if (p % d == 0) {
                ok = false;
                break;
            }
        }
        if (ok) list.push_back(p);
    }
    return list;
}();

Wide power(Wide x, int n) {
    Wide acc = 1;
    for (int i = 0; i < n; ++i) acc *= x;
    return acc;
}

// Floating point gives a starting guess only. The final rounding is checked in integers.
U ceil_root(Wide x, int n) {
    U a = pow((double)x, 1.0 / n);
    while (power(a, n) < x) ++a;
    while (a && power(a - 1, n) >= x) --a;
    return a;
}

// Bound the divisor count of n^j to power r by a constant times n.
U constant(U excluded, int j, int r) {
    Wide num = 1, den = 1;
    for (int p : primes) {
        if (p >= (int)power(j + 1, r)) break;
        if (excluded % p == 0) continue;
        int e = 0;
        while (power(1 + j * (e + 1), r) > p * power(1 + j * e, r)) e++;
        num *= power(1 + j * e, r);
        den *= power(p, e);
    }
    return (num + den - 1) / den;
}

vector<U> divs(U n) {
    vector<U> ds{1};
    for (int p : primes) {
        if (n == 1) break;
        if (n % p) continue;
        n /= p;
        int len = ds.size();
        for (int i = 0; i < len; ++i) ds.push_back(ds[i] * p);
    }
    if (n != 1) throw runtime_error("expected a squarefree divisor");
    return ds;
}

// Rows a, b and c group (14a), (14b/15a) and (15c) respectively.
struct Term {
    U d, k, b, weight, upper;
    char row;
    Wide value(U q) const {
        if (row == 'a') return ((d * q % 4 == 3 ? 1 : 3) * d * q + 1) / 4;
        if (row == 'b') return k / b * q + b;
        return Wide(4) * k * b * q + 1;
    }
    U coarse(U q) const {
        int exponent = row == 'a' ? 2 : 1;
        Wide val = value(q);
        if (row == 'b')
            while (val % 2 == 0) val /= 2;
        U tau = 1;
        for (int p : primes) {
            if (val == 1) break;
            if (p >= 131) {
                // Every remaining factor is at least p.
                while (val >= U(p)) {
                    val /= p;
                    tau *= 1 + exponent;
                }
                break;
            }
            if (val < U(p) * p) {
                tau *= 1 + exponent;
                break;
            }
            if (val % p) continue;
            int e = 0;
            do {
                val /= p;
                e++;
            } while (val % p == 0);
            tau *= 1 + exponent * e;
        }
        return min(upper, weight * (row == 'c' ? tau / 2 : tau));
    }
};

struct Study {
    U m = 1, H = 1, all = 0;
    vector<Term> terms;
    vector<U> P;
    Study(vector<U> prefix, U cap) : P(prefix) {
        for (U p : P) {
            m *= p;
            H *= (p - 1) / 2;
        }
        if ((!P.empty() && P.back() > 71) || m > 114779665 || H > 453600 || m * cap > 5011506500000)
            throw runtime_error("outside audited bounds");
        if (!cap) return;
        U fixed = 0;
        for (U d : divs(m)) {
            U w = H;
            for (U p : P)
                if (d % p == 0) w /= (p - 1) / 2;
            U bound = ceil_root(Wide(constant(d, 2, 3)) * ((3 * d * cap + 4) / 4), 3);
            terms.push_back({d, 0, 0, w, w * bound, 'a'});
            for (U h : {1, 2, 3, 6}) {
                U g = d * h;
                U c = constant(g * 2, 1, 5);
                for (U b : divs(g)) {
                    U t = ceil_root(Wide(c) * (g / b * cap + b), 5);
                    terms.push_back({d, g, b, w, w * t, 'b'});
                    t = ceil_root(Wide(c) * (Wide(4) * b * g * cap + 1), 5);
                    terms.push_back({d, g, b, w, w * ((t + 1) / 2), 'c'});
                }
                for (U a : divs(g)) {
                    if (a % 2 == 0) continue;
                    U cases = divs(g / a).size();
                    fixed += w * cases * (5 + divs(a).size());
                }
            }
        }
        sort(terms.begin(), terms.end(), [](auto &x, auto &y) { return x.upper > y.upper; });
        all = fixed;
        for (auto &t : terms) all += t.upper;
    }
    bool ruled_out(U q, U loss) const {
        return (q - 1) * H > loss && Wide((q - 1) * H - loss) * objective > Wide(q) * 24 * m * unresolved;
    }
};
Wide mul(Wide x, Wide y, Wide m) {
    if (m <= numeric_limits<U>::max()) return x * y % m;
    Wide acc = 0;
    while (y) {
        if (y & 1) {
            acc += x;
            if (acc >= m) acc -= m;
        }
        x += x;
        if (x >= m) x -= m;
        y >>= 1;
    }
    return acc;
}

Wide modpow(Wide x, Wide e, Wide m) {
    Wide acc = 1;
    while (e) {
        if (e & 1) acc = mul(acc, x, m);
        x = mul(x, x, m);
        e >>= 1;
    }
    return acc;
}

// The caller removes prime factors below 71 before the twelve-base test.
bool prime(Wide n) {
    if (n < 71 || n >= (Wide(1) << 78)) throw runtime_error("primality limit");
    Wide odd = n - 1;
    while (odd % 2 == 0) odd >>= 1;
    for (int p : primes) {
        if (p > 37) break;
        Wide v = modpow(p, odd, n);
        if (v == 1) continue;
        Wide t = odd;
        while (v != n - 1) {
            t *= 2;
            if (t == n - 1) return false;
            v = mul(v, v, n);
        }
    }
    return true;
}

Wide gcd_wide(Wide a, Wide b) {
    while (b) {
        a %= b;
        swap(a, b);
    }
    return a;
}

Wide split(Wide n) {
    for (int c = 1; c < 100; c++) {
        Wide x = 2, y = 2, d = 1;
        while (d == 1) {
            Wide t = 1;
            for (int i = 0; i < (n < 100000000 || c > 5 ? 1 : 32); ++i) {
                x = mul(x, x, n) + c;
                if (x >= n) x -= n;
                y = mul(y, y, n) + c;
                if (y >= n) y -= n;
                y = mul(y, y, n) + c;
                if (y >= n) y -= n;
                t = mul(t, x > y ? x - y : y - x, n);
            }
            d = gcd_wide(n, t);
        }
        if (d < n) return d;
    }
    throw runtime_error("split failed");
}
void decompose(Wide n, vector<Wide> &fs) {
    if (prime(n)) {
        fs.push_back(n);
        return;
    }
    Wide d = split(n);
    decompose(d, fs);
    decompose(n / d, fs);
}

struct Trial {
    U q;
    bool collect, full;
    U fixed = 0, unknown = 0, linear = 0;
    U m, H;
    const vector<U> &P;
    struct Group {
        U d = 0, w = 0;
        vector<U> parts;
        vector<U> marked;
    };
    vector<Group> groups;
    array<array<bool, 80>, 80> qr{};
    vector<U> roots[80][80];
    Trial(Study const &s, U q_, bool collect, bool all = false)
        : q(q_), collect(collect), full(all), m(s.m), H(s.H), P(s.P) {
        for (U d : divs(m)) {
            auto &g = groups.emplace_back();
            g.w = H;
            g.d = d;
            for (U p : P)
                if (d % p == 0) {
                    g.parts.push_back(p);
                    g.w /= (p - 1) / 2;
                }
        }
        for (U p : primes) {
            if (p >= 80) break;
            if (p == 2) continue;
            for (U x = 1; x < p; ++x) qr[p][x * x % p] = true;
            for (U x = 1; x < p; ++x)
                if ((full && p != 3) || qr[p][x]) roots[p][x * x % p].push_back(x);
        }
    }
    bool fits(Group const &g, U v) {
        if (full) return true;
        for (U p : g.parts)
            if (!qr[p][v % p]) return false;
        return true;
    }
    static U inv(U n, U mod) {
        int64_t a = 0, b = 1;
        U r = mod, s = n;
        while (s) {
            U t = r / s;
            auto next = a - int64_t(t) * b;
            a = b;
            b = next;
            r -= t * s;
            swap(r, s);
        }
        if (r != 1) throw runtime_error("invalid inverse");
        return a < 0 ? mod - U(-a) : U(a);
    }

    void add(Group &g, U v) {
        if (!fits(g, v)) return;
        if (collect) g.marked.push_back(v % (g.d * q));
        fixed += g.w;
    }

    void row_15b(Group &g, U a, U k, U b, U c) {
        if ((a + 1) % (4 * gcd(k, U(6))) || (b + c) % gcd(a, U(3))) return;
        U z = inv(Wide(4) * k * b % a, a);
        add(g, 4 * k * a - a + 4 * k * (a - Wide(z) * c % a));
    }

    void row_15d(Group &g, U a, U k, U c) {
        if ((a + 1) % (4 * gcd(k, U(6)))) return;
        U count = 1;
        U crt[256]{};
        for (U p : primes) {
            if (p > a || p > 71) break;
            if (a % p != 0) continue;
            U x = (4 * c % p) * (k % p) % p;
            auto &available = roots[p][p - x];
            if (available.empty()) return;
            U h = a / p * inv(a / p % p, p);
            if (count * available.size() > 256) throw runtime_error("CRT width");
            for (U i = 0; i < count; i++) {
                if (available.size() == 2) crt[count + i] = crt[i] + h * available[1];
                crt[i] += h * available[0];
            }
            count *= available.size();
        }
        U z = inv(4 * k % a, a);
        for (U i = 0; i < count; i++) add(g, 4 * k * (Wide(crt[i]) * z % a) + a * (4 * k - 1));
    }

    void constants(Group &g, U h) {
        U n = g.d * h;
        for (U a : divs(n)) {
            if (a % 2 == 0) continue;
            U k = n / a;
            for (U b : divs(k)) {
                U c = k / b;
                // q in B is impossible in (14c) on square prefixes. In (15d) only q in D survives.
                for (U f : {a, a * q}) {
                    U kk = f == a ? k * q : k;
                    Wide x = Wide(4) * b * kk + f;
                    if ((x + 1) % (4 * h) == 0) add(g, 4 * n * q - U(x % (4 * n * q)));
                }
                if (full) {
                    Wide x = Wide(4) * b * q * k * q + a;
                    if ((x + 1) % (4 * h) == 0) add(g, 4 * n * q - U(x % (4 * n * q)));
                    row_15d(g, a * q, k, b);
                }
                row_15b(g, a * q, k, b, c);
                if (a > 1) {
                    row_15b(g, a, k * q, b * q, c);
                    row_15b(g, a, k * q, b, c * q);
                    row_15d(g, a, k * q, b);
                    if (full) row_15d(g, a, k * q, b * q);
                }
            }
        }
    }

    void hit(Group &g, char row, U h, Wide e) {
        U r;
        if (row == 'a') {
            if ((4 * e + 1) % h) return;
            r = g.d * q - U(4 * e % (g.d * q));
        } else {
            if ((e + 1) % (4 * h)) return;
            r = g.d * q - U(e % (g.d * q));
        }
        if (!fits(g, r)) return;
        if (collect) {
            g.marked.push_back(r);
            if (row == 'b') g.marked.push_back(inv(r, g.d * q));
        }
        linear += row == 'b' ? 2 * g.w : g.w;
    }
    U loss(vector<U> const &seed = {}, vector<U> *out = nullptr) {
        vector<U> base{0};
        U step = 1;
        if (!full)
            for (U p : P) {
                U size = base.size();
                U i = inv(step % p, p);
                for (U index = 0; index < size; index++) {
                    U r = base[index];
                    for (U k = 1; k <= (p - 1) / 2; k++) {
                        U t = r + step * ((k * k + p - r % p) * i % p);
                        if (k == 1)
                            base[index] = t;
                        else
                            base.push_back(t);
                    }
                }
                step *= p;
            }
        if (full) base = seed;
        U word = q / 64 + 1;
        if (word > 64) throw runtime_error("mask width");
        vector<vector<U>> masks;
        vector<unordered_map<U, U>> tabs;
        for (auto &g : groups) {
            auto &tab = tabs.emplace_back();
            auto &arr = masks.emplace_back();
            for (auto z : g.marked) {
                U x = z % q;
                if (x == 0 || (!full && modpow(x, (q - 1) / 2, q) != q - 1))
                    throw runtime_error("nonunit or square");
                U t = z % g.d;
                auto result = tab.emplace(t, arr.size());
                if (result.second) arr.resize(arr.size() + word, 0);
                arr[result.first->second + x / 64] |= U(1) << (x % 64);
            }
        }
        // Unvisited square prefixes always retain the (q-1)/2 square lifts.
        U bound = full ? 0 : (q - 1) * H / 2;
        for (U r : base) {
            U mark[64]{};
            for (U i = 0; i < groups.size(); i++) {
                auto it = tabs[i].find(r % groups[i].d);
                if (it == tabs[i].end()) continue;
                U offset = it->second;
                for (U j = 0; j < word; j++) mark[j] |= masks[i][offset + j];
            }
            if (!full) bound -= (q - 1) / 2;
            if (out) {
                U inverse = inv(m % q, q);
                for (U x = 1; x < q; ++x)
                    if (!(mark[x / 64] & (U(1) << (x % 64))))
                        out->push_back(r + m * ((q + x - r % q) * inverse % q));
            }
            for (U j = 0; j < word; j++) bound += __builtin_popcountll(mark[j]);
            if (!full && (q - 1) * H > bound &&
                Wide((q - 1) * H - bound) * objective > Wide(q) * 24 * m * unresolved)
                break;
        }
        return bound;
    }
    int trial_limit = 0;
    void enumerate(Group &g, char row, U h, Wide n) {
        if (row == 'b')
            while (n % 2 == 0) n /= 2;
        int j = row == 'a' ? 2 : 1;
        Wide ds[32768];
        U cnt = 1;
        ds[0] = 1;
        auto expand = [&](Wide p, int e) {
            Wide pp = 1;
            if (cnt * (e + 1) > 32768) throw runtime_error("too many divisors");
            for (int i = 1; i <= e; i++) {
                pp *= p;
                for (U k = 0; k < cnt; ++k) ds[i * cnt + k] = ds[k] * pp;
            }
            cnt *= e + 1;
        };
        for (U p : primes) {
            if (n == 1) break;
            if (n < p * p) {
                expand(n, j);
                break;
            }
            if (!trial_limit && p >= 71) {
                vector<Wide> fs;
                decompose(n, fs);
                sort(fs.begin(), fs.end());
                for (int l = 0, r; l < (int)fs.size(); l = r) {
                    r = l + 1;
                    while (r < (int)fs.size() && fs[l] == fs[r]) r++;
                    expand(fs[l], (r - l) * j);
                }
                break;
            }
            if (trial_limit && p >= U(trial_limit)) {
                U tau = 1;
                Wide rest = n;
                while (rest >= p) {
                    rest /= p;
                    tau *= 1 + j;
                }
                // Treat the unfactored part as a single block. Charge every other possible divisor.
                unknown += g.w * cnt * (tau - (1 + j)) * (row == 'b' ? 2 : 1);
                expand(n, j);
                break;
            }
            if (n % p) continue;
            int e = 0;
            do {
                n /= p;
                e++;
            } while (n % p == 0);
            expand(p, e * j);
        }
        for (U i = 0; i < cnt; i++) hit(g, row, h, ds[i]);
    }

    void test(int limit) {
        trial_limit = limit;
        for (auto &g : groups) {
            constants(g, 1);
            constants(g, 2);
            constants(g, 3);
            constants(g, 6);
            U a = g.d * q % 4 == 3 ? 1 : 3;
            enumerate(g, 'a', a, (a * g.d * q + 1) / 4);
            for (U h : {1, 2, 3, 6}) {
                U k = g.d * h;
                for (U b : divs(k)) {
                    enumerate(g, 'b', h, k / b * q + b);
                    enumerate(g, 'c', h, Wide(4) * k * b * q + 1);
                    if (full) enumerate(g, 'c', h, Wide(4) * k * b * q * q + 1);
                }
            }
        }
    }
};

U fullcount(const vector<U> &P) {
    vector<U> base{0}, prev;
    for (U q : P) {
        if (q > 71) throw runtime_error("unexpected full solve");
        Study s(prev, 0);
        Trial T(s, q, true, true);
        T.test(0);
        vector<U> next;
        U count = base.size() * (q - 1) - T.loss(base, q == P.back() ? nullptr : &next);
        if (q == P.back()) return count;
        if (count != next.size()) throw runtime_error("lift mismatch");
        base = std::move(next);
        prev.push_back(q);
    }
    throw runtime_error("empty prefix");
}

int main() {
    vector<U> prefix(7);
    U cap;
    while (cin >> cap) {
        for (U &p : prefix)
            if (!(cin >> p)) throw runtime_error("invalid prefix");
        Study s(prefix, cap);
        if (cap == cutoff && !s.ruled_out(cap, s.all)) throw runtime_error("tail bound failed");
        vector<pair<U, U>> fallback;
        U coarse = 0, partial = 0, exact = 0, unions = 0;
        for (U q : primes) {
            if (q <= prefix.back()) continue;
            if (q > cap) break;

            if (q >= 5000) {
                U bound = s.all;
                for (auto &t : s.terms) {
                    if (s.ruled_out(q, bound)) break;
                    bound -= t.upper - t.coarse(q);
                }
                if (s.ruled_out(q, bound)) {
                    coarse++;
                    continue;
                }
            }

            bool passed = false;
            for (U limit : {131, 1009}) {
                if (q < (limit == 131 ? 1600 : 500)) continue;
                Trial t(s, q, false);
                t.test(limit);
                if (s.ruled_out(q, t.fixed + t.linear + t.unknown)) {
                    passed = true;
                    break;
                }
            }
            if (passed) {
                partial++;
                continue;
            }

            Trial t(s, q, true);
            t.test(0);
            if (s.ruled_out(q, t.fixed + t.linear)) {
                exact++;
                continue;
            }
            if (s.ruled_out(q, t.loss())) {
                unions++;
                continue;
            }
            auto all = prefix;
            all.push_back(q);
            fallback.emplace_back(q, fullcount(all));
        }
        cout << s.H << ' ' << (cap == cutoff ? s.all : 0) << ' ' << coarse << ' ' << partial << ' ' << exact
             << ' ' << unions;
        for (auto [q, count] : fallback) cout << ' ' << q << ' ' << count;
        cout << endl;
    }
}
