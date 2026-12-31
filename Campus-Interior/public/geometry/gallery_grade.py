# SPDX-License-Identifier: GPL-3.0-or-later
"""Southern lawn of the classroom stairs in scene 31, in gallery_drive.land."""


def bed():
    """Replace only the tongue below the transverse curb, before grass scatter.

    The first four columns and two rows at the road keep the old grade at
    the lamps and trees. Follow the lower tread on the classroom side,
    burying the soil edge just inside the skirt. Heights below the distant
    window sill are interpolated, not surveyed elevations.
    """
    # Design coordinates of lower lip before gallery_nosing.bend, east edge.
    # Between visible stone joints linear chords suffice over these distances.
    from gallery_nosing import ease
    rows = []
    for y,west,east,step in (
            (89.28,-.096,-.096,-44.542),
            (90.63,-.096,.237,-44.293),
            (92.41,-.096,.353,-43.975),
            (94.06,-.096,.350,-43.728),
            (95.76,-.096,.338,-43.522),
            (96.55,-.097,.326,-43.444),
            (97.76, .139,.320,-43.345),
            (99.41, .244,.308,-43.230),
            (100.80,.253,.298,-43.146),
            (102.39,.264,.274,-43.073),
            (102.886,.265,.265,-43.055),
            (103.055,.205,.205,-43.051)):
        x = step+ease(y)
        # Preserve the existing root plate west of the lamp at x=-46.2.
        t = min(1.,max(0.,(96.55-y)/1.7))
        # Taper the outer tip of the detailed turf into the older lawn.
        left = -52.34+5.85*t
        fixed = (-46.31,-45.91)
        mid = min(-45.23,x-.46)
        skew = .15*max(0.,(y-99.41)/3.64)
        row = [(left,y,-.09)]
        for i,target in ((-50.34,-46.47),(-48.46,-46.42)):
            row.append((i+t*(target-i),y,west))
        row.extend((u,y,west) for u in fixed)
        for u,z in ((mid,.47*east+.53*west),
                    ((x+mid)*.5,.82*east+.18*west),(x+.098,east),(x+.205,-.09)):
            row.append((u,y+skew*max(0.,u+45.659),z))
        rows.append(row)
    return rows
