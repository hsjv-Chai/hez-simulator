"""Detailed scale references for the streetscape. No brands, plates or likenesses."""
from geo import *
def loft(frames,m,smooth=True,caps=True,flip=False):
    # Cross sections in x,z. Longitudinal axis +Y.
    for a,b in zip(frames,frames[1:]):strip(a,b,m,True,smooth,flip=not flip)
    if caps:face(frames[0],m);face(frames[-1][::-1],m)
def sedan(tone=0,suv=False):
    m='car%d'%tone
    lift=.128 if suv else 0.
    # Length sections: shoulder, bonnet, waistline, two bumpers and variable track.
    lines=[(-2.287,.501,.562),(-2.24,.701,.621),(-2.097,.836,.736),(-1.976,.871,.819),(-1.709,.895,.854),(-1.406,.911,.88),(-1.077,.907,.912),(-.638,.921,.886),(-.138,.928,.852),(.617,.911,.873),(1.128,.906,.885),(1.483,.916,.93),(1.826,.897,.884),(2.128,.851,.849),(2.232,.793,.816),(2.279,.686,.694),(2.291,.488,.63)]
    def section(y,w,h):
        h+=lift
        slope=.035 if abs(y)<2 else .061
        H=[(w*.781,.188),(w*.924,.249),(w*.966,.362),(w*.987,.562),(w,h-.139),(w*.963,h-.056),(w*.928,h-.026),(w*.646,h+.008)]
        # slight recess in the lower panels
        return [(x,y,z) for x,z in H]+[(0,y,h+.024)]+[(-x,y,z) for x,z in H[::-1]]
    loft([section(*row) for row in lines],m)
    box(0,0,.191,1.474,3.983,.132,'rubber')
    cabin=[]
    for y,w,h in [(-1.208,.797,.871),(-1.074,.797,.977),(-.541,.739,1.361),(-.381,.697,1.422),(-.179,.67,1.469),(.327,.669,1.492),(.797,.666,1.459),(1.036,.689,1.409),(1.577,.787,1.081),(1.774,.792,.948),(1.864,.748,.879)]:
        if suv and y>.9:
            h+=.47*(y-.91)
            y=y*.91+.344
        h+=lift*(1+.574*min(1,abs(h-.894)*1.87))
        base=.812+lift
        layer=[(.842,y,base),(.833,y,base+.128*(h-base)),(w,y,h-.081*(h-base)),(.876*w,y,h-.042*(h-base)),(0,y,h)]
        cabin.append(layer+[(-u,a,b) for u,a,b in layer[:-1][::-1]])
    loft(cabin,'carGlass')
    roof=[[(x,y,z+.019) for x,y,z in q[2:7]] for q in cabin[3:(9 if suv else 8)]]
    for a,b in zip(roof,roof[1:]):strip(a,b,m,smooth=True,flip=True)
    for i in [-1,1]:
        def pt(j):return cabin[j][2 if i>0 else -3]
        line([pt(j)for j in range(10)],.033,m,6)
        line([(x+i*.011,y,z-.044)for x,y,z in [pt(j)for j in range(1,9)]],.012,'steel',5)
        for j in [1,5,7,9]:
            x,y,z=pt(j)
            beam((.847*i,y+.061,.844+lift),(x,y,z-.019),.087 if j!=7 else .145,m if j in (7,9) else 'iron')
        line([(i*.864,y,.89+lift+max(0,y-.62)*.078) for y in [-1.091,0.,.533,1.47]],.019,'alu',6)
        for yy in (-.954,.227,1.038):line([(i*.896,yy,.209),(i*.926,yy,.521),(i*.913,yy,.751+lift),(i*.859,yy,.876+lift)],.0067,'gutter',5)
        beam((i*.759,-.736,1.021+lift),(i*.981,-.771,1.028+lift),.067,'iron')
        ball(i*.966,-.761,1.044+lift,(.141,.102,.071),m,10,5)
        ball(i*.966,-.707,1.04+lift,(.113,.059,.052),'steel',9,5)
        for y in [-.121,.849]:ball(i*.917,y,.764+lift,(.032,.105,.022),'alu',6,4)
        for y in [-1.423,1.461]:
            for r,x1,x2,mt in [(.384,.787,.926,'rubber'),(.345,.883,.956,'rubber'),(.243,.954,.96,'alu'),(.204,.961,.966,'gutter'),(.051,.966,.977,'steel')]:
                rod((i*x1,y,.347),(i*x2,y,.347),r,mt,18,caps=True)
            for u,v in ringpts(y,.347,.208,6):
                beam((i*.97,y,.347),(i*.971,u,v),.041,'alu',.028)
            line([(i*.933,y+.385*cos(a),.345+.386*sin(a))for a in span(0,pi,14)],.033,m,6)
        # Split headlamp housings and slim red taillights.
        for y0,dh,mat in [(-2.227,.033,'lamp'),(-2.227,-.042,'steel'),(2.246,.041,'scarlet'),(2.245,-.037,'scarlet')]:
            dy=1 if y0<0 else -1
            line([(i*.302,y0-.048*dy,.576+dh+lift),(i*.619,y0-.043*dy,.578+dh+lift),(i*.757,y0+.027*dy,.627+dh+lift),(i*.827,y0+.153*dy,.684+dh+lift)],.046,mat,6)
        if suv:line([(i*.528,y,z+.061+lift*1.441) for y,z in [(-.271,1.412),(-.12,1.49),(.895,1.479),(1.414,1.369)]],.029,'alu',7)
    box(0,-2.292,.446+.7*lift,.727,.041,.209,'rubber')
    for j in range(3):box(0,-2.316,.415+j*.054+.7*lift,.75,.014,.011,'steel')
    box(0,2.299,.466+.59*lift,.596,.019,.224,'gutter')
    box(0,2.315,.666+.56*lift,.911,.023,.028,'alu')
    for y in [-2.339,2.321]:box(0,y,.477+.59*lift,.454,.023,.129,'bluePanel')

