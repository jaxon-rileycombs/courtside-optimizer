"""Explainable scouting MILP. No predictive performance claims or live feeds."""
import csv
import itertools
import math
from pathlib import Path

ATTRS = ('shooting', 'creation', 'security', 'perimeter', 'interior', 'rebounding')
PROFILES = {
    'Balanced': (1, 1, 1, 1, 1, 1),
    'Pressure defense': (1, 2, 3, 1, 1, 1),
    'Interior scoring and rebounding': (1, 1, 1, 1, 3, 3),
    'Perimeter shooting': (1, 1, 1, 3, 1, 1),
    'Spacing response to size': (3, 2, 1, 1, 1, 1),
}

def load_roster(path=None):
    path = path or Path(__file__).parent / 'data' / 'players.csv'
    with open(path, newline='') as f:
        rows = list(csv.DictReader(f))
    for p in rows:
        for k in (*ATTRS, 'handler', 'big', 'available', 'minutes_cap', 'minutes_played', 'prior_run', 'prior_rest', 'fouls'):
            p[k] = int(p[k])
    return rows

def settings(**updates):
    c = dict(stints=8, duration=2, max_run=3, min_rest=1, min_shooters=2,
             continuity=1.5, locks=[], exclusions=[], weights=dict(zip(ATTRS, PROFILES['Balanced'])))
    c.update(updates)
    return c

def validate(players, c):
    if len(players) < 5 or len({p['id'] for p in players}) != len(players):
        raise ValueError('Need at least five players with unique IDs.')
    for k in ('stints', 'duration', 'max_run', 'min_rest', 'min_shooters'):
        if not isinstance(c[k], int) or c[k] < (0 if k == 'min_shooters' else 1):
            raise ValueError(f'{k} must be an integer in the allowed range.')
    if c['stints'] > 12 or c['min_shooters'] > 5:
        raise ValueError('Use at most 12 stints and five required shooters.')
    if not math.isfinite(c['continuity']) or c['continuity'] < 0:
        raise ValueError('Continuity penalty must be finite and nonnegative.')
    w = c['weights']
    if set(w) != set(ATTRS) or any(not math.isfinite(v) or v < 0 for v in w.values()) or sum(w.values()) <= 0:
        raise ValueError('Provide six nonnegative finite weights with positive total.')
    ids = {p['id'] for p in players}
    if (set(c['locks']) | set(c['exclusions'])) - ids:
        raise ValueError('Unknown locked or excluded player ID.')
    for p in players:
        for a in ATTRS:
            if not math.isfinite(p[a]) or not 1 <= p[a] <= 10:
                raise ValueError(f"{p['id']}: ratings must be between 1 and 10.")
        for k in ('handler', 'big', 'available'):
            if p[k] not in (0, 1):
                raise ValueError(f'{k} must be 0 or 1.')
        for k in ('minutes_cap', 'minutes_played', 'prior_run', 'prior_rest', 'fouls'):
            if not isinstance(p[k], int) or p[k] < 0:
                raise ValueError(f'{k} must be a nonnegative integer.')
        if p['minutes_played'] > p['minutes_cap'] or p['prior_run'] * p['prior_rest'] or not (p['prior_run'] or p['prior_rest']):
            raise ValueError(f"{p['id']}: inconsistent minutes or play/rest history.")
        if p['prior_run'] * c['duration'] > p['minutes_played']:
            raise ValueError(f"{p['id']}: current playing streak exceeds actual minutes played.")
    current = sum(p['prior_run'] > 0 for p in players)
    if current not in (0, 5):
        raise ValueError('Current lineup must contain exactly five players, or zero for pregame.')

def scores(players, c):
    total = sum(c['weights'].values())
    return {p['id']: sum(c['weights'][a] * p[a] for a in ATTRS) / total for p in players}

def usable(p, c):
    return bool(p['available'] and p['fouls'] < 5 and p['id'] not in c['exclusions'])

def lineup_ok(lineup, players, c):
    ps = [p for p in players if p['id'] in lineup]
    return (len(ps) == 5 and all(usable(p, c) and p['minutes_cap'] - p['minutes_played'] >= c['duration']
            and p['prior_run'] < c['max_run']
            and (p['prior_run'] > 0 or p['prior_rest'] >= c['min_rest']) for p in ps)
            and set(c['locks']) <= set(lineup) and sum(p['handler'] for p in ps) >= 1
            and sum(p['big'] for p in ps) >= 1
            and sum(p['shooting'] >= 7 for p in ps) >= c['min_shooters'])

def enumerate_lineups(players, c):
    """Independent exact benchmark of next-stint feasibility; no Gurobi calls."""
    validate(players, c)
    s = scores(players, c)
    result = [dict(players=list(q), score=sum(s[i] for i in q))
              for q in itertools.combinations([p['id'] for p in players], 5) if lineup_ok(q, players, c)]
    return sorted(result, key=lambda r: (-r['score'], r['players']))

