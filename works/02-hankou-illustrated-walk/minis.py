"""Small, outline-free illustrations for the Hankou pocket map. Each origin is at the pavement."""
from plate import *

MILK='#FFF4D9'
RICE='#FFF9EE'
SAND='#E5C695'
OCHRE='#D39B55'
GOLD='#F2AC39'
HONEY='#FFCB4E'
BRICK='#C35B3E'
CLAY='#DF8059'
RUST='#A3442D'
BERRY='#AA4841'
BROWN='#79503C'
WOOD='#976548'
COCOA='#5B4033'
GLASS='#405859'
SLATE='#3C6673'
INDIGO='#305274'
MOSS='#81996C'
LEAF='#5D9071'
JADE='#338473'
PINE='#266859'
MINT='#95B69A'
SHADOW='#81B9BC'
CLOUD='#F3FCF9'

def arch(x,y,w,h,col):
    return path(f'M{x} {y+h}v{-h+w/2}a{w/2} {w/2} 0 0 1 {w} 0v{h-w/2}Z',col)

def shade(x,y,w,h=4):
    return ellipse(x,y,w,h,SHADOW,extra='opacity=".66"')

def letters(x,y,label,w,col=GLASS,size=10):
    return text(x,y,label,size,'medium',col,'middle',.75,limit=w)

def tree(x=0,y=0,k=1,tone=LEAF):
    return place([ellipse(1,0,8,2,SHADOW),rect(-1.7,-15,3.4,15,WOOD,r=1),
        path('M-2 -9Q-17 -10 -11 -25Q-8 -37 -1 -37C9 -37 16 -19 10 -13Q5 -8 -2 -9',tone),
        path('M-8 -17Q-12 -26 -4 -34Q1 -38 6 -32Q-4 -32 -6 -18Z',MINT),
        line('M0 -4V-24M0 -15L-5 -20M0 -14L5 -19',PINE,1.4)],x,y,k)

def planter(x,y,k=1):
    return place([path('M-6 -9H6L4 0H-4Z',CLAY),rect(-7,-10,14,3,BRICK),
        ellipse(0,-14,8.2,6,LEAF),ellipse(-4,-16,5,4,MINT)],x,y,k)

def clock():
    b=[shade(3,1,74,5.2),
       path('M-63 -58L-48 -71L46 -71L65 -58Z',LEAF),
       rect(-60,-58,120,57,'#F7DAA6'),
       rect(-50,-49,100,29,'#C69A64'),
       rect(-59,-17,118,16,'#E2B880'),
       rect(-64,-60,128,6,MILK),
       rect(-61,-54,122,3,'#C29356'),
       rect(-62,-20,124,4,MILK)]
    for i in range(-4,5):
        x=i*11.9
        b +=[rect(x-3.6,-46,7.2,23,SLATE,r=.5),rect(x-3.8,-36,7.6,2,SAND),
             arch(x-3.1,-13,6.2,12,BROWN)]
    for i in range(10):
        x=-53.7+i*11.9
        b +=[rect(x-2.4,-51,4.8,31,MILK),rect(x-3.7,-51,7.4,4,RICE),
            rect(x-3.7,-23,7.4,4,RICE)]
    b+=[rect(-63,-2.8,126,4.3,OCHRE),rect(-12,-19,24,20,MILK),arch(-7,-16,14,17,COCOA),
        rect(-10,-70,20,13,SAND),rect(-21,-66,42,15,MILK),
        letters(0,-54,'江汉关',35,BROWN,10.5),
        rect(-23,-72,46,6,'#D1A066'),rect(-18,-112,36,40,MILK),
        rect(12,-112,6,40,SAND),rect(-19,-91,38,3,OCHRE)]
    for u in [-11,-3,5]:
        b.append(arch(u,-86,5.7,13,SLATE))
    b+=[dot(-1.2,-101.4,10.7,GLASS),dot(-1.2,-101.4,8.8,RICE),
        line('M-6 -105L-1 -101L3 -107',GLASS,1.95),
        rect(-21,-115,42,4.5,'#E7BB77'),path('M-19 -115L-11 -124L11 -124L19 -115Z',JADE),
        rect(-8.5,-127,17,4.5,MILK),rule(0,-127,0,-145,BROWN,1.65),
        path('M0 -145Q5 -149 16 -144V-135Q7 -140 0 -136Z','#E36042'),
        rect(-17,1,34,2.8,SAND),rect(-21,3.8,42,2,RICE),
        tree(-63,1,.9),tree(62,1,1.09,JADE)]
    return ''.join(b)

