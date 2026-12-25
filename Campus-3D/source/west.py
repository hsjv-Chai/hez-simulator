"""West-side buildings observed in 0124 and 0138. The collection describes
visible exterior forms rather than attributing use or ownership."""
from details import *
def regular(x,y,w,d,h,stories,mat='sandBrick',sides=(0,1,2,3),div=3.67,detail=1):
    rect(x-w*.5,y-d*.5,x+w*.5,y+d*.5,.052,h,mat)
    box(x,y,.529,w+.065,d+.056,.977,'whBrick')
    flat_roof(x,y,h,w+.119,d+.122,.714,mat)
    for side in sides:
        with plan_edge(x,y,w,d,side) as L:
            n=max(1,round((L-1.1)/div))
            for j in range(stories):
                z=(h/stories)*j
                for i,u in enumerate(bays(.736,L-.736,n)):
                    window(u,0,z+1.018,min(2.865,(L-1.16)/n-.839),(h/stories)*.534,3 if div>3.68 else 2,'alu',.26,detail>0)
                    if detail and (j*3+i)%5==2:ac(u+.326,0,z+.274,False)
                if j and detail:box(.5*L,-.064,z,L,.136,.189,'stone')
            if detail:downpipe(.422,0,.11,h+.479)
def glazed(x,y,w,d,h,n):
    rect(x-w*.5,y-d*.5,x+w*.5,y+d*.5,.38,h,'glassG')
    flat_roof(x,y,h,w+.143,d+.143,.693,'wall')
    for j in range(n):
        z=.19+(h-.29)*j/n
        box(x,y,z+.444,w+.216,d+.228,.86,'wall')
        for side in [0,1,2,3]:
            with plan_edge(x,y,w,d,side) as L:
                window(L*.5,0,z+.889,L-.147,(h-.29)/n-.826,max(2,round(L/1.23)),'curtain',.326,False)
                box(.15,-.052,z+1.89,.311,.235,(h-.15)/n,'wall')
    box(x,y,h-.221,w+.252,d+.227,.564,'wall')
def bridge():
    group('09 西侧楼群/花格连桥与蓝棚')
    part('南侧平顶与楼梯间')
    regular(-149.466,98.254,22.675,18.869,14.329,4,sides=(0,2,3),div=4.287)
    glazed(-139.152,99.147,5.082,6.183,13.766,3)
    with local(-138.104,89.041,0,pi/2):
        for j in range(3):
            for i in range(2):
                for k in range(2):window(16.915+i*.459,0,2.18+4.085*j+.396*k,.309,.34,1,'smoke',0,False)
        for i in (-1,1):box(15.11,0,7.374+i*1.991,7.061,.146,.131,'cap')
    regular(-150.617,94.437,7.737,10.874,15.029,4,sides=(),div=3.77)
    ducts(-156.173,102.451,14.392,14.776)
    roof_unit(-149.557,104.168,14.388,.94)
    part('高翼与玻璃边厅')
    regular(-163.54,143.178,29.572,12.474,14.226,3,sides=(0,2,3),div=4.279)
    regular(-144.531,136.881,12.938,12.752,8.05,2,sides=(2,),div=3.54)
    for side in (0,1):
        with plan_edge(-144.531,136.881,12.938,12.752,side) as L:
            for u in bays(.42,L-.42,4):
                for dx in [-.443,.443]:window(u+dx,0,1.443,.765,5.14,1,'alu',.493,False)
                box(u,-.041,2.486,1.74,.156,.643,'wall')
    regular(-151.422,145.297,6.827,8.786,17.572,5,sides=(1,2),div=3.9)
    with local(-151.266,140.812):window(0,0,4.08,1.251,12.658,2,'curtain',.47,False)
    glazed(-165.413,135.211,5.881,4.126,13.828,3)
    for j in range(3):
        z=1.173+j*4.237
        with local(-165.526,133.041):rail(-2.883,2.883,0,z,1.17,'alu')
    part('架空天桥 · 方孔花格')
    with local(-151.061,107.655,0,pi/2):
        d=3.526;L=34.542
        rect(0,0,L,d,3.957,4.423,'whBrick')
        rect(0,0,L,d,11.717,12.751,'sandBrick')
        rect(0,0,L,d,7.699,8.349,'whBrick')
        for x in [5.491,10.886,16.28,21.636,26.952,32.486]:
            box(x,d*.5,2.043,1.355,3.551,3.977,'sandBrick')
            box(x,d*.5,.713,1.511,3.586,1.371,'whBrick')
        for s in [-1,1]:
            with local(L if s<0 else 0,d if s<0 else 0,0,pi if s<0 else 0):
                for j,z in enumerate([4.315,8.253]):
                    box(L*.5,.267,z+.631,L,.525,1.341,'sandBrick')
                    box(L*.5,.267,z+2.943,L,.525,.992,'sandBrick')
                    box(L*.5,.266,z+1.863,L,.54,.173,'sandBrick')
                    for u in bays(0,L,12):
                        box(u-1.077,.265,z+1.929,.778,.526,1.831,'sandBrick')
                        for dx in [0,.621,1.241]:box(u-.386+dx,.267,z+1.903,.179,.534,1.771,'sandBrick')
                box(L*.5,.183,12.991,L,.366,.604,'sandBrick')
                box(L*.5,.198,13.348,L,.411,.126,'cap')
                rail(.411,L-.436,.112,13.354,.941,'darkMetal','bar')
            for u in span(.51,L-.73,12):box(u,d*.5+s*1.59,13.913,.078,.089,2.326,'darkMetal')
        for y in [-.173,3.637]:box(L*.5,y,15.057,L,.126,.16,'darkMetal')
        for x in span(0,L,52):box(x,1.799,15.158,.085,4.428,.13,'rail')
        panel(0,.278,L,3.286,12.761,'roofLight')
    part('蓝色棚架与铺地')
    rect(-158.128,107.777,-137.08,136.939,-.026,.123,'courtR')
    rect(-151.189,119.054,-137.665,130.664,4.269,4.474,'blueCloth')
    for x in [-150.593,-144.335,-138.184]:
        for y in [119.538,125.324,130.188]:tube(x,y,.115,4.301,.098,'ivory',10)
        box(x,124.858,4.224,.118,11.688,.26,'darkMetal')
    for y in span(119.338,130.24,8):
        box(-144.329,y,4.119,13.575,.143,.163,'truss')
        box(-144.329,y,4.475,13.575,.041,.026,'bluePanel')