def optimize(players, c, single=False):
    validate(players, c)
    import gurobipy as gp
    from gurobipy import GRB
    env = gp.Env(empty=True)
    env.setParam('OutputFlag', 0)
    env.start()
    try:
        with gp.Model('basketball', env=env) as m:
            m.Params.TimeLimit = 30
            m.Params.MIPGap = 0
            m.Params.Threads = 1
            n = 1 if single else c['stints']
            ids = [p['id'] for p in players]
            x = m.addVars(ids, range(n), vtype=GRB.BINARY, name='on')
            enter = m.addVars(ids, range(n), vtype=GRB.BINARY, name='enter')
            leave = m.addVars(ids, range(n), vtype=GRB.BINARY, name='leave')
            for t in range(n):
                m.addConstr(gp.quicksum(x[i, t] for i in ids) == 5, name=f'five_stint_{t}')
                for role in ('handler', 'big'):
                    m.addConstr(gp.quicksum(p[role] * x[p['id'], t] for p in players) >= 1, name=f'{role}_stint_{t}')
                m.addConstr(gp.quicksum(x[p['id'], t] for p in players if p['shooting'] >= 7) >= c['min_shooters'], name=f'shooters_stint_{t}')
            for p in players:
                i = p['id']
                for t in range(n):
                    if not usable(p, c):
                        m.addConstr(x[i, t] == 0, name=f'unavailable_{i}_{t}')
                    prev = x[i, t-1] if t else int(p['prior_run'] > 0)
                    m.addConstr(enter[i,t] >= x[i,t] - prev)
                    m.addConstr(enter[i,t] <= x[i,t])
                    m.addConstr(enter[i,t] <= 1-prev)
                    m.addConstr(leave[i,t] >= prev - x[i,t])
                    m.addConstr(leave[i,t] <= prev)
                    m.addConstr(leave[i,t] <= 1-x[i,t])
                    for k in range(t, min(n, t+c['min_rest'])):
                        m.addConstr(x[i,k] <= 1-leave[i,t], name=f'rest_{i}_{t}_{k}')
                    # Every L+1-stint window contains at least one bench stint.
                    start = t-c['max_run']
                    past_on = sum(1 for j in range(start, 0) if -p['prior_run'] <= j < 0)
                    m.addConstr(gp.quicksum(x[i,k] for k in range(max(0,start),t+1)) + past_on <= c['max_run'], name=f'max_run_{i}_{t}')
                    if not p['prior_run'] and t < c['min_rest']-p['prior_rest']:
                        m.addConstr(x[i,t] == 0, name=f'carry_rest_{i}_{t}')
                m.addConstr(c['duration'] * gp.quicksum(x[i,t] for t in range(n)) <= p['minutes_cap']-p['minutes_played'], name=f'minutes_{i}')
            for i in c['locks']:
                m.addConstr(x[i,0] == 1, name=f'next_lineup_lock_{i}')
            s = scores(players, c)
            raw = gp.quicksum(c['duration'] * s[i] * x[i,t] for i in ids for t in range(n))
            # Pregame initial selections are not substitutions.
            has_current = any(p['prior_run'] for p in players)
            counted_t = range(n) if has_current else range(1,n)
            changes = gp.quicksum(enter[i,t] for i in ids for t in counted_t)
            m.setObjective(raw if single else raw-c['continuity']*changes, GRB.MAXIMIZE)
            m.optimize()
            if m.Status == GRB.INFEASIBLE:
                m.computeIIS()
                return dict(status='INFEASIBLE', conflicts=[a.ConstrName for a in m.getConstrs() if a.IISConstr])
            if m.Status != GRB.OPTIMAL:
                return dict(status='UNSUCCESSFUL', solver_status=m.Status,
                            message='No certified optimal plan returned. Adjust inputs or solve limits.')
            lineups = [[i for i in ids if x[i,t].X > .5] for t in range(n)]
            result = dict(status='OPTIMAL', lineups=lineups, raw_score_minutes=raw.getValue(),
                          objective=m.ObjVal, entrants=int(round(changes.getValue())),
                          minutes={i: c['duration'] * sum(i in q for q in lineups) for i in ids})
            check_plan(players, c, result)
            return result
    finally:
        env.dispose()

def check_plan(players, c, result):
    """Independent business-rule audit using streak simulation, not MILP equations."""
    run = {p['id']: p['prior_run'] for p in players}
    rest = {p['id']: p['prior_rest'] for p in players}
    used = {p['id']: 0 for p in players}
    for t, q in enumerate(result['lineups']):
        assert len(q) == len(set(q)) == 5
        ps = [p for p in players if p['id'] in q]
        assert len(ps) == 5
        assert sum(p['handler'] for p in ps) >= 1 and sum(p['big'] for p in ps) >= 1
        assert sum(p['shooting'] >= 7 for p in ps) >= c['min_shooters']
        if t == 0:
            assert set(c['locks']) <= set(q)
        for p in players:
            i = p['id']
            if i in q:
                assert usable(p,c)
                assert run[i] > 0 or rest[i] >= c['min_rest']
                run[i] += 1
                rest[i] = 0
                used[i] += c['duration']
                assert run[i] <= c['max_run']
                assert used[i] + p['minutes_played'] <= p['minutes_cap']
            else:
                rest[i] += 1
                run[i] = 0
    assert used == result['minutes']
    assert sum(used.values()) == 5 * len(result['lineups']) * c['duration']
    s = scores(players,c)
    raw = sum(c['duration']*sum(s[i] for i in q) for q in result['lineups'])
    assert abs(raw-result['raw_score_minutes']) < 1e-6
    return True

def advance(players, lineup, duration):
    """Commit one ACTUAL completed stint; never automatically commit a planned stint."""
    import copy
    rows = copy.deepcopy(players)
    for p in rows:
        if p['id'] in lineup:
            p['minutes_played'] += duration
            p['prior_run'] += 1
            p['prior_rest'] = 0
        else:
            p['prior_rest'] += 1
            p['prior_run'] = 0
    return rows