def emporium():
    b=[shade(0,1,50),rect(-40,-39,80,38,'#DCAD75'),rect(-28,-51,56,50,SAND),
      rect(-13,-61,26,60,'#F3CF99'),rect(-6,-68,12,13,OCHRE)]
    for x in (-33,-22,-10,2,14,26):
        b.append(rect(x,-35,7.3,9,SLATE,r=.8))
    for x in (-8,-1,6):
        b.append(rect(x,-55,3.8,15,SLATE,r=.5))
    b += [rect(-39,-15,78,15,GLASS),rect(-19,-14,4,14,MILK),rect(15,-14,4,14,MILK),
        rect(-45,-50,11,30,BERRY,r=1),letters(-39.5,-38,'百',9,RICE,8),letters(-39.5,-28,'货',9,RICE,8),
        path('M-45 -12L-40 -23H40L45 -12Z',MILK)]
    for i in range(0,11,2):
        b.append(path(f'M{-40+7.25*i} -23h7.3L{-37+8.14*i} -12h-8Z',R))
    return ''.join(b+[rect(-41,-1,82,2.4,BROWN),planter(38,1,.9)])

def baoyuan():
    b=[shade(0,0,45),rect(-43,-47,86,46,'#CE775A'),
        path('M-46 -46L-38 -54H37L46 -46Z',RUST),
        path('M-23 0V-54H-18C-10 -54 -17 -65 0 -65C17 -65 10 -54 18 -54H23V0Z','#EED29F'),
        rect(-15,-32,30,32,COCOA),path('M-14 0L-5 -11H4L14 0Z',SAND),
        path('M-15 0V-32L-6 -23V-10ZM15 0V-32L6 -23V-10Z',BROWN),
        rect(-19,-49,38,13,MILK),letters(0,-39,'保元里',35,BRICK,10.3)]
    for x in [-38,29]:
        b += [rect(x,-40,9,13,GLASS),rect(x,-20,9,20,COCOA),rect(x-1,-27,11,2.5,SAND)]
    b+=[ellipse(0,-27,4.9,4.1,R),dot(0,-18,2.8,CLAY),tree(43,0,.88)]
    return ''.join(b)

def xianan():
    b=[shade(0,0,70,5.1)]
    for x in [-60,21]:
        b+=[rect(x,-57,40,56,'#97AB94'),
            path(f'M{x-4} -56l24 -19 24 19Z','#5F8273'),
            path(f'M{x} -56l20 -15 20 15Z','#B8CAA6'),
            rect(x+16,-63,7,7,SLATE)]
        for u in (6,26):
            b+=[arch(x+u,-51,9,14,GLASS),rect(x+u,-27,9,24,'#6F7360')]
        b+=[rect(x,-34,40,3,'#E7D6AB')]
    b += [path('M-39 0V-57L0 -80L39 -57V0Z','#D8CEAB'),
         path('M-42 -55V-61L0 -86L42 -61V-55L0 -79Z','#607960'),
         dot(0,-22,26.5,'#F7E7BD'),dot(0,-22,21.8,'#5D5949'),
         path('M-15 -6L-5 -17H5L15 -6Q0 3 -15 -6Z','#ACAF96'),
         rect(-5,-26,10,10,MILK),path('M-8 -26L0 -32L8 -26Z',CLAY),
         rect(-20,-65,40,14,'#F5E6C6'),letters(0,-54,'咸安坊',36,'#59624B',10.5),
         tree(-58,0,1.2,LEAF),tree(60,0,.84,MOSS),planter(31,1,.77)]
    return ''.join(b)

def brick_corner():
    b=[shade(3,1,81,5.7)]
    for side in [-1,1]:
        face=('#CE6446' if side==1 else '#B5513B')
        u=[path('M11 -82L80 -61V-9L11 3Z',face),
            path('M10 -82L38 -85L81 -65L80 -60Z','#874939'),
            path('M10 -78L81 -58V-55L10 -73ZM11 -54L80 -42V-39L11 -50ZM11 -30L80 -27V-24L11 -26Z','#E4996E'),
            path('M10 -5L80 -14V-9L10 4Z','#824332')]
        for j,x in enumerate((20,34,47,59,69)):
            w = 8.2-.66*j
            for r in range(3):
                h=15-1.2*j
                y=-70+23.2*r+(x-11)*(.259-.142*r)
                u += [arch(x,y,w,h,'#593F37'),rect(x-.7,y+h,w+1.6,1.65,'#EBA379')]
        for x in [26,58]:
            y=-54+(x-12)*.181
            u +=[rect(x-7,y-4,15,5.6,'#663F39'),rect(x-8,y+1,17,1.6,'#F2AC79')]
        b.append(place(u,0,0,side,0,1))
    b+=[rect(-14,-80,28,82,'#DB7450'),
        path('M-17 -79Q-17 -94 -7 -99L0 -109L7 -99Q17 -94 17 -79Z','#365755'),
        path('M-7 -80Q-6 -98 0 -106Q7 -95 9 -80Z','#567975'),
        rect(-17,-81,34,5,'#ECB086'),rule(0,-105,0,-114,SLATE,2),dot(0,-116,2.35,SLATE)]
    for y in (-72,-49):
        b += [arch(-6,y,12,17,COCOA),rect(-.6,y+1,1.2,14,SAND),
              rect(-12,y+13,24,6,'#65453B'),rect(-14,y+18,28,3,'#F1A778')]
    b += [arch(-8,-22,16,24,COCOA),rect(-15,1,30,3,'#AF6550'),
          rect(-19,4,38,2.5,'#FFE8CB'),tree(78,-5,.91,JADE)]
    return ''.join(b)

