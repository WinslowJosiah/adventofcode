# type: ignore
"""
The Barbados: a Python one-liner that solves Advent of Code 2026.
https://adventofcode.com/2026

Written by Josiah Winslow (and no one and nothing else!)
https://github.com/WinslowJosiah

Inspired by Sav Bell's programs "The Beast" and "The Basilisk"!
https://github.com/savbell/advent-of-code-one-liners

Size breakdown (not counting the `z` input filename list):
|  Section  | Size |
| :-------: | ---: |
|   start   |   71 |
|  Day 01   |   87 |
|  Day 02   |  119 |
|  Day 03   |  160 |
|  Day 04   |  151 |
|  Day 05   |  348 |
|  Day 06   |  422 |
|  Day 07   |  403 |
|  Day 08   |  199 |
|  Day 09   |  452 |
|  Day 10   |  609 |
|  Day 11   |  372 |
|  Day 12   |  261 |
|    end    |   67 |
|  commas   |   11 |
| **TOTAL** | 3732 |
"""

# NOTE Ensure your input files exist at these locations. (I only put
# them here to avoid hardcoding them in the one-liner itself.)
z = [
    r"day01/input.txt",
    r"day02/input.txt",
    r"day03/input.txt",
    r"day04/input.txt",
    r"day05/input.txt",
    r"day06/input.txt",
    r"day07/input.txt",
    r"day08/input.txt",
    r"day09/input.txt",
    r"day10/input.txt",
    r"day11/input.txt",
    r"day12/input.txt",
]

