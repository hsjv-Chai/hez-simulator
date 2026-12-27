// CPU-only local ambient occlusion, evaluated once on the authoring machine.
// A short ray length keeps interiors, vegetation and exterior light independent.
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <thread>
#include <vector>

namespace {
struct V {
  float x, y, z;
  float axis(int i) const { return i == 0 ? x : i == 1 ? y : z; }
  V operator+(V a) const { return {x + a.x, y + a.y, z + a.z}; }
  V operator-(V a) const { return {x - a.x, y - a.y, z - a.z}; }
  V operator*(float s) const { return {x * s, y * s, z * s}; }
  V cross(V a) const { return {y * a.z - z * a.y, z * a.x - x * a.z, x * a.y - y * a.x}; }
  float dot(V a) const { return x * a.x + y * a.y + z * a.z; }
  V unit() const { return *this * (1 / std::sqrt(std::max(1.e-12f, dot(*this)))); }
};
V low(V a, V b) { return {std::min(a.x, b.x), std::min(a.y, b.y), std::min(a.z, b.z)}; }
V high(V a, V b) { return {std::max(a.x, b.x), std::max(a.y, b.y), std::max(a.z, b.z)}; }
struct Triangle {
  V p, a, b, center;
};
struct Node {
  V lo{1e7, 1e7, 1e7}, hi{-1e7, -1e7, -1e7};
  int begin = 0, end = 0, left = -1, right = -1;
};
struct Tree {
  std::vector<Node> nodes;
  std::vector<Triangle> tris;
  int build(int first, int last) {
    int index = (int)nodes.size();
    nodes.emplace_back();
    Node b;
    V l = b.lo, h = b.hi;
    for (int i = first; i < last; i++) {
      auto &t = tris[i];
      l = low(l, t.center);
      h = high(h, t.center);
      b.lo = low(b.lo, low(t.p, low(t.p + t.a, t.p + t.b)));
      b.hi = high(b.hi, high(t.p, high(t.p + t.a, t.p + t.b)));
    }
    if (last - first <= 8) {
      b.begin = first;
      b.end = last;
    } else {
      auto d = h - l;
      int axis = (d.x > d.y && d.x > d.z) ? 0 : d.y > d.z ? 1 : 2;
      int mid = (first + last) / 2;
      std::nth_element(tris.begin() + first, tris.begin() + mid, tris.begin() + last,
                       [axis](const Triangle &a, const Triangle &b) {
                         return a.center.axis(axis) < b.center.axis(axis);
                       });
      b.left = build(first, mid);
      b.right = build(mid, last);
    }
    nodes[index] = b;
    return index;
  }
  void hit(int id, V o, V d, V inv, float &limit) const {
    const auto &q = nodes[id];
    V start = q.lo - o, end = q.hi - o;
    V a{start.x * inv.x, start.y * inv.y, start.z * inv.z};
    V b{end.x * inv.x, end.y * inv.y, end.z * inv.z};
    auto m = low(a, b), M = high(a, b);
    if (std::max(std::max(m.x, m.y), std::max(0.f, m.z)) >
        std::min(std::min(M.x, M.y), std::min(limit, M.z)))
      return;
    if (q.left >= 0) {
      hit(q.left, o, d, inv, limit);
      hit(q.right, o, d, inv, limit);
      return;
    }
    for (int i = q.begin; i < q.end; i++) {
      const auto &tri = tris[i];
      V p = d.cross(tri.b);
      float det = tri.a.dot(p);
      if (std::abs(det) < 1.e-10f)
        continue;
      V r = o - tri.p;
      float u = r.dot(p) / det;
      if (u < 0 || u > 1)
        continue;
      V s = r.cross(tri.a);
      float v = d.dot(s) / det;
      if (v < 0 || u + v > 1)
        continue;
      float t = tri.b.dot(s) / det;
      if (t > 0 && t < limit)
        limit = t;
    }
  }
};
Tree tree;
float inverse(float x) { return std::abs(x) < 1e-9f ? 1.e9f : 1.f / x; }
} // namespace
extern "C" void occluders(int count, const V *p) {
  tree.nodes.clear();
  tree.tris.clear();
  for (int i = 0; i < count; i++, p += 3)
    tree.tris.push_back({p[0], p[1] - p[0], p[2] - p[0], (p[0] + p[1] + p[2]) * (1.f / 3)});
  tree.build(0, count);
}
extern "C" void shade(int count, const V *points, const V *normals, float *values, float reach) {
  constexpr int rays = 12;
  V disc[rays];
  for (int i = 0; i < rays; i++) {
    float u = (i + .5f) / rays, angle = i * 2.39996323f;
    disc[i] = {std::sqrt(u) * std::cos(angle), std::sqrt(u) * std::sin(angle), std::sqrt(1 - u)};
  }
  std::atomic<int> cursor{0};
  auto worker = [&]() {
    for (;;) {
      int k = cursor.fetch_add(96);
      if (k >= count)
        return;
      for (int j = k; j < std::min(count, k + 96); j++) {
        V n = normals[j], p = points[j] + n * (.012f * reach);
        V x = n.cross(std::abs(n.z) > .92 ? V{1, 0, 0} : V{0, 0, 1}).unit(), y = n.cross(x);
        float sum = 0;
        for (auto r : disc) {
          V d = x * r.x + y * r.y + n * r.z;
          float t = reach;
          tree.hit(0, p, d, {inverse(d.x), inverse(d.y), inverse(d.z)}, t);
          sum += 1 - t / reach;
        }
        values[j] = std::max(.39f, 1.f - .8f * sum / rays);
      }
    }
  };
  std::vector<std::thread> pool;
  for (int i = 1; i < 4 && count > 1000; i++)
    pool.emplace_back(worker);
  worker();
  for (auto &t : pool)
    t.join();
}