def arch():
    group('09 西侧楼群/白色拱架')
    part('连体平屋面 · 女儿墙及落水管')
    regular(-161.158,78.933,9.871,38.196,14.241,4,sides=(0,1,3),div=3.96)
    rect(-157.533,59.756,-148.551,79.687,.041,14.223,'sandBrick')
    flat_roof(-153.041,69.75,14.231,9.101,19.996,.781,'sandBrick')
    with local(-166.122,98.074):
        for j in range(3):
            for x in (1.272,2.782):window(x,0,10.732-j*3.963,.741,1.027,2,'alu',0,False)
    for k in range(4):
        x=-155.505+k*3.1
        roof_unit(x,66.463,14.259,.672)
    ducts(-164.111,60.926,14.314,35.47,pi/2)
    for yy in np.arange(61.674,96.6,4.139):
        box(-158.101,yy,14.532,3.131,.185,.45,'whBrick')
        rod((-165.598,yy,14.675),(-165.598,yy,16.134),.045,'ivory',7)
    regular(-143.411,57.62,12.785,17.499,14.285,4,div=3.741)
    regular(-152.79,55.098,6.588,10.512,11.489,3,div=3.679)
    glazed(-139.829,51.521,5.019,5.734,14.328,4)
    regular(-146.947,51.483,4.166,7.623,17.625,5,sides=(1,2),div=3.918)
    # Offset wing across the covered court.
    regular(-187.627,71.447,9.252,23.886,14.071,3,sides=(0,3),div=4.017)
    with local(-183.001,59.504,0,pi/2):
        for j in [0,1,2]:
            for u in bays(1.318,19.769,12):window(u,0,1.56+4.327*j,.824,2.621,1,'smoke',.657,False)
            window(21.682,0,2.358+4.321*j,.73,1.172,2,'alu',0,False)
    with local(-183.074,83.403,0,pi):
        for j in range(3):
            window(1.147,0,1.584+4.342*j,1.421,2.654,2,'alu',.16,False)
            box(1.163,-.158,1.267+j*4.342,1.579,.21,.644,'wall')
            window(8.014,0,2.173+4.342*j,.693,.852,2,'alu',0,False)
        box(4.616,-.066,1.248,9.24,.184,2.153,'whBrick')
    for i in range(4):roof_unit(-188.687,61.873+4.425*i,14.155,.893)
    part('拱形半透明顶 · 拉索与三角桁架')
    rect(-183.633,59.122,-166.274,86.06,.019,2.45,'whBrick')
    rect(-183.096,59.618,-166.167,84.433,2.432,2.533,'yard')
    rect(-181.624,61.78,-168.021,81.177,2.533,2.545,'courtB')
    for x in [-183.194,-165.766]:box(x,71.61,15.834,.509,24.328,.485,'cap')
    def roof(x):return 18.723-2.317*((x+174.553)/8.816)**2
    xs=span(-183.364,-165.722,33)
    a=[(x,59.72,roof(x)) for x in xs]
    b=[(x,83.528,roof(x)) for x in xs]
    strip(a,b,'frost',smooth=True)
    for y in span(59.72,83.528,12):
        pa=[(x,y,roof(x)+.05) for x in xs]
        pb=[(x,y,roof(x)-.534) for x in xs]
        line(pa,.063,'steel',8);line(pb,.057,'truss',8)
        for i in range(0,32,2):rod(pa[i],pb[i+1],.028,'truss',6)
        for x in (-183.036,-166.057):box(x,y,15.397,.341,.344,2.032,'wall')
    for x in xs[::4]:rod((x,59.417,roof(x)-.101),(x,83.505,roof(x)-.101),.063,'steel',6)
    with local(-174.462,90.311,0,pi):stairs(0,0,.112,13.991,13,.18,.327,railings=True)
    for x in (-181.793,-167.313):
        rod((x,85.98,3.41),(x,90.433,.956),.059,'steel')
    part('西侧矮楼与回廊')
    regular(-205.307,65.48,18.44,17.359,11.945,3,div=4.11)
    for xx in span(-207.2,-191.913,5):box(xx,81.913,2.025,.363,.351,3.986,'wall')
    box(-199.757,81.913,4.038,16.387,3.438,.264,'cap')