def figure(j):
    """Non-identifying, stationary architectural scale figures in generic sportswear."""
    R=random.Random(j*17763+19)
    shirt=['shirtWhite','shirtWhite','shirtBlue','shirtWhite','shirtWhite','shirtGray','shirtBlue','shirtWhite','shirtGray','shirtWhite'][j]
    pants=R.choice(['navy','navy','navy','slate','slate'])
    skin=R.choice(['skin','skinB'])
    footwear=R.choice(['shirtWhite','shirtWhite','recess','shoe'])
    still=j in (4,5,7)
    stride=R.uniform(.197,.341) if not still else R.uniform(-.048,.062)
    def form(arr,m,n=12):
        rows=[]
        for x,y,z,rx,ry in arr:rows.append([(u,v,z)for u,v in ringpts(x,y,(rx,ry),n)])
        for low,high in zip(rows,rows[1:]):strip(low,high,m,True,True)
        face(rows[-1],m);face(rows[0][::-1],m)
    for i in (-1,1):
        a0=(i*.084,0,.867)
        knee=(i*.089,i*stride*.427-.063,.472+.012*i)
        heel=(i*(.098 if not still else .128),i*stride,.116 if i==-1 or still else .168)
        # The two legs bear weight through the hip and ankle. Loose tapered trousers hide the knees.
        rod(a0,knee,.101,pants,9,.069)
        ball(*knee,(.071,.077,.073),pants,9,5)
        rod(knee,heel,.073,pants,9,.058,True)
        x,y,z=heel
        rod((x,y,.07),heel,.041,'shirtWhite',7)
        ball(x,y-.053,.067+(z-.112)*.491,(.057,.128,.061),footwear,10,5)
        ball(x,y-.065,.026+(z-.112)*.316,(.059,.126,.022),'shirtWhite',10,4)
        if i==1 and not still:ball(x,y-.129,.044,(.051,.066,.039),footwear,7,4)
        shoulder=(.19*i,-.017,1.354)
        elbow=(.239*i,-i*stride*.31+.046,1.111)
        hand=(.221*i,-i*stride*.671-.046,.875 if not still else .868)
        if i<0 and j%3==2:hand=(-.13,-.216,1.021)
        rod(shoulder,elbow,.071,shirt,9,.061,True)
        ball(*shoulder,.073,shirt,9,5)
        rod(elbow,hand,.047,skin,7,.029)
        ball(*elbow,.047,skin,7,5)
        ball(*hand,(.043,.032,.072),skin,9,5)
        if j%3==2:rod((i*.182,-.072,1.378),(i*.248,-i*stride*.31-.013,1.117),.011,'navy',5)
    form([(0,.012,.812,.148,.101),(0,0,.913,.169,.129),(0,0,1.087,.137,.114)],pants)
    form([(0,0,.961,.182,.134),(0,.004,1.071,.168,.127),(0,-.009,1.251,.184,.126),(0,-.021,1.34,.211,.113),(0,-.018,1.397,.173,.096),(0,-.034,1.445,.073,.067)],shirt)
    tube(0,-.041,1.386,1.531,.06,skin,10)
    tube(0,-.027,1.416,1.45,.079,'navy',11)
    with local(0,-.047,0,R.uniform(-.321,.31)):
        form([(0,-.037,1.483,.041,.056),(0,-.022,1.518,.071,.082),(0,-.009,1.577,.082,.095),(0,0,1.639,.082,.096),(0,0,1.683,.058,.061)],skin)
        ball(0,.008,1.641,(.097,.111,.088),'hair',11,7)
        ball(0,.068,1.583,(.077,.059,.093),'hair',9,5)
        if j in [2,4,6,8]:
            ball(0,.128,1.598,(.052,.06,.062),'hair',8,4)
            rod((0,.147,1.601),(0,.174,1.414),.037,'hair',8,.026)
    if j%3!=0:
        bag=R.choice(['navy','shoe','slate','rail'])
        for i in [-1,1]:
            line([(i*.09,.121,1.214),(i*.121,.071,1.39),(i*.104,-.071,1.41),(i*.154,-.113,1.182),(i*.174,.095,1.052)],.019,bag,6)
        form([(0,.137,.998,.118,.056),(0,.166,1.035,.151,.089),(0,.17,1.262,.143,.098),(0,.146,1.33,.107,.074)],bag,9)
        ball(0,.229,1.112,(.119,.062,.094),bag,9,6)
        box(0,.27,1.207,.063,.012,.031,'shirtWhite')
