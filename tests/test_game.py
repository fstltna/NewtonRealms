"""Plays NewtonRealms in the simulated Newton.

    python3 tests/test_game.py [-p] [-h HollyRealms.hws] [folder for pictures]

-p tests NewtonRealms.pkg instead of the source.  -h also compares the board,
the cards and the numbers with the original game's own source."""
import sys, re, collections, textwrap
import newton
from newton import *
if '-p' in sys.argv: sys.argv.remove('-p'); newton.PKG = os.path.join(HERE, '..', 'NewtonRealms.pkg')
HWS = None
if '-h' in sys.argv: i = sys.argv.index('-h'); HWS = sys.argv[i + 1]; del sys.argv[i:i + 2]
PICS = sys.argv[1] if len(sys.argv) > 1 else None
S = sym
def ok(n): e = getattr(n.ip, 'errors', []); assert not e, e
def send(n, m, *a): return n.ip.send(n.base, m, list(a))
def const(n, k): return n.ip.get(n.base, S(k)) if newton.PKG else n.ip.g[k.lower()]
def G(n, k): return n.v('g').get(S(k))
def put(n, k, v): n.v('g')[S(k)] = v
def P(n, i, k): return G(n, 'p')[i][S(k)]
def phase(n): return str(G(n, 'phase'))
def shot(n, f):
    if PICS: n.shot('%s/%s.png' % (PICS, f))
def plain(x):
    if isinstance(x, Frame): return {str(k): plain(v) for k, v in x.items()}
    return [plain(v) for v in x] if isinstance(x, Arr) else x
def seats(n, s, limit=40):
    """a new game, set up with the pen"""
    n.v('gSeatSlip') or (n.click('Menu'), n.pick('New')); sl = n.v('gSeatSlip')
    for i, w in enumerate(s):
        while n.v('gSeats')[i] != w: n.slip_tap(sl, 100, i * 33 + 10)
    while n.v('gLimit') != limit: n.click(str(send(n, 'LengthText')), sl)
    n.click('Begin', sl); ok(n); assert [p[S('hero')] for p in G(n, 'p')] == [i for i, w in enumerate(s) if w]
