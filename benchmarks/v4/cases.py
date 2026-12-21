"""Synthetic contracts. Last three fields are evaluator-only: first bad line, reference, observed."""
# Title | specification | inputs | probe A | probe B | line 1 | line 2 | fault | reference | observed
DATA = """
Pad width|Compute signed e=M/N. Return effective width B minus twice the magnitude of M/N in m.|B M N|3 100 500|3 -100 500|e=M/N|out=B-2*e|2|2.6 2.6|2.6 3.4
Pad pressure|Reduce both sides by twice their respective positive offsets ex and ey. Return N divided by reduced area in kPa.|B L ex ey N|3 4 0.25 0 1000|3 4 0.25 0.4 1000|area=(B-2*ex)*(L-ey)|out=N/area|1|100 125|100 111.1111111111
Base moment|Return signed base eccentricity (M plus horizontal load H times height h) divided by N in m.|M H h N|60 20 2 500|-60 20 2 500|base=H*h+M|out=base/N|0|0.2 -0.04|0.2 -0.04
Sliding|Return utilisation abs(H) divided by (N-U)*mu. U is uplift in kN.|H N U mu|100 500 0 0.5|100 500 100 0.5|normal=N+U|out=abs(H)/(mu*normal)|1|0.4 0.5|0.4 0.3333333333
Pressure envelope|Return maximum edge pressure N/A plus abs(M)/W in kPa.|N A M W|900 6 80 4|900 6 -80 4|mean=N/A|out=mean+M/W|2|170 170|170 130
Steel strength|Return yield strength f divided by material factor gm in MPa. ga applies only to actions.|f gm ga|500 1.15 1.15|500 1.15 1.5|factor=ga|out=f/factor|1|434.782608696 434.782608696|434.782608696 333.333333333
Bar area|Return total circular area of n bars with diameter d in mm2. pi is available.|n d|4 16|5 20|radius=d/2|out=pi*n*radius**2|0|804.247719319 1570.796326795|804.247719319 1570.796326795
Effective depth|Return depth from compression face to bar centre in mm. Cover c is to the outside of link t.|h c t d|500 40 10 20|300 30 8 16|axis=c+t+d|out=h-axis|1|440 254|430 246
Shear stress|Return V in kN divided by perimeter u and depth d in mm. Output N/mm2.|V u d|400 4000 200|150 2500 150|force=V*1000|out=force/(u*d)/1000|2|0.5 0.4|0.0005 0.0004
Lever limit|Take smaller of z and 0.95*d in mm. Return T in kN times that arm in metres, in kNm.|T z d|200 400 500|200 490 500|arm=min(z,0.95*d)|out=arm*T/1000|0|80 95|80 95
Left support|For span L with point load P at x from left return left reaction in kN, by moment equilibrium about right support.|L P x|6 90 3|6 90 2|arm=x|out=P*arm/L|1|45 60|45 30
Beam deflection|Return 5*w*L**4/(384*EI) in m for full span UDL. Inputs kN/m, m and kNm2.|w L EI|10 4 10000|10 8 10000|num=5*w*L**3|out=num/(384*EI)|1|0.003333333333 0.053333333333|0.000833333333 0.006666666667
Winkler spring|Convert subgrade modulus k in kN/m3 to nodal stiffness using tributary area dx*dy. Return force for settlement s in mm, in kN.|k dx dy s|20000 1 1 5|20000 0.5 0.25 4|K=k*dy*dx|out=K*s*0.001|0|100 10|100 10
Patch load|Compute clipped length first. Return resultant in kN for uniform pressure q on the overlap of [a,b] and [0,L] times transverse width w. Both probes overlap.|q a b L w|10 1 3 4 2|10 -1 5 4 2|length=min(b,L)-a|out=q*length*w|1|40 80|40 100
Signed envelope|Select the larger magnitude of the two moments and retain its sign in kNm. No ties.|m1 m2|-30 40|-55 40|peak=max((m1,m2),key=abs)|out=abs(peak)|2|40 -55|40 55
Leading action|Compute variable as governing unfactored variable combination. Return maximum of the two choices of leading Q. Factor G by 1.35 and both Q by 1.5 with psi only on the accompanying Q, in kN.|G q1 q2 psi|100 60 20 0.5|100 20 60 0.5|variable=q1+psi*q2|out=1.35*G+1.5*variable|1|240 240|240 210
Concurrent forces|Choose the row with larger absolute moment. Return its simultaneous signed axial load in kN.|m1 n1 m2 n2|20 60 30 90|-40 50 30 90|first=abs(m1)>abs(m2)|out=n1 if first else n2|0|90 50|90 50
Member utilisation|Compute capacity in N. Return compressive demand N divided by chi*A*fy/gamma. N in kN, A in mm2 and fy in MPa.|N chi A fy gamma|600 1 4000 300 1|600 0.8 4000 300 1.1|capacity=chi*A*fy*gamma|out=N*1000/capacity|1|0.5 0.6875|0.5 0.56818181818
Slab threshold|Return 1 if unrounded demand D exceeds capacity R, otherwise 0.|D R|100 100|100.04 100|ratio=D/R|out=int(round(ratio,2)>1)|2|0 1|0 0
Reported margin|Return unused capacity as percentage of capacity, allowing negative margin.|R D|200 150|200 220|used=D/R|out=100*(1-used)|0|25 -10|25 -10
Bar count|Include both endpoints of centreline run L with equal intervals no larger than s. Return smallest bar count. ceil is available.|L s|1000 200|1001 200|spaces=int(L/s)|out=spaces+1|1|6 7|6 6
Layer spacing|Return second layer centre above bottom in mm. Cover c to first bar surface, diameters d1 and d2, clear gap g.|c d1 d2 g|40 20 20 25|40 20 16 25|first=c+d1/2|out=first+d1+g|2|95 93|95 95
Local coordinates|Translate local x by origin x0, both in mm. Return global x in metres.|x x0|500 0|-250 1500|global_mm=x0+x|out=global_mm*0.001|0|0.5 1.25|0.5 1.25
Schedule length|Compute total in mm. Return total straight cut length in m for n bars with individual length L in mm including one lap p per bar, additional to L.|n L p|4 5000 0|4 5000 600|total=n*L+p|out=total/1000|1|20 22.4|20 20.6
Revision closure|Compute current as revision equality. Return 1 only when tested revision t equals current revision r AND the test passed (p=1). Otherwise return 0.|r t p|3 3 1|4 3 1|current=t==r|out=int(p==1)|2|1 0|1 1
""".strip().splitlines()


def records():
    for i, row in enumerate(DATA, 1):
        title, spec, names, a, b, line1, line2, fault, ref, obs = row.split('|')
        probes = [dict(zip(names.split(), map(float, p.split()), strict=True)) for p in (a, b)]
        yield dict(id=f'R{i:02}', title=title, specification=spec, probes=probes,
                   code=[line1, line2]), dict(line=int(fault),
                   expected=list(map(float, ref.split())), actual=list(map(float, obs.split())))