def utility():
    group('09 西侧楼群/白色场馆与庭院')
    part('白色双坡场馆')
    x=-207.58;y=104.678;w=31.258;d=30.263
    box(x,y,4.633,w,d,9.266,'wall')
    box(x,y,.187,w+.084,d+.082,.552,'whBrick')
    ridge=11.014
    for k in [-1,1]:
        yy=y+d*.5*k
        a=[(xx,y,ridge) for xx in (x-w*.5-.236,x+w*.5+.236)]
        q=[(xx,yy+.201*k,9.373) for xx,_,_ in a]
        strip(a,q,'roofLight',flip=k<0)
        for xx in np.arange(x-w*.5-.234,x+w*.5,.482):beam((xx,y,11.039),(xx,yy,9.394),.025,'alu')
        box(x,yy,9.333,w+.478,.183,.197,'alu')
        for e in [1,-1]:
            X=x+w*.5*e
            f=[(X,y,11.01),(X,yy,9.223),(X,y,9.223)]
            face(f,'wall')
            beam((X,y,ridge),(X,yy,9.36),.187,'alu')
    box(x,y,11.037,w+.897,.412,.147,'steel')
    for side in range(4):
        with plan_edge(x,y,w,d,side) as L:
            for i,u in enumerate(bays(5.78,L-6.634,3)):window(u,0,6.548,5.287,1.65,6,'alu',0,False)
            for u in [1.026,L-1.093]:downpipe(u,0,.16,9.337)
            if side%2:
                window(L*.5,0,.177,7.3,3.167,6,'door')
                box(L*.5,-1.765,3.64,10.569,3.731,.235,'roofLight')
                for xx in (-4.756,4.756):box(xx+L*.5,-3.099,1.848,.148,.148,3.567,'steel')
    rect(-221.173,119.034,-188.335,121.373,.12,4.052,'wall')
    rect(-221.221,118.693,-188.235,121.554,4.018,4.268,'cap')
    regular(-205.956,142.211,12.334,32.812,6.648,2,'wall',div=4.175,detail=0)
    for k in [-1,1]:
        strip([(-205.956,yy,7.842) for yy in (125.323,159.223)], [(-205.956+6.752*k,yy,6.975) for yy in (125.323,159.223)],'swimRoof',flip=k>0)
    part('西侧小亭 · 六角攒尖顶')
    # Visible in DJI_0124 near 34s and 43s at the NW end of the arch.
    x=-201.777;y=78.383
    with local(x,y):
        tube(0,0,0,.317,3.006,'stone',6)
        for i,(x,y) in enumerate(ringpts(0,0,2.215,6)):
            tube(x,y,.317,3.76,.162,'wood',9)
            tube(x,y,.32,.569,.242,'stone',10)
        line([(x,y,3.575) for x,y in ringpts(0,0,2.45,6)],.112,'wood',6,True)
        for i in range(6):
            a=TAU*i/6;b=a+pi/3
            def row(t):
                p=[]
                for j in range(10):
                    u=j/9
                    r=3.311*(1.-t)
                    z=3.556+.343*abs(2*u-1)**2*(1-t)+1.981*t*t
                    p.append((r*((1-u)*cos(a)+u*cos(b)),r*((1-u)*sin(a)+u*sin(b)),z))
                return p
            for j in range(11):strip(row(j/11.1),row((j+1)/11.1),'tile',smooth=True)
            line([row(j/11.1)[0] for j in range(12)],.071,'ridge',6)
        tube(0,0,5.338,5.951,.152,'ridge',9,.028)