def space(n, s): b = send(n, 'Cells')[s]; n.poke('board', b[0] + b[2] // 2, b[1] + b[3] // 2)
def human(n): return phase(n) not in ('dice', 'move', 'over') and P(n, send(n, 'Decider'), 'human')
def acts(n): return [t for t, _ in n.v('gActs')]

# ---------------- the original, read from its source ----------------
SP = [[str(r[0]), r[1], r[2], r[3]] for r in const(Newton(seed=1), 'kRmBoard')]
if HWS:
    t = open(HWS, encoding='latin-1').read(); n = Newton(seed=1)
    K = {k: int(v) for k, v in re.findall(r'Const #(\w+) = (\d+)', t)}
    a = t[t.index('g_sp = {'):t.index('g_grpname')]
    sp = [[x, K[k], int(g), int(p)] for x, k, g, p in re.findall(r'\{"([^"]+)", #(\w+), (-?\d+), (\d+)\}', a)]; assert len(sp) == 36 and sp == SP
    lst = lambda k: [x.strip().strip('"') for x in re.search(r'g_%s = \{([^}]*)\}' % k, t).group(1).split('",' if '"' in re.search(r'g_%s = \{([^}]*)\}' % k, t).group(1) else ',')]
    assert lst('grpname') == list(const(n, 'kRmSetNames')) and lst('hname') == list(const(n, 'kRmHeroes')) and lst('hclass') == list(const(n, 'kRmClasses'))
    assert [int(x) for x in lst('grpcost')] == list(const(n, 'kRmSetCost')) and [int(x) for x in lst('mult')] == list(const(n, 'kRmTimes')) and [int(x) for x in lst('grpsize')] == [len(x) for x in const(n, 'kRmSets')]
    a = t[t.index('g_cards = {'):t.index('state\ng_mode') if 'state\ng_mode' in t else t.index('g_mode = "title"')]
    cards = [[x, y, int(z)] for x, y, z in re.findall(r'\{"((?:[^"])*)", "(\w+)", (-?\d+)\}', a)]
    assert len(cards) == 24 and cards == [[str(c[0]), str(c[1]), c[2]] for d in const(n, 'kRmCards') for c in d]
    for a, b in (('GATEGOLD', 200), ('STARTGOLD', 1500), ('RANSOM', 50), ('DUNGEON', 9), ('SPACES', 36)): assert K[a] == b
    print('board, sets, heroes, prices and all 24 cards are those of', os.path.basename(HWS))
SETS = [[i for i, r in enumerate(SP) if r[1] == 1 and r[2] == g] for g in range(8)]; COST = [50, 50, 100, 100, 150, 150, 200, 200]; MULT = [1, 5, 14, 32, 45]

class Ref:
    """HollyRealms' own arithmetic, with fractions as Hollywood has them"""
    def __init__(s, g): s.g = g; s.own, s.lv, s.pawn, s.p = g['own'], g['lv'], g['pawn'], g['p']
    def kind(s, q, k): return sum(1 for i in range(36) if SP[i][1] == k and s.own[i] == q)
    def grp(s, q, g): return sum(1 for i in SETS[g] if s.own[i] == q)
    def rentat(s, i, l, whole): r = int(SP[i][3] * .08 / 2 + .5) * 2 * MULT[l]; return r * 2 if l == 0 and whole else r
    def rent(s, i, v):
        q = s.own[i]
        if q < 0 or q == v or s.pawn[i] or s.g['dragon'] == i: return 0
        k = SP[i][1]; d = s.g['d1'] + s.g['d2']
        r = s.rentat(i, s.lv[i], s.grp(q, SP[i][2]) == len(SETS[SP[i][2]])) if k == 1 else 25 * 2 ** (s.kind(q, 2) - 1) if k == 2 else d * (10 if s.kind(q, 3) == 2 else 4)
        if s.p[v]['hero'] == 2: r = r * .9
        if s.p[q]['hero'] == 5: r = r * 1.1
        return int(r + .5 + 1e-9)
    def redeem(s, i): return int(SP[i][3] * .55 + 1e-9)
    def cost(s, q, i): c = COST[SP[i][2]]; return int(c * .8 + 1e-9) if s.p[q]['hero'] == 3 else c
    def wealth(s, q): return s.p[q]['gold'] + sum((SP[i][3] // 2 if s.pawn[i] else SP[i][3]) + (s.lv[i] * COST[SP[i][2]] if s.lv[i] else 0) for i in range(36) if s.own[i] == q)
    def folio(s, q):
        v = s.p[q]['gold']; a, b = s.kind(q, 2), s.kind(q, 3)
        for i in range(36):
            if s.own[i] != q: continue
            w = SP[i][3]; k = SP[i][1]
            if k == 1: c = s.grp(q, SP[i][2]); w *= 2.2 if c == len(SETS[SP[i][2]]) else 1.3 if c > 1 else 1
            elif k == 2: w *= .8 + a * .2
            else: w *= .7 + b * .3
            v += w - (s.redeem(i) if s.pawn[i] else 0)
        return v
def compare(n):
    g = plain(n.v('g')); r = Ref(g); N = len(g['p'])
    for q in range(N): assert send(n, 'Wealth', q) == r.wealth(q); assert abs(send(n, 'Portfolio', q) - r.folio(q) * 10) < 1e-6, (q, send(n, 'Portfolio', q), r.folio(q))
    for i in range(36):
        if SP[i][1] in (1, 2, 3):
            for v in range(N): assert send(n, 'Rent', i, v) == r.rent(i, v), (SP[i], v)
            assert send(n, 'RedeemCost', i) == r.redeem(i)
        q = g['own'][i]
        if q >= 0 and SP[i][1] == 1:
            S_ = SETS[SP[i][2]]; assert send(n, 'BuildCost', q, i) == r.cost(q, i)
            up = all(g['own'][j] == q and not g['pawn'][j] and g['lv'][j] >= g['lv'][i] for j in S_) and g['lv'][i] < 4 and g['p'][q]['gold'] >= r.cost(q, i)
            assert bool(send(n, 'CanUp', q, i)) == up; assert bool(send(n, 'CanDown', q, i)) == (g['lv'][i] > 0 and all(g['lv'][j] <= g['lv'][i] for j in S_))
def sound(n):
    """what must be true at every moment"""
    g = plain(n.v('g')); N = len(g['p']); ok(n)
    for i in range(36):
        assert -1 <= g['own'][i] < N and 0 <= g['lv'][i] <= 4
        if g['own'][i] >= 0: assert SP[i][1] in (1, 2, 3) and g['p'][g['own'][i]]['alive']
        if g['lv'][i]: assert SP[i][1] == 1
        if g['pawn'][i]: assert g['own'][i] >= 0 and g['lv'][i] == 0
    for S_ in SETS:
        l = [g['lv'][i] for i in S_]
        if max(l): assert max(l) - min(l) <= 1 and len({g['own'][i] for i in S_}) == 1 and not any(g['pawn'][i] for i in S_)
    for p in g['p']: assert type(p['gold']) is int and p['gold'] >= 0 and 0 <= p['pos'] < 36 and 0 <= p['jail'] <= 3 and (p['jail'] == 0 or p['pos'] == 9)
    assert SP[g['dragon']][1] in (1, 2, 3) or g['dragon'] == 27; assert g['hoard'] >= 0
    if n.v('gShown') and human(n) is not None and phase(n) not in ('dice',): assert all(n.v('gShown')[i] == send(n, 'Looks', i) for i in range(36)), 'the screen is behind'

for i in range(60):                                         # any position at all
    n = n if i else Newton(seed=5); g = n.v('g'); r = n.rng
    if i % 10 == 0: n.v('gSeats')[:] = [1] + [r.randint(1, 2)] * 5; send(n, 'NewGame'); g = n.v('g')
    N = len(g[S('p')]); own = g[S('own')]
    for k in range(36): own[k] = r.randint(-1, N - 1) if SP[k][1] in (1, 2, 3) else -1; g[S('lv')][k] = 0; g[S('pawn')][k] = None
    for x in SETS:
        if r.random() < .6: q = r.randint(0, N - 1); l = r.randint(0, 3); [(own.__setitem__(k, q), g[S('lv')].__setitem__(k, l + (r.random() < .4))) for k in x]
    for k in range(36):
        if own[k] >= 0 and not send(n, 'Built', k) and r.random() < .3: g[S('pawn')][k] = True
    for p in g[S('p')]: p[S('gold')] = r.randint(0, 3000)
    put(n, 'd1', r.randint(1, 6)); put(n, 'd2', r.randint(1, 6)); put(n, 'dragon', r.choice([k for k in range(36) if SP[k][1] in (1, 2, 3)])); compare(n)
print('rents, costs and worth agree with the original in 60 positions')

# ---------------- whole games ----------------
seen = collections.Counter()
def play(n, limit=9000, careful=False):
    """people press buttons at random, though not always the foolish ones"""
    k = 0
    while phase(n) != 'over':
        k += 1; assert k < limit, 'no end'; p = phase(n); seen[p] += 1
        gold = sum(q[S('gold')] for q in G(n, 'p')) + G(n, 'hoard')
        if human(n):
            a = acts(n); assert 0 < len(a) <= 4 and n.v('gToken'); assert set(a) <= set(n.buttons()), (a, n.buttons()); d = send(n, 'Decider')
            if p in ('roll', 'rest') and n.rng.random() < .25: n.click(n.rng.choice(['Lands', 'Trade'])); assert phase(n) in ('lands', 'trade')
            elif p in ('roll', 'rest') and n.rng.random() < .1: space(n, n.rng.randrange(36))
            elif p == 'lands':
                if G(n, 'sel') is None or n.rng.random() < .3:
                    mine = [i for i in range(36) if G(n, 'own')[i] == d]
                    if mine and n.rng.random() < .7: space(n, n.rng.choice(mine))
                    else: n.click('Done')
                else: b = [x for x in a if not (x.startswith('Pawn') and G(n, 'ret') != S('debt') and n.rng.random() < .8)]; n.click(n.rng.choice(b))
            elif p == 'trade':
                x = n.rng.random()
                if x < .5: space(n, n.rng.choice([i for i in range(36)]))
                elif x < .7: b = send(n, 'GoldBox', n.rng.randrange(4)); n.poke('board', b[0] + 5, b[1] + 5)
                else: n.click(n.rng.choice(a))
            elif p == 'debt' and 'Raise gold' in a:
                can = [i for i in range(36) if send(n, 'CanPawn', d, i) or send(n, 'CanDown', d, i)]
                if can and n.rng.random() < .97:
                    n.click('Raise gold'); space(n, n.rng.choice(can)); b = [x for x in acts(n) if x.startswith(('Pawn', 'Raze'))]; assert b; n.click(b[0]); n.click('Done')
                else: n.click('Give up'); assert phase(n) == 'debt'; n.click('Really?')
            elif p == 'auction': n.click('Pass' if n.rng.random() < .5 else a[0])
            else: n.click(a[0] if n.rng.random() < .85 else n.rng.choice(a))
        else: n.run(2500)
        sound(n)
        if k % 40 == 0: compare(n)
    return G(n, 'round')
n = Newton(seed=2); assert n.v('gSeatSlip'), 'the first time it asks who plays'; t0 = plain(n.v('g')); n.run(20000); assert plain(n.v('g')) == t0, 'the game goes on behind the window'
for q in range(12):
    s = [[1, 2, 2, 2, 0, 0], [2, 2, 2, 2, 2, 2], [1, 1, 0, 0, 0, 0], [0, 0, 2, 0, 1, 2], [2, 0, 0, 2, 0, 2], [1, 2, 1, 2, 1, 2]][q % 6]; lim = (40, 25, 0)[q % 3] if q % 6 != 2 else 25
    seats(n, s, lim); r = play(n, 60000); w = G(n, 'winner'); assert P(n, w, 'alive'); alive = [i for i in range(len(G(n, 'p'))) if P(n, i, 'alive')]
    assert len(alive) == 1 or (lim and r == lim and send(n, 'Wealth', w) == max(send(n, 'Wealth', i) for i in alive))
    if q == 1: shot(n, 'over')
    print('game', q + 1, 'heroes', sum(1 for x in s if x), 'limit', lim, 'rounds', r, 'winner', str(send(n, 'Name', w)), 'castles', sum(1 for x in G(n, 'lv') if x == 4))
assert set(seen) >= {'roll', 'dice', 'move', 'buy', 'auction', 'card', 'debt', 'rest', 'lands', 'trade', 'tradeask'} - {'dice', 'move'}, seen; print(dict(seen))

# ---------------- the Newton decides as the original does ----------------
def haggle(r, q, o, s):
    """the original's search for a trade"""
    def gain(sel, gold):
        a0, b0 = r.folio(q), r.folio(o); own = r.own; r.own = [o if (i in sel and v == q) else q if (i in sel and v == o) else v for i, v in enumerate(own)]
        a1, b1 = r.folio(q), r.folio(o); r.own = own; return a1 - a0 - gold, b1 - b0 + gold
    E = 1e-7; likes = lambda a, b: b >= 10 - E and b >= a * .35 - E; built = lambda t: SP[t][1] == 1 and any(r.lv[j] for j in SETS[SP[t][2]])
    for m in range(2, 7):
        gold = int(SP[s][3] * m / 20 + E) * 10
        if r.p[q]['gold'] - gold >= 80:
            a, b = gain({s}, gold)
            if a > E and likes(a, b): return {s}, gold
    for t in range(36):
        if r.own[t] == q and not built(t) and not (SP[t][1] == 1 and SP[t][2] == SP[s][2]):
            for m in range(4):
                if r.p[q]['gold'] - m * 50 >= 80:
                    a, b = gain({s, t}, m * 50)
                    if a > E and likes(a, b): return {s, t}, m * 50
n = Newton(seed=77); n.v('gSeats')[:] = [2] * 6; send(n, 'NewGame'); n.click('Cancel', n.v('gSeatSlip')); made = tried = bids = buys = 0
for i in range(150):
    g = n.v('g'); r = n.rng; own = g[S('own')]; g[S('lv')][:] = [0] * 36
    for k in range(36): own[k] = r.randint(-1, 5) if SP[k][1] in (1, 2, 3) else -1; g[S('pawn')][k] = True if own[k] >= 0 and r.random() < .15 else None
    for p in g[S('p')]: p[S('gold')] = r.choice([90, 250, 700, 1500]) + r.randint(0, 99)
    ref = Ref(plain(g)); q = r.randrange(6)
    for s in range(36):
        o = own[s]
        if SP[s][1] == 1 and o >= 0 and o != q and ref.grp(q, SP[s][2]):
            want = haggle(ref, q, o, s); got = send(n, 'Haggle', q, o, s); tried += 1; assert bool(got) == bool(want), (q, o, s, want)
            if want: made += 1; tr = plain(G(n, 'tr')); assert ({j for j in range(36) if tr['sel'][j]}, tr['gold'], tr['src'], tr['dst']) == (want[0], want[1], q, o); assert send(n, 'TradeLikes')
            assert plain(own) == ref.own
    # a bid and a purchase
    s = r.choice([k for k in range(36) if SP[k][1] in (1, 2, 3)]); own[s] = -1; ref = Ref(plain(g)); own2 = list(ref.own); own2[s] = q; a = ref.folio(q); ref.own, keep = own2, ref.own; worth = ref.folio(q) - a; ref.own = keep
    top = min(ref.p[q]['gold'] - 20, worth * (.8 + q * .03)); bid = r.randrange(0, 40) * 10
    put(n, 'cur', q); send(n, 'AuctionStart', s); au = G(n, 'au'); au[S('bid')] = bid; au[S('who')] = (q + 1) % 6; send(n, 'Newton')
    now = G(n, 'au')[S('bid')] - bid; want = 50 if bid + 60 <= top * .6 + 1e-7 else 10 if bid + 10 <= top + 1e-7 else 0; assert now == want, (now, want, top, bid); bids += want > 0
    own[s] = -1; put(n, 'phase', S('buy')); g[S('p')][q][S('pos')] = s; gold = ref.p[q]['gold']; g[S('p')][q][S('gold')] = gold; send(n, 'Newton'); price = SP[s][3]
    want = gold - price >= 40 or (gold >= price and worth > price * 1.5 + 1e-7); assert (own[s] == q) == bool(want); buys += bool(want)
print('trades: %d of %d proposed, and bids and purchases, as in the original' % (made, tried)); assert made > 30 and 0 < bids < 150 and 0 < buys < 150

# ---------------- every card, the corners, the dungeon ----------------
def table(who=(1, 2, 2, 0, 0, 0), seed=9):
    n = Newton(seed=seed); seats(n, who); put(n, 'cur', 0); put(n, 'phase', S('roll')); put(n, 'dragon', 27); send(n, 'Resume'); return n
def settle(n):
    for _ in range(80):
        if human(n) or phase(n) == 'over': return
        n.run(200)
def deal(n, d, c): put(n, 'card', A(d, c)); put(n, 'phase', S('card')); send(n, 'Resume'); n.click('So be it'); ok(n)
for hero, who in ((0, (1, 2, 2, 0, 0, 0)), (1, (0, 1, 2, 2, 0, 0)), (4, (0, 0, 0, 2, 1, 2))):
    for d in (0, 1):
        for c, (text, what, v) in enumerate(plain(const(n, 'kRmCards'))[d]):
            n = table(who); me = [p[S('hero')] for p in G(n, 'p')].index(hero); put(n, 'cur', me); pos = 20 if d == 0 else 16; p = G(n, 'p')[me]; p[S('pos')] = pos
            G(n, 'own')[1] = G(n, 'own')[3] = me; G(n, 'lv')[1] = 4; G(n, 'lv')[3] = 3; drag = G(n, 'dragon'); h = G(n, 'hoard'); deal(n, d, c); gold = p[S('gold')]; q = p[S('pos')]
            if what == 'gold': assert gold == 1500 + (int(v * 1.5) if hero == 1 and v > 0 else v) and G(n, 'hoard') == h + max(0, -v)
            elif what in ('goto', 'back', 'portal'):
                assert phase(n) == 'move'; settle(n); to = {'goto': v, 'back': pos - v, 'portal': 22 if pos == 20 else 32}[what]; assert p[S('pos')] == to
                assert gold == 1500 and (p[S('gold')] > 1500) == (to < pos and what == 'goto')
                if to == 0: assert p[S('gold')] == 1700 + 40 * (hero == 4)
            elif what == 'dungeon': assert q == 9 and p[S('jail')] == 1 and gold == 1500 and 'End turn' in acts(n)
            elif what == 'pardon': assert p[S('pard')] == 1
            elif what == 'tribute': assert gold == 1500 + v * (len(G(n, 'p')) - 1)
            elif what == 'repair': assert gold == 1500 - 7 * 30
            elif what == 'dragon': assert G(n, 'dragon') != drag
            sound(n)
# the dungeon: three tries, a ransom, a pardon, the knight's word
def rolls(n, *d):
    old = n.ip.fn['random']
    n.click(next(x for x in acts(n) if x in ('Roll', 'Try doubles')))
    a, b = d; it = [0]
    def r(lo, hi): it[0] += 1; return (a, b)[(it[0] - 1) % 2] if (lo, hi) == (1, 6) else old(lo, hi)
    n.ip.fn['random'] = r; n.run(600); n.ip.fn['random'] = old; settle(n); ok(n)
n = table((0, 1, 2, 0, 0, 0)); p = G(n, 'p')[0]; p[S('pos')] = 9; p[S('jail')] = 1; send(n, 'Resume')
for t in range(3):
    assert acts(n) == ['Pay 50', 'Try doubles']; rolls(n, 1, 2); assert p[S('pos')] == 9 and phase(n) == 'rest' and p[S('jail')] == (t + 2 if t < 2 else 0); put(n, 'phase', S('roll')); send(n, 'Resume')
assert acts(n) == ['Roll']; p[S('jail')] = 2; p[S('pard')] = 1; send(n, 'Resume'); assert acts(n) == ['Pay 50', 'Pardon', 'Try doubles']; n.click('Pardon'); assert p[S('jail')] == 0 and p[S('pard')] == 0 and acts(n) == ['Roll']
p[S('jail')] = 1; send(n, 'Resume'); n.click('Pay 50'); assert p[S('gold')] == 1450 and G(n, 'hoard') == 100; p[S('jail')] = 1; send(n, 'Resume'); rolls(n, 4, 4); assert p[S('pos')] == 17 and not G(n, 'again')
n = table(); p = G(n, 'p')[0]; p[S('jail')] = 1; p[S('pos')] = 9; send(n, 'Resume'); assert acts(n)[0] == 'Walk free'; n.click('Walk free'); assert p[S('gold')] == 1500 and p[S('jail')] == 0
# doubles: again, the dragon flies, and the third time the dungeon
n = table(); p = G(n, 'p')[0]; p[S('pos')] = 5
for t, a in enumerate((3, 1, 2)):
    dr = G(n, 'dragon'); rolls(n, a, a)
    while phase(n) != 'rest': n.click(acts(n)[0]) if human(n) else n.run(200)
    if t < 2: assert G(n, 'dragon') != dr and acts(n) == ['Go again'], acts(n); n.click('Go again')
assert p[S('pos')] == 9 and p[S('jail')] == 1 and acts(n) == ['End turn']
# the lair, the well, a tax, the dragon's guest
n = table(); p = G(n, 'p')[0]; p[S('pos')] = 24; rolls(n, 1, 2); assert p[S('pos')] == 9 and p[S('jail')] == 1
n = table(); p = G(n, 'p')[0]; p[S('pos')] = 15; rolls(n, 1, 2); assert p[S('gold')] == 1550 and G(n, 'hoard') == 0
n = table(); p = G(n, 'p')[0]; p[S('pos')] = 2; rolls(n, 1, 2); assert p[S('gold')] == 1350 and G(n, 'hoard') == 200
for dr in (35, 34):
    n = table(); p = G(n, 'p')[0]; p[S('pos')] = 32; G(n, 'own')[35] = 1; put(n, 'dragon', dr); rolls(n, 1, 2); assert p[S('gold')] == (1500 if dr == 35 else 1468), p[S('gold')]
# a debt that can't be paid: everything goes to the creditor
n = table((1, 0, 2, 0, 0, 2)); p = G(n, 'p')[0]; p[S('pos')] = 32; p[S('gold')] = 30; G(n, 'own')[35] = G(n, 'own')[34] = 1; G(n, 'lv')[35] = G(n, 'lv')[34] = 4; G(n, 'own')[1] = 0; p[S('pard')] = 1
rolls(n, 1, 2); assert phase(n) == 'debt' and acts(n) == ['Raise gold', 'Give up']; shot(n, 'debt'); n.click('Raise gold'); space(n, 1); n.click('Pawn, +30'); n.click('Done'); assert p[S('gold')] == 60; n.click('Give up'); assert acts(n)[1] == 'Really?'; n.click('Really?')
assert not p[S('alive')] and G(n, 'own')[1] == 1 and G(n, 'pawn')[1] and G(n, 'p')[1][S('gold')] == 1560 and G(n, 'p')[1][S('pard')] == 1; sound(n)
print('cards, corners, dungeon, doubles, debts checked')

# ---------------- trades and auctions by pen ----------------
n = table((1, 1, 2, 0, 0, 0)); G(n, 'own')[1] = 0; G(n, 'own')[3] = 1; G(n, 'own')[35] = 2; send(n, 'Resume'); n.click('Trade'); assert acts(n) == ['Partner', 'Cancel']; space(n, 1); space(n, 3); space(n, 35); assert [i for i in range(36) if G(n, 'tr')[S('sel')][i]] == [1, 3]; space(n, 1)
for i in (3, 3, 2, 1): b = send(n, 'GoldBox', i); n.poke('board', b[0] + 9, b[1] + 9)
assert G(n, 'tr')[S('gold')] == 100; shot(n, 'trade'); n.click('Offer'); assert human(n) and send(n, 'Decider') == 1 and acts(n) == ['Accept', 'Decline']; n.click('Accept'); assert G(n, 'own')[3] == 0 and P(n, 0, 'gold') == 1400 and P(n, 1, 'gold') == 1600 and phase(n) == 'roll'
n.click('Lands'); space(n, 1); assert acts(n)[0] == 'Build 50'; n.click('Build 50'); assert G(n, 'lv')[1] == 1 and 'Build 50' not in acts(n) and 'Raze, +20' in acts(n); shot(n, 'lands'); n.click('Done')
n.click('Trade'); space(n, 1); assert not any(G(n, 'tr')[S('sel')]), 'built up'; n.click('Partner'); assert G(n, 'tr')[S('dst')] == 2; space(n, 35); n.click('Offer'); n.run(3000); assert phase(n) == 'roll' and G(n, 'own')[35] == 2, 'the Newton gives nothing away'
p = G(n, 'p')[0]; p[S('pos')] = 8; rolls(n, 1, 1); assert phase(n) == 'buy'; shot(n, 'buy'); n.click('Auction'); assert send(n, 'Decider') == 0; shot(n, 'auction'); n.click('Bid 100'); assert send(n, 'Decider') == 1; n.click('Pass'); n.run(9000)
while phase(n) == 'auction': n.click('Bid %d' % (G(n, 'au')[S('bid')] + 10)) if human(n) else n.run(900)
o = G(n, 'own')[10]; assert o in (0, 2) and P(n, o, 'gold') == (1350 if o == 0 else 1500) - G(n, 'au')[S('bid')]; sound(n)

# ---------------- windows ----------------
info = next(k for k in n.base[S('kids')] if n.ip.lookup(k, S('DoInfoHelp'), False)[1])
def fit(t): lines = sum(max(1, len(textwrap.wrap(l, 50))) for l in t.replace('\r', '\n').split('\n')); assert lines <= 16, (lines, t)
def leaf():
    c = 0
    while n.v('gTextSlip'): fit(n.v('gPageView')[S('text')]); c += 1; n.click(str(send(n, 'PageButton')), n.v('gTextSlip'))
    return c
n.ip.send(info, 'DoInfoHelp', []); shot(n, 'help'); assert leaf() == 4; n.ip.send(info, 'DoInfoAbout', []); assert '1.0.0' in n.v('gPageView')[S('text')]; leaf()
n.click('Menu'); n.pick('Log'); shot(n, 'log'); leaf(); n.click('Menu'); n.pick('Standings'); assert 'Sir Aldric' in n.v('gPageView')[S('text')]; leaf()
n.ip.send(info, 'DoInfoPrefs', []); n.v('gSoundBox')[S('viewValue')] = None; n.click('Speed: Normal', n.v('gPrefsSlip')); n.click('OK', n.v('gPrefsSlip')); assert n.v('gSoundOff') and n.v('gSpeed') == 2 and n.prefs[S('speed')] == 2; k = n.sounds; play(n); assert n.sounds == k
g = plain(n.v('g')); n.click('New game'); n.slip_tap(n.v('gSeatSlip'), 50, 5); assert n.v('gSeats')[0] == 2; n.click('Cancel', n.v('gSeatSlip')); assert n.v('gSeats')[0] == 1 and plain(n.v('g')) == g
n.click('New game'); sl = n.v('gSeatSlip')
for i in range(6):
    while n.v('gSeats')[i] != (i == 2): n.slip_tap(sl, 50, i * 33 + 5)
n.click('Begin', sl); assert n.v('gSeatSlip') and 'two seats' in n.alerts[-1]
print('trades, auctions and windows checked')

# ---------------- leaving at any moment and coming back ----------------
n = Newton(seed=8); seats(n, (1, 2, 1, 2, 0, 2)); at = collections.Counter()
for q in range(2500):
    p = phase(n)
    if p == 'over': seats(n, (1, 2, 1, 2, 0, 2)); continue
    if at[p] < 6:
        at[p] += 1; g = plain(n.v('g')); pr = n.prefs; n.close(n.base); n.run(9000); ok(n); assert not n.slips
        n = Newton(seed=q, prefs=pr); assert plain(n.v('g')) == g, p; assert not n.v('gSeatSlip')
        if human(n): continue
    if p in ('dice', 'move'): n.run(100)
    elif not human(n): n.run(300)
    elif p in ('roll', 'rest') and at['trade'] < 6: n.click('Trade')
    elif p in ('roll', 'rest') and at['lands'] < 6: n.click('Lands')
    else: n.click(acts(n)[0] if n.rng.random() < .8 else acts(n)[-1])
    ok(n)
assert set(at) >= {'roll', 'dice', 'move', 'buy', 'auction', 'card', 'rest', 'lands', 'trade'}, at; print('leaving and coming back checked in', sorted(at))

# ---------------- the pace of the Newton's turns ----------------
for sp in (0, 1, 2):
    n = Newton(seed=4); seats(n, (2, 2, 2, 0, 0, 0), 25); n.base[S('gSpeed')] = sp; a = n.now; k = 0; wait = []
    while phase(n) != 'over' and k < 60:
        c = G(n, 'cur'); l = len(G(n, 'log')); b = n.now; n.run(50)
        if G(n, 'cur') != c: k += 1
    print('speed', sp, 'a turn takes %.1f s' % ((n.now - a) / 1000 / max(k, 1)))

# ---------------- the clock ----------------
for rate in (100000, 400000):
    n = Newton(seed=9); n.rate = rate; seats(n, (2,) * 6, 40); worst = collections.Counter()
    while phase(n) != 'over': p = phase(n); a = n.ip.steps; send(n, 'Step', n.v('gToken')); worst[p] = max(worst[p], n.ip.steps - a)
    print('at %d codes a second the longest steps take' % rate, {k: round(v / rate, 2) for k, v in worst.items()})

# ---------------- nothing overlaps, on any screen ----------------
def rect(b): return [b[S(k)] for k in ('left', 'top', 'right', 'bottom')]
for w, h in ((320, 434), (320, 480), (480, 274), (434, 320), (480, 290), (480, 320)):
    n = Newton(w, h, seed=5); seats(n, (1, 1, 2, 2, 2, 1)); L = send(n, 'Layout'); q = [rect(b) for b in list(L[S('btns')]) + [L[S(k)] for k in ('status', 'board', 'players')]]
    q += [[L[S('infoLeft')], L[S('bottomTop')], L[S('infoLeft')] + 18, L[S('bottomTop')] + 16], [w - 22, h - 24, w - 6, h - 6]]
    for i, a in enumerate(q):
        assert a[0] >= 2 and a[1] >= 2 and a[2] <= w - 2 and a[3] <= h - 2 and a[2] - a[0] >= 16 and a[3] - a[1] >= 13, (w, h, i, a)
        for b in q[:i]: assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], (w, h, a, b)
    b = rect(L[S('board')])
    for i in range(36): c = send(n, 'Cells')[i]; assert c[0] >= 0 and c[1] >= 0 and c[0] + c[2] < b[2] - b[0] and c[1] + c[3] < b[3] - b[1]; assert send(n, 'SpaceAt', c[0] + 3, c[1] + 3) == i
    rows = -(-6 // L[S('across')]); assert rows * L[S('rowHigh')] <= rect(L[S('players')])[3] - rect(L[S('players')])[1]
    for i in range(36):
        if SP[i][1] in (1, 2, 3): G(n, 'own')[i] = (SP[i][2] + 1) % 6 if SP[i][1] == 1 else i % 6
    for g_, l in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 1), (5, 2), (6, 3), (7, 4)):
        for i in SETS[g_]: G(n, 'lv')[i] = l
    G(n, 'pawn')[4] = G(n, 'pawn')[25] = True; G(n, 'p')[5][S('jail')] = 1; G(n, 'p')[5][S('pos')] = 9; G(n, 'p')[3][S('pos')] = 13; G(n, 'p')[4][S('pos')] = 24; G(n, 'p')[1][S('pos')] = 13; G(n, 'p')[2][S('pos')] = 31; G(n, 'p')[3][S('pard')] = 1
    put(n, 'cur', 0); put(n, 'phase', S('roll')); put(n, 'dragon', 13); send(n, 'Resume'); shot(n, 'size%dx%d' % (w, h)); space(n, 35); shot(n, 'deed%dx%d' % (w, h)); ok(n)
# ---------------- the news begins with a whole piece ----------------
for w, h in ((320, 434), (480, 274)):
    n = Newton(w, h, seed=6); seats(n, (1, 2, 2, 0, 0, 0)); put(n, 'phase', S('rest')); put(n, 'cur', 0)
    for i in range(40):
        for t in ('Brunna claims Winterspire for 280.', 'Vex passes.', 'The dragon scared the rent collector off. Sir Aldric stays free.')[:1 + i % 3]: send(n, 'Say', t)
        n.cv = ImageDraw.Draw(Image.new('L', (2000, 2000))), (0, 0); n.im = Image.new('L', (2000, 2000)); n.texts = []; send(n, 'DrawIdle', n.v('views')[S('board')], *send(n, 'Middle')); del n.cv
        got = [str(t) for t in n.texts[2:]]; log = [str(t) for t in G(n, 'log')]
        assert any(' '.join(got) == ' '.join(log[k:]) for k in range(len(log))), got
print('all good')
