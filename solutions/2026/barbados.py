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
|   start   |   56 |
|  Day 01   |   91 |
|  Day 02   |  127 |
|  Day 03   |  173 |
|    end    |   58 |
|  commas   |    2 |
| **TOTAL** |  507 |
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
(lambda ma,_e,_i,_m,_o,_s,_u:[*_m(lambda a:print(*a()),[lambda:("Day 1:",*_m(ma.prod,[(a:=_s({*(b:=[*_m(_i,_o(z[1]))])},key=b.count))[-3:],a[:3]])),lambda:((B:=[*_m("rvbgyo".find,_o(z[2]).read().strip())])and"Day 2:",*[_u(6-(b-a)%6 for a,b in zip([0]+a,a))for a in[B,_s(B)]]),lambda:((C:={(a,c)for a,b in _e(_o(z[3]))for c,d in _e(b)if"#"==d})and"Day 3:",_u(a:=[a==c for a,b in C for c,d in C-{(a,b)}if{(a+d-b,b+a-c),(c+d-b,d+a-c)}<C])//2,len(a)//4)])])(__import__("math"),enumerate,int,map,open,sorted,sum)