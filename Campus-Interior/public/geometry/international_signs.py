# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed lettering for the blue notice and the pull sticker. No fonts are loaded at build time."""
from functools import lru_cache
import json
from pathlib import Path
from kit import Shape
from international_parts import Face,mat,NORTH,DECK
from international_wings import ENTRY,book_band
from international_deck import OUTER

GROUP='入口·标牌'
NOTICE=('请各位家长不要于下午3点之前','进入教学区域接孩子，以免影响','教学活动。谢谢合作！',
        'Parents and Guardians Please Do Not','Enter the Learning Area until 3:00 PM')


@lru_cache(maxsize=1)
def typeset():
    return json.loads(Path(__file__).with_name('international_letters.json').read_text())


def inscription(g,f,key,u,d,z,w,h,finish):
    # Fixed line artwork, dimensionless units of 1/20000 of the support. Always read from outside.
    verts,faces=typeset()[key]
    sign=-f.sign if f.ns else f.sign
    pts=[f.xyz(u+sign*w*(x/20000-.5),d,z+h*y/20000) for x,y in verts]
    g.solid(pts,faces,finish)


def notice(g,f,m,u,d,z,width=.604):
    blue=mat('家长提示牌蓝底',(.016,.097,.329),.438,.063)
    h=width*.593
    f.box(g,u,d-.005,z,width,.009,h,blue)
    for side in (-1,1):
        f.box(g,u+side*(width*.5-.009),d+.0009,z,.005,.002,h-.022,m.band)
        f.box(g,u,d+.001,z+side*(h*.5-.008),width-.019,.002,.005,m.band)
    for line in NOTICE:
        inscription(g,f,line,u,d+.0014,z,width,h,m.cream)


def install(st,m):
    f=Face('W',ENTRY)
    g=Shape()
    notice(g,f,m,56.906,-.018,4.559)
    f.box(g,58.104,-.022,4.539,.059,.009,.081,m.band)
    for key in ('拉','PULL'):
        inscription(g,f,key,58.104,-.016,4.539,.059,.081,m.iron)
    obj=st.add(GROUP,'东门家长提示及拉字贴',g)
    obj['版面']='\n'.join(NOTICE)
    g=Shape()
    notice(g,Face('S',OUTER),m,-186.664,.197,DECK+.527)
    notice(g,Face('W',-170.76),m,91.927,.016,4.932,.565)
    notice(g,Face('W',-170.76),m,93.472,.024,1.674,.475)
    st.add(GROUP,'北梯护栏及侧墙提示牌',g,note='北侧同类蓝牌位置依影像，细字沿用东门可读版面。')
    g=Shape()
    book_band(g,Face('N',NORTH),m,-176.251,-172.307,.145,1.141,9)
    st.add(GROUP,'下层玻璃门书形横带',g)