# THE BARBADOS
[_d:=dict.setdefault,_e:=enumerate,_i:=int,_p:=str.split,_r:=range,Z:=[lambda A:[(a:=sorted({*(b:=[*map(_i,A)])},key=b.count))[-3]*a[-2]*a[-1],a[0]*a[1]*a[2]],lambda B:(a:=[*map("rvbgyo".find,B.read().strip())])and[*[sum(6-(b-a)%6 for a,b in zip([0]+a,a))for a in[a,sorted(a)]]],lambda C:(a:={(a,c)for a,b in _e(C)for c,d in _e(b)if"#"==d})and[sum(b:=[b==d for b,c in a for d,e in a-{(b,c)}if{(b+e-c,c+b-d),(d+e-c,e+b-d)}<a])//2,len(b)//4],lambda D:(a:=[*map(str.strip,D)])and[*[sum(next(a for a,_ in _e(c,1)if all(3>len({*c[b::a],"?"})for b,_ in _e(c)))for c in d)for d in(a,["".join(a)])]],lambda E:(a:=_p(E.read()),b:=[*_r(10)])and[*[sum((c:={0},d:={-1},[[e:={(f:=_i(({"oct":oct(h)[2:],"bksp":h/10}|{f"{i}":h*10+i for i in b}|{f"*{i}":h*i for i in b}|{f"/{i}":h/i for i in b[1:]}|{f"{i}->{j}":f"{h}".replace(*f"{i}{j}")for i in b for j in b})[g[1:-1]]))*(f<1e4)for g in a for h in c-d},d:=d|c,c:=c|e]for _ in[0]*g])and c)for g in[3,20]]],lambda F:(a:=[[*map(_i,_p(a.replace(*"-,"),","))]for a in _p(F.read())],b:={a[0]:{*a[1:]}for a in a},[_d(b,c,set()).add(a[0])for a in a for c in a[1:]],c:=[(a:={c},d:={c:0},[a:={f for e in a for f in b[e]if _d(d,f,c)==c}for c,_ in _e(b,1)])and d for c in b if len(b[c])<3])and[next(a for a in b if len({b[a] for b in c})<2),f"{sum(a:=[b[2026]-b[1]for d in[1,-1]for b in c if b[3]-b[1]==d*5+9])//2+47},{(a[0]-a[1])//2+30}"],lambda G:(a:=lambda a:","in a and complex(*map(_i,_p(a,","))),b:={},c:=[[a:=c,[(d:=_d(b,c,a),a:={e:f for e in a|d if e!=c and(f:=a.get(e,0)-d.get(e,0)*a[c]/d[c])})for c in iter(lambda:min(a|{"~":0}),"~")]]and a.get("~")for c in[[[{b:1,"~":a(e)},{b:1,e:-1,"~":a(d)},{b:2,d:-1,e:-1}][len(c)]for b,*c,d,_,e in[_p(b)]][0]for b in G]+[{"SHOVEL":-1},{"X":-1}]])and[f"{a.real:.0f},{a.imag:.0f}"for a in c[-2:]],lambda H:["".join(map(lambda a,b=len(d):all(b<(a:=(c:=round((2*a-2*b)**.5))*(c+3)//2-a+b)for _ in iter(_i,1))or d[a-1],_r(g:=_i(e),g+_i(f))))for d,e,f in[[_p(a)[-1]for a in H]]for e in[e,_i(e)+1e14]],lambda I:(a:=I.read(),b:=len(_p(a)[0])+1,c:={8:1,4:b,2:-b,1:-1},d:=[15&".  F L-  |7 J".find(a)for a in a+"#"*b],e:=[(f:=0,[(g:=l,h:=m,i:=h*(e*2>b)>>4,[(g:=g+a,i:=d[g]>>4^8//i)for a in iter(lambda:c.get(i,0),0)],j:=0,[(h:=h|(d[a:=l+c[k]]*k>>3&17)*k,j:=j|k*(g==a))for k in c],~-(a:=h>>4|~h%16*(5736>>h%16&1))&a and(h:=15*-~a,f:=f-~(l//b+l%b*1000)*(4^6+6//a^19%a)),d.__setitem__(l,h|j&~a))for l,m in _e(d[:-b])])and f for e in _r(b+99)])and[e[b//2],e[-1]],lambda J:(a:=1,b:=1,[(c:={a+c*99:d for a,b in _e(_p(j))for c,d in _e(b)if"#"<d},d:={b:[[b,a+b][a+b in c]for a in[-1,1,-99,99]]for b in c},e:=[a for a in c if"@"<c[a]],f:=(*[a for a in c if"@"==c[a]],),g:={a:0 for a in e},[[(g.__setitem__(a,g[b]+1),e.append(a))for a in d[b]if a not in g]for b in e],a:=a*sum(g[a]for a in f),h:=lambda a:max(g[b]for b in a),i:=set(),c:=[[f]*(a==h(f))for a in _r(500)],[(i.add(f),[c[e+1+h(a)-h(f)].append(a)for a in zip(*(d[a]for a in f))if not{a}&i])for _ in iter(lambda:h(f),0)if not{f:=c[e:=min(a for a,b in _e(c)if b)].pop()}&i],b:=b*e)for j in _p(J.read(),"\n\n")])and[a,b],lambda K:(a:=[(2*(a>b)-1,_i(min(a,b)),*c)for _,_,a,_,b,*c in map(_p,K)],b:=[c:=2026,c+1],[(not g or(d:=g[2]<"="or-1)*c<d*_i(g[3]))and(c:=c*e+f)for e,f,*g in a],[b:=(d:=[(i<0)+i*(d-j)for d in b[::i]])*(not k)or(e:=_i(k[3])+(f:=k[2]>"="))and(g:=[g for g in[d,b][f]if g<e])+len(g+(h:=[h for h in[b,d][f]if h>e]))%2*[e]+h for i,j,*k in a[::-1]])and[c,sum(b[1::2])-sum(b[::2])],lambda L:(a:={},b:={1,-1,20,-20},[(c:=lambda d,e,f:(a.__setitem__((g:=k//36,l[6],m,d),f),[c(d+h,h,f+i)for h in b-{-e}if(i:=a.get((g-1,j:=l[d+200-390*0**g],e,10*h),j=="."))]))(-9*m,m,0)for k,l in _e(_p(L.read().strip(),"\n"*3)*10)for m in b])and[a[9,"T",1,10]-1]],[print(f"Day {a+1}:",*b(c))for a,(b,c)in _e(zip(Z,map(open,z)))]]