def villa():
    b=[shade(0,1,46),rect(-44,-48,87,48,'#FFE6B7'),rect(-46,-51,92,4,WOOD),
       rect(10,-61,31,61,'#F4CD8E'),rect(8,-65,35,5,SAND)]
    for i in range(4):
        x=-40+i*12
        for y in [-43,-28,-13]: b.append(arch(x,y,7,11,'#7E6752'))
    for i in range(3): b.append(arch(14+i*8,-56,6,8,SLATE))
    for y in [-42,-28]:
        b += [arch(15,y,8,12,GLASS),arch(28,y,8,12,GLASS)]
    b += [rect(-44,-18,87,4,WOOD),rect(-44,-33,87,3,SAND),arch(17,-14,16,14,COCOA),
         tree(-42,0,.96,JADE),planter(39,0,.75)]
    return ''.join(b)

def street():
    return ''.join([shade(1,0,42),rect(-36,-42,59,42,MILK),path('M-41 -41L-17 -62H14L30 -41Z',CLAY),
        path('M-37 -42L-17 -59L3 -42V0H-37Z','#DD875F'),
        rect(-30,-36,9,13,GLASS),rect(-14,-36,9,13,GLASS),rect(-24,-17,12,17,BROWN),
        dot(-17,-46,3.4,MILK),rect(9,-38,10,16,SLATE),rect(7,-17,13,17,SLATE),
        rect(-32,-22,31,2,MILK),tree(30,0,1.56,LEAF),
        rect(-8,-13,4,13,WOOD),path('M-26 -14Q-12 -27 -7 -27Q3 -27 13 -14Z',RICE),
        path('M-14 -14L-7 -27L1 -14Z',GOLD),rect(-19,-9,24,2.5,WOOD)])

def cafe():
    b=[shade(0,1,45),rect(-38,-51,77,51,'#FAE6BD'),rect(-42,-54,84,6,'#99725C'),rect(-25,-60,55,7,'#BC8055')]
    for x in [-30,-14,2,18]:
        b +=[rect(x,-43,10,13,SLATE),rect(x-1,-31,12,2,BROWN)]
    b+=[rect(-32,-18,35,18,'#829999'),rect(9,-21,21,21,GLASS),
        path('M-43 -15L-36 -28H34L43 -15Z',MILK)]
    for i in range(0,9,2):
        b += [path(f'M{-36+7.8*i} -28h7.8L{-33+9.5*i} -15h-9.5Z',GOLD)]
    b+=[rect(31,-39,17,16,JADE,r=2),arch(34,-35,8,9,MILK),tree(-40,0,.95,LEAF),planter(36,0,.68)]
    return ''.join(b)

def gate():
    b=[shade(1,0,46),path('M-47 -47L-28 -62L-11 -48H10L24 -61L46 -47Z',RUST),
        rect(-44,-47,89,47,'#B69B79'),rect(-16,-44,32,43,COCOA),
        path('M-14 0L-4 -10H5L15 0Z',SAND)]
    for x in [-40,-29,21,32]: b.append(rect(x,-41,7,13,GLASS))
    b += [path('M-28 0V-29H-32V-34H-26V-41H26V-34H32V-29H28V0H19V-23H-19V0Z','#ECE1C7'),
       letters(0,-28,'坤厚里',41,'#A44734',11.5),ellipse(-14,-17,4.5,5.4,R),
       ellipse(14,-17,4.5,5.4,R),tree(42,0,1.15,JADE),planter(-36,0,.84)]
    return ''.join(b)

