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
|   start   |   19 |
|  Day 01   |   88 |
|  Day 02   |  119 |
|  Day 03   |  159 |
|  Day 04   |  151 |
|  Day 05   |  359 |
|    end    |   67 |
|  commas   |    4 |
| **TOTAL** |  966 |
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
[_e:=enumerate,Z:=[lambda A:[(a:=sorted({*(b:=[*map(int,A)])},key=b.count))[-3]*a[-2]*a[-1],a[0]*a[1]*a[2]],lambda B:(a:=[*map("rvbgyo".find,B.read().strip())])and[*[sum(6-(b-a)%6 for a,b in zip([0]+a,a))for a in[a,sorted(a)]]],lambda C:(a:={(a,c)for a,b in _e(C)for c,d in _e(b)if".">d})and[sum(b:=[b==d for b,c in a for d,e in a-{(b,c)}if{(b+e-c,c+b-d),(d+e-c,e+b-d)}<a])//2,len(b)//4],lambda D:(a:=[*map(str.strip,D)])and[*[sum(next(a for a,_ in _e(c,1)if all(3>len({*c[b::a],"?"})for b,_ in _e(c)))for c in d)for d in[a,["".join(a)]]]],lambda E:(a:=E.read().split(),b:=[*range(10)])and[*[sum([c:={0},d:={-1},[[e:={(f:=int(({"oct":oct(h)[2:],"bksp":h/10}|{f"{i}":h*10+i for i in b}|{f"*{i}":h*i for i in b}|{f"/{i}":h/i for i in b[1:]}|{f"{i}->{j}":f"{h}".replace(f"{i}",f"{j}")for i in b for j in b})[g[1:-1]]))*(f<1e4)for g in a for h in c-d},d:=d|c,c:=c|e]for _ in[0]*z]]and c)for z in[3,20]]]],[print(f"Day {a+1}:",*b(c))for a,(b,c)in _e(zip(Z,map(open,z)))]]