def people():
    group('14 比例人物 · 可选/门前与教学区')
    def person(x,y,z,ang,stand=False):
        j=rng.choice([4,5,7]) if stand else rng.choice([0,1,2,3,6,8,9])
        instance(asset('比例人 · '+str(j),lambda:figure(j)),'比例人',x,y,z,ang,rng.uniform(.867,.997))
    # Sparse groups. They act as scale cues rather than portraits from the original clips.
    for x,y,a,s in [(-7.854,29.312,.79,False),(-7.182,29.826,.844,False),(-6.925,30.994,.791,False),
                     (14.236,35.256,-1.418,False),(18.739,44.731,2.534,False),(29.744,42.698,2.87,True),
                     (21.862,61.304,2.677,True),(21.512,62.61,.295,True),(21.041,61.621,1.953,True),
                     (27.158,58.012,.561,False),(27.994,57.481,.49,False),(-5.37,58.653,-1.281,False),
                     (-6.272,57.813,-1.253,False),(-17.992,49.546,1.324,False),(-23.132,36.33,1.589,False),
                     (-23.185,35.311,1.726,False),(-3.237,24.243,.096,False),(9.111,23.088,3.024,False)]:
        person(x,y,.077,a,s)
    for x,y,z,ang in [(-35.121,56.18,1.321,1.173),(-34.463,56.975,1.316,1.166),(-55.367,62.682,1.708,2.376),(-56.167,62.964,1.69,2.351),
                      (23.19,133.264,.18,1.61),(38.721,71.717,.061,.611),(51.923,91.372,.013,.147),(52.882,92.772,.013,.123),
                      (50.971,117.851,.018,3.11),(-9.117,181.092,.015,-1.557),(-8.267,180.332,.015,-1.626),(84.372,169.131,.021,1.71),
                      (-132.713,98.716,.012,3.014),(-133.678,99.783,.012,3.096),(-123.284,104.592,.073,1.67),(31.26,134.449,.166,1.462)]:
        person(x,y,z,ang)
    group('14 比例人物 · 可选/运动场与步道')
    for x,y in [(198.991,81.253),(200.357,82.19),(202.792,129.841),(200.137,141.632),(203.788,144.918),(119.357,120.641),(122.13,96.371),(120.198,99.731)]:
        person(x,y,.115,0 if x<160 else pi)
    for x,y in [(158.521,117.97),(161.075,111.714),(175.212,75.72),(175.353,78.474),(145.881,93.413),(226.861,32.2),(214.994,46.137)]:
        person(x,y,.156,rng.uniform(0,TAU))
    for x in [151.618,152.361,164.763,165.76,133.518,138.419]:
        person(x,198.243+rng.random()*.694,.018,pi/2)
def build():people()
