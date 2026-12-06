# type: ignore
"""
The Barbados: a Python one-liner that solves Advent of Code 2026.
https://adventofcode.com/2026

Written by Josiah Winslow (and no one and nothing else!)
https://github.com/WinslowJosiah

Inspired by Sav Bell's programs "The Beast" and "The Basilisk"!
https://github.com/savbell/advent-of-code-one-liners

Size breakdown (not counting the `z` input filename dict):
|  Section  | Size |
| :-------: | ---: |
|   start   |   47 |
|  Day 01   |  101 |
|  Day 02   |  131 |
|  Day 03   |  172 |
|  Day 04   |  163 |
|  Day 05   |  373 |
|    end    |   28 |
|  commas   |    4 |
| **TOTAL** | 1019 |
"""

# NOTE Ensure your input files exist at these locations. (I only put
# them here to avoid hardcoding them in the one-liner itself.)
z = {
    1: r"day01/input.txt",
    2: r"day02/input.txt",
    3: r"day03/input.txt",
    4: r"day04/input.txt",
    5: r"day05/input.txt",
    6: r"day06/input.txt",
    7: r"day07/input.txt",
    8: r"day08/input.txt",
    9: r"day09/input.txt",
    10: r"day10/input.txt",
    11: r"day11/input.txt",
    12: r"day12/input.txt",
}

# THE BARBADOS
(lambda _e,_m,_o,_u:[*_m(lambda a:print(*a()),[lambda:("Day 1:",(a:=sorted({*(b:=[*_m(int,_o(z[1]))])},key=b.count))[0]*a[1]*a[2],a[-3]*a[-2]*a[-1]),lambda:((B:=[*_m("rvbgyo".find,_o(z[2]).read().strip())])and"Day 2:",*[_u(6-(b-a)%6 for a,b in zip([0]+a,a))for a in[B,sorted(B)]]),lambda:((C:={(a,c)for a,b in _e(_o(z[3]))for c,d in _e(b)if".">d})and"Day 3:",_u(a:=[a==c for a,b in C for c,d in C-{(a,b)}if{(a+d-b,b+a-c),(c+d-b,d+a-c)}<C])//2,len(a)//4),lambda:((D:=[*_m(str.strip,_o(z[4]))])and"Day 4:",*[_u(next(a for a,_ in _e(c,1)if all(3>len({*c[b::a],"?"})for b,_ in _e(c)))for c in d)for d in[D,["".join(D)]]]),lambda:((E:=_o(z[5]).read().split(),a:=[*range(10)])and"Day 5:",*[_u([b:={0},c:={-1},[[d:={e for f in E for g in b-c if(e:=int(({"oct":oct(g)[2:],"bksp":g/10}|{f"{h}":g*10+h for h in a}|{f"*{h}":g*h for h in a}|{f"/{h}":g/h for h in a[1:]}|{f"{h}->{i}":f"{g}".replace(f"{h}",f"{i}")for h in a for i in a})[f[1:-1]]))<1e4},c:=c|b,b:=b|d]for _ in[0]*f]]and b)for f in[3,20]])])])(enumerate,map,open,sum)