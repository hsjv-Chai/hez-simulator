import plaza from '../../src/views.json' with { type: 'json' }
import outdoors from './outdoors.json' with { type: 'json' }
import inside from './rooms.json' with { type: 'json' }
import ib from './ib.json' with { type: 'json' }

const buildings = {
  teaching: '仲云楼',
  academy: '鹤琴书院',
  canteen: '学生食堂',
  arena: '君复体育馆',
  concert: '箴华音乐厅',
  xiwen: '希文楼',
  dafu: '达夫图书馆',
  tower: '方塔',
  admin: '行政楼',
  international: '国际部',
}
export const views = [
  ...plaza.map((p) => ({ ...p, name: p.id === 'gym' ? '体育馆前' : p.name, eye: 1.78, zone: '校前广场' })),
  ...outdoors,
  ...inside.map((p) => ({ ...p, zone: buildings[p.house] })),
].map((v, i) => ({ ...v, i }))
export const byId = Object.fromEntries(views.map((v) => [v.id, v]))
export const featured = ['spring', 'bridge', 'chizi', 'track', 'classroom'].map((k) => byId[k])
export const insideViews = views.filter((v) => v.house)
export const outsideViews = views.filter((v) => !v.house)
export function locationName(v) {
  return v.name.endsWith('层南廊') ? buildings[v.house] + v.name : v.name
}
export const doors = {
  teaching: 'classyard',
  academy: 'college',
  canteen: 'refectory',
  arena: 'gym',
  concert: 'concert',
  xiwen: 'link',
  dafu: 'library',
  tower: 'drop',
  admin: 'courtyard',
  international: 'ibcourt',
}
export function closest(pos, list) {
  let best = Infinity,
    result
  for (const v of list) {
    const d = (pos.x - v.x) ** 2 + (pos.y - v.y) ** 2
    if (d < best) {
      best = d
      result = v
    }
  }
  return result
}
export function nearby(pos) {
  if (pos.house === 'international' && pos.y >= ib.bridge.south) return byId.arches
  if (pos.house) return byId[doors[pos.house]]
  let nearest,
    dist = Infinity
  for (const v of insideViews) {
    const exit = nearby(v)
    const d = Math.min(Math.hypot(pos.x - v.x, pos.y - v.y), Math.hypot(pos.x - exit.x, pos.y - exit.y) * 3)
    if (d < dist && d < 17) {
      nearest = v
      dist = d
    }
  }
  return nearest
}