def ferry():
    b=[rule(-15,-52,-15,-72,SLATE,2.6),path('M-15 -73L-34 -68L-15 -63Z',R),
        rect(3,-69,13,24,'#DC7042',r=2),rect(3,-68,13,5,INDIGO),rect(3,-61,13,4,MILK),
        rect(-26,-52,62,19,RICE),rect(-44,-36,97,22,RICE),rect(-29,-55,67,4.2,SLATE),
        rect(-47,-38,103,4.1,JADE)]
    for x in range(-19,32,12): b.append(rect(x,-48,8,8,SLATE,r=1))
    for x in range(-38,50,13): b.append(rect(x,-30,9,9,SLATE,r=1))
    b += [path('M-63 -18Q-6 -15 65 -24L45 -2H-46Z',INDIGO),
        path('M-56 -10Q4 -7 56 -14L51 -9Q4 -3 -52 -6Z',CLAY),
        line('M-64 1q13 5 26 0t26 0t26 0t26 0t26 0M-30 9q12 4 24 0t24 0t24 0',CLOUD,3),
        dot(15,-77,4,CLOUD),dot(24,-84,5.4,CLOUD),ellipse(38,-90,8,5,CLOUD)]
    return ''.join(b)

# The tiny food drawings are neighbourhood motifs, not surveyed shop locations.
def noodles():
    a=[shade(1,18,18,3),rect(-10,13,20,6,INDIGO,r=2),
        path('M-25 -5Q-24 17 0 17Q23 17 25 -5Z',INDIGO),
        path('M-23 1Q0 8 23 1L21 5Q0 12 -21 5Z',MILK),
        ellipse(0,-5,25,8.5,RICE),ellipse(0,-6,21,7,OCHRE)]
    for j in range(6):
        a += [line(f'M{-15+j*5} -4q-5 -10 5 -11q9 1 1 11',HONEY,2.7)]
    a.extend([rule(7,-6,23,-29,BROWN,2.3),rule(4,-6,17,-30,BROWN,2.3)])
    for x,y in [(-9,-12),(-5,-6),(8,-9),(2,-12),(-13,-4)]:
        a.append(rect(x,y,4,3,JADE,r=.7))
    return ''.join(a)

def doupi():
    a=[shade(2,12,21,4),ellipse(0,2,25,15,MILK),ellipse(0,1,21,11,RICE)]
    for x,y,angle in [(-12,-3,-8),(0,-6,7),(11,-2,-5),(-5,4,8),(7,5,-1)]:
        a+=[place([rect(-7,-3,14,8,BROWN,r=1.2),rect(-7,-5,14,7,SAND,r=1.5),
           rect(-7,-7,14,7,GOLD,r=1.6),rect(-5,-6,4,2,HONEY),dot(2,-3.6,1.35,LEAF)],x,y,1,angle)]
    return ''.join(a)

def iced():
    return ''.join([shade(0,23,14,2.3),line('M-2 -3L3 -23L11 -28',R,3.2),
        path('M-15 -12H15L11 22H-11Z',RICE),path('M-13 -6H13L10 19H-10Z','#B9703B'),
        path('M-13 -6H13L12 4Q1 -1 -11 8Z','#E4BB85'),
        rect(-16,-14,32,5,MILK,r=2),rect(-10,-5,2,19,MILK),
        dot(1,8,5.35,JADE),path('M0 5L4 8L1 11L-2 9Z',MILK)])

def soda():
    return ''.join([shade(0,22,10,2.2),
        path('M-6 -19H6L5 -9Q10 -6 10 -2V19Q10 22 6 22H-6Q-10 22 -10 19V-2Q-10 -6 -5 -9Z','#598B71'),
        rect(-6.5,-22,13,5,BRICK,r=1.5),rect(-8,0,16,19,'#E48D35',r=2.5),
        rect(-10,3,20,12,MILK,r=1.5),dot(0,9,4.6,GOLD),
        rule(-4,-14,-4,-7,MINT,1.7),rule(-6,-4,-6,-.5,MINT,1.7)])

def cup():
    return ''.join([ellipse(1,6,22,12,SHADOW),ellipse(0,3,23,13,MILK),
        ellipse(-2,1,14,12,'#DDA673'),ellipse(13,0,7,4.5,'none',RICE,4),
        ellipse(-2,-3,15,12,RICE),ellipse(-2,-3,12,9,WOOD),
        path('M-2 2C-20 -6 -6 -13 -2 -7C3 -13 13 -6 -2 2Z',MILK)])

def subway():
    return dot(0,0,15.9,'#F6FAF6')+dot(0,0,13.5,JADE)+text(0,6.55,'M',18.5,'black',CLOUD,'middle')

def bird(x,y,k=1,a=0):
    return place(path('M-13 -4Q-5 -6 0 -1Q6 -7 13 -6Q4 -3 1 3H-1Q-6 -2 -13 -4Z',CLOUD),x,y,k,a)

def wave(x,y,k=1):
    return place(line('M-20 0q5 5 10 0q5 5 10 0q5 5 10 0q5 5 10 0',CLOUD,2.5),x,y,k)
