// Generate a self-contained, same-camera comparison. The material edition
// uses unscaled HD frames, so its zoom centre can point at a fine detail.
import { readFileSync, writeFileSync } from 'node:fs'
import { output } from '../test/setup.mjs'

export const highlights = [
  ['woodwalk', '林间木廊', '41% 81%', '看木柱的纹路、长凳和草地交界处的光影。'],
  ['ibcourt', '国际部前庭', '61% 78%', '看石材颗粒和斜射阳光下的墙面。'],
  ['iblibrary', 'B010 图书馆', '21% 63%', '看书架立板的竖纹和柜门的反光。'],
  ['ibglass', '玻璃连廊', '76% 71%', '看窗框、栏杆的光泽和走廊地面的细纹。'],
  ['piano', '音乐厅琴廊', '51% 66%', '看琴身的光泽和地面石材。'],
  ['classroom', '教室', '65% 70%', '看课桌、椅背与地板接触处的明暗。'],
  ['track', '田径场', '58% 78%', '看跑道的橡胶颗粒和草坪色差。'],
  ['lounge', '方塔休息区', '61% 74%', '看胡桃木桌面、金属扶手与皮面上的窗光。'],
  ['classyard', '教学楼庭院', '93% 57%', '看砖缝的起伏和墙脚、台阶的明暗。'],
  ['arcade', '竺可桢长廊', '27% 82%', '看栏杆脚下的接触阴影、石板颗粒和木长椅。'],
]

const text = (path) => readFileSync(new URL(path, import.meta.url), 'utf8')
function render(scenes, data, materials) {
  const key = materials ? 'B' : 'G'
  const labels = materials
    ? ['原版材质', '增强材质', '1920 × 1080', '1920 × 1080']
    : ['标准', '自适应高清', '2498 × 1561', '2683 × 1677']
  const vars = {
    TITLE: materials ? '材质对比' : '画质对比',
    KEY: key,
    BEFORE: labels[0],
    AFTER: labels[1],
    LEFT: materials ? '原版' : '标准',
    RIGHT: materials ? '增强' : '高清',
    SIZE_A: labels[2],
    SIZE_B: labels[3],
    MARK: text('../../src/index.html').match(/<svg viewBox="0 0 48 57"[\s\S]*?<\/svg>/)[0],
    TABS: scenes
      .map(([id, name]) => '<button data-view="' + id + '" aria-pressed="false">' + name + '</button>')
      .join('\n'),
    FIRST: scenes[0][0],
    NOTE: materials
      ? '同一视角与高清分辨率，已固定水波。点「近看」可放大局部细节。'
      : '1440 × 900 视口 · 屏幕像素比 2 · 两侧为同机位的静止画面局部，已固定水波。标注尺寸为整幅画面的实际渲染尺寸。',
    SOURCES: JSON.stringify(data),
  }
  const page = text('compare.html').replace(/__([A-Z_]+)__/g, (_, k) => {
    if (!(k in vars)) throw Error('Unknown comparison variable ' + k)
    return vars[k]
  })
  writeFileSync(output + '同机位' + vars.TITLE + '.html', page)
}

export const qualityComparison = (scenes, data) => render(scenes, data, false)
export function materialComparison() {
  const png = (id, mode) =>
    'data:image/png;base64,' +
    readFileSync(output + 'chromium-material-' + id + '-' + mode + '.png').toString('base64')
  render(
    highlights,
    Object.fromEntries(
      highlights.map(([id, , origin, hint]) => [
        id,
        {
          standard: png(id, 'original'),
          hd: png(id, 'enhanced'),
          origin,
          hint,
        },
      ]),
    ),
    true,
  )
}
