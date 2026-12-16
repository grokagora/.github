#include <algorithm>
#include <array>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

using Counts = std::array<int, 6>;

struct Tile {
    int x, y, side;
};

struct Strip {
    int height;
    Counts counts;
    std::vector<Tile> tiles;
};

class Search {
    static constexpr int width = 48;
    static constexpr int max_height = 141;
    std::array<int, width> skyline{};
    std::array<bool, max_height + 1> possible{};
    std::unordered_set<std::string> seen;
    std::map<Counts, Strip> distinct;
    std::vector<Tile> tiles;
    Counts counts{};

    void save(int height) {
        if (height == 12) return;
        // An extra four twelves can always be supplied by a separate row.
        Counts key = counts;
        key[3] %= 4;
        if (!distinct.count(key)) distinct.emplace(key, Strip{height, counts, tiles});
    }

    bool visited(int floor) {
        const bool flip = std::lexicographical_compare(
            skyline.begin(), skyline.end(), skyline.rbegin(), skyline.rend());
        std::string key(counts.begin(), counts.end());
        for (int i = 0; i < width;) {
            const int start = i;
            const int h = flip ? skyline[width-1-i] : skyline[i];
            while (i < width && (flip ? skyline[width-1-i] : skyline[i]) == h) ++i;
            key.push_back(static_cast<char>(i-start));
            key.push_back(static_cast<char>(h-floor));
        }
        return !seen.insert(key).second;
    }

    void extend(int height) {
        int x = 0, span = width+1, floor = height;
        for (int i = 0; i < width;) {
            const int start = i, h = skyline[i];
            while (i < width && skyline[i] == h) ++i;
            if (h == height || (start && skyline[start-1] < h)
                    || (i < width && skyline[i] < h)) continue;
            const int gap = i-start;
            if (!possible[gap]) return;
            if (h < floor || (h == floor && gap < span)) {
                floor = h;
                x = start;
                span = gap;
            }
        }
        if (floor == height) {
            save(height);
            return;
        }
        // A flat interior cut splits the strip into two smaller ones.
        if ((floor && span == width) || visited(floor)) return;
        for (int s = std::min({14, span, height-floor}); s >= 9; --s) {
            if (!possible[span-s] || !possible[height-floor-s] || counts[s-9] == 48) continue;
            std::fill_n(skyline.begin()+x, s, floor+s);
            ++counts[s-9];
            tiles.push_back({x, floor, s});
            extend(height);
            tiles.pop_back();
            --counts[s-9];
            std::fill_n(skyline.begin()+x, s, floor);
        }
    }

public:
    std::vector<Strip> run() {
        possible[0] = true;
        for (int h = 9; h <= max_height; ++h) {
            for (int s = 9; s <= std::min(h, 14); ++s) {
                if (possible[h-s]) possible[h] = true;
            }
            seen.clear();
            extend(h);
        }
        std::vector<Strip> strips;
        for (const auto& entry : distinct) strips.push_back(entry.second);
        std::sort(strips.begin(), strips.end(), [](const Strip& a, const Strip& b) {
            return a.height < b.height;
        });
        return strips;
    }
};

using Picks = std::vector<int>;
using Options = std::map<Counts, Picks>;

void combinations(const std::vector<Strip>& strips, int target,
                  const Counts& used, Picks& picks, Options& out) {
    if (static_cast<int>(picks.size()) == target) {
        out.emplace(used, picks);
        return;
    }
    const int first = picks.empty() ? 0 : picks.back();
    for (int i = first; i < static_cast<int>(strips.size()); ++i) {
        Counts next = used;
        for (int j = 0; j < 6; ++j) next[j] += strips[i].counts[j];
        if (*std::max_element(next.begin(), next.end()) > 48) continue;
        picks.push_back(i);
        combinations(strips, target, next, picks, out);
        picks.pop_back();
    }
}

void write(int x, int y, int side) {
    std::cout << x << ',' << y << ',' << side << '\n';
}

int main() {
    const auto strips = Search().run();
    Options triples, quadruples;
    Picks picks;
    combinations(strips, 3, {}, picks, triples);
    combinations(strips, 4, {}, picks, quadruples);
    for (int rows = 12; rows >= 0; --rows) {
        for (const auto& entry : triples) {
            Counts need;
            for (int j = 0; j < 6; ++j) need[j] = 48-entry.first[j];
            need[3] -= 4*rows;
            auto match = quadruples.find(need);
            if (match == quadruples.end()) continue;
            picks = entry.second;
            picks.insert(picks.end(), match->second.begin(), match->second.end());
            std::sort(picks.begin(), picks.end());
            std::cout << "x,y,side\n";
            for (int y = 0; y < 12*rows; y += 12)
                for (int x = 0; x < 48; x += 12) write(x, y, 12);
            int offset = 12*rows;
            for (int i : picks) {
                for (const auto& tile : strips[i].tiles) write(tile.x, offset+tile.y, tile.side);
                offset += strips[i].height;
            }
            return 0;
        }
    }
    throw std::runtime_error("No combination found");
}
