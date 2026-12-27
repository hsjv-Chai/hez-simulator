// Rasterize the actual source triangles in metre coordinates. Sample projected
// edges as well as interiors so a thin vertical pane cannot disappear between
// neighbouring cell centres. Called only when regenerating navigation data.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

struct Vec {
  float x, y, z;
};
struct Grid {
  int nx, ny;
  float x, y, step, floorMin, floorMax, clearance;
  float *ground, *height;
  uint8_t *barrier, *category;
};

extern "C" void raster(Grid *g, int length, const Vec *vertices, const uint8_t *rules, const uint8_t *style,
                       int pass) {
  const int w = g->nx, h = g->ny;
  for (int t = 0; t < length; ++t) {
    const int rule = rules[t];
    if (pass == 0 && rule == 0)
      continue;
    Vec a = vertices[3 * t], b = vertices[3 * t + 1], c = vertices[3 * t + 2];
    const auto low = std::min({a.z, b.z, c.z}), high = std::max({a.z, b.z, c.z});
    if (pass == 1 && (low > g->floorMax + 2 || high < g->floorMin))
      continue;
    auto toGrid = [&](Vec &p) {
      p.x = (p.x - g->x) / g->step;
      p.y = (p.y - g->y) / g->step;
    };
    toGrid(a);
    toGrid(b);
    toGrid(c);
    float x0 = std::min({a.x, b.x, c.x}), x1 = std::max({a.x, b.x, c.x});
    float y0 = std::min({a.y, b.y, c.y}), y1 = std::max({a.y, b.y, c.y});
    if (x1 < 0 || x0 >= w || y1 < 0 || y0 >= h)
      continue;
    const float dx = b.x - a.x, dy = b.y - a.y, ex = c.x - a.x, ey = c.y - a.y, det = dx * ey - dy * ex;
    auto put = [&](int i, float z) {
      if (pass == 0) {
        if (z >= g->height[i]) {
          g->height[i] = z;
          g->category[i] = style[t];
        }
        if (rule == 1 && z >= g->floorMin && z <= g->floorMax)
          g->ground[i] = std::max(g->ground[i], z);
      } else if ((z > g->ground[i] + g->clearance && z < g->ground[i] + 1.94f) ||
                 (rule == 3 && z >= g->ground[i] - .09f && z < g->ground[i] + 1.9f)) {
        g->barrier[i] = 1;
      }
    };
    if (std::abs(det) > 1e-7f) {
      const int start = std::max(0, (int)ceil(x0)), end = std::min(w - 1, (int)floor(x1));
      for (int y = std::max(0, (int)ceil(y0)); y <= std::min(h - 1, (int)floor(y1)); ++y) {
        for (int x = start; x <= end; ++x) {
          const float u = ((x - a.x) * ey - (y - a.y) * ex) / det,
                      v = ((y - a.y) * dx - (x - a.x) * dy) / det;
          if (u >= -1e-5f && v >= -1e-5f && u + v <= 1.00001f)
            put(y * w + x, a.z + u * (b.z - a.z) + v * (c.z - a.z));
        }
      }
    }
    if (pass == 0)
      continue;
    auto edge = [&](Vec p, Vec q) {
      const int steps =
          1 + (int)std::ceil(
                  std::max({std::abs(q.x - p.x), std::abs(q.y - p.y), std::abs(q.z - p.z) * 2.f}) * 1.6f);
      for (int j = 0; j <= steps; j++) {
        const float u = float(j) / steps;
        int x = (int)std::floor(.5f + p.x + (q.x - p.x) * u),
            y = (int)std::floor(.5f + p.y + (q.y - p.y) * u);
        if (x >= 0 && x < w && y >= 0 && y < h)
          put(y * w + x, p.z + (q.z - p.z) * u);
      }
    };
    edge(a, b);
    edge(b, c);
    edge(c, a);
  }
}

// Keep the component that can actually be reached from an entrance.
// No diagonal hopping over a corner and no abrupt vertical steps.
extern "C" int flood(int w, int h, float *ground, uint8_t *mask, int start, float step) {
  if (start < 0 || start >= w * h || mask[start] != 1)
    return 0;
  std::vector<int> queue{start};
  mask[start] = 2;
  for (size_t j = 0; j < queue.size(); j++) {
    int i = queue[j];
    for (int delta : {-1, 1, -w, w}) {
      int k = i + delta;
      if (k < 0 || k >= w * h || mask[k] != 1 || std::abs(ground[i] - ground[k]) > step)
        continue;
      mask[k] = 2;
      queue.push_back(k);
    }
  }
  return (int)queue.size();
}