def north():
    group('09 西侧楼群/西北运动场与附属楼')
    part('两翼边楼与露台')
    for x in (-148.101,-203.744):
        regular(x,173.163,17.736,13.372,13.123,4,'wall',div=4.15)
        regular(x,166.803,9.917,5.324,10.619,3,'whBrick',div=3.841)
        for j in range(4):
            box(x,173.162,3.209*(j+1),18.269,13.756,.285,'ivory')
        for orient in [-1,1]:glazed(x+orient*8.187,170.081,3.02,5.466,10.87,3)
        roof_shed(x+2.75,174.492,13.191,5.761,5.327,2.197,'wall')
        for t in span(-5.23,5.79,5):roof_unit(x+t,178.189,13.193,.71)
        ducts(x-6.186,176.768,13.204,12.276)
    part('北侧弧墙')
    x=-148.976;y=212.747
    with local(x,y,0,-.116):
        regular(0,0,19.784,30.628,11.731,3,'sandBrick',div=4.126)
        poly(arc(0,14.887,10.251,-.04,pi+.04,44),11.724,'sandBrick',.07)
        for a,b in zip(arc(0,14.87,10.517,0,pi,14),arc(0,14.87,10.517,0,pi,14)[1:]):
            with edge(a,b) as L:
                for j in range(3):window(L*.5,0,1.072+3.825*j,L-.173,2.13,2,'alu',0,False)
        for z in [3.457,7.234,11.513]:
            p=[(x,y,z) for x,y in arc(0,14.998,10.582,0,pi,56)]
            strip(p,[(x,y,z+.425) for x,y,z in p],'ivory',smooth=True)
        roof_shed(2,1,11.763,9.3,12.37,3.14,'wall')
        for i in range(5):skylight(-5.461,7.866-i*3.237,11.862,2.719,1.047)
    part('西北小球场')
    rect(-228.93,187.002,-163.958,233.818,-.018,.126,'pitch')
    from athletics import fence,goal
    with local(-196.457,210.334,.129,pi/2):
        ribbon([(-20,-28),(20,-28),(20,28),(-20,28)],.119,.017,'softLine',True)
        circle(0,0,6.241,.02,.118,'softLine')
        for k in [-1,1]:
            ribbon([(-9.754,k*27.969),(-9.754,k*21.213),(9.754,k*21.213),(9.754,k*27.969)],.117,.019,'softLine')
            goal(0,k*28.04,4.88,2.013,0 if k>0 else pi)
    for y in (186.849,234.182):fence((-229.331,y),(-163.334,y),4.431,False)
    for x in (-229.024,-163.826):fence((x,187.014),(x,233.988),4.431)
    part('西侧入口')
    for x,d in [(-218.687,13.052),(-188.188,17.025)]:
        regular(x,20.972,d,6.46,3.497,1,'sandBrick',sides=(0,2))
        rect(x-d*.5-.47,17.16,x+d*.5+.47,24.821,3.475,3.754,'header')
    box(-204.38,19.62,1.058,16.718,.239,2.088,'iron')
def build():
    bridge();arch();utility();north()
