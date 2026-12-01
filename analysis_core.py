import math, random
from itertools import combinations

QUESTIONS = [
 ('대화 방식','이야기를 이끄는 편','상대 이야기를 듣는 편'),
 ('계획 성향','미리 계획하는 편','즉흥적으로 정하는 편'),
 ('여가 스타일','활동적인 활동','조용한 감상 활동'),
 ('모임 규모','여러 명이 함께','소수 인원'),
 ('새로운 경험','새로운 것을 시도','익숙한 것을 즐김'),
 ('의견 조율','먼저 의견을 말함','충분히 듣고 정리함'),
 ('유머 스타일','활발한 농담','잔잔한 유머'),
 ('공동 활동','목표를 정하고 진행','과정 자체를 즐김')]

def eligible(r): return sum(x!='*' for x in r['pref'])>=2

def score(a,b):
    def ratio(p,o):
        v=[x==y for x,y in zip(p,o) if x!='*']
        return sum(v)/len(v) if v else 0
    return 50*(ratio(a['pref'],b['own'])+ratio(b['pref'],a['own']))

def stats(xs):
    if not xs:return dict(n=0,mean=None,sd=None)
    m=sum(xs)/len(xs)
    return dict(n=len(xs),mean=round(m,3),sd=round(math.sqrt(sum((x-m)**2 for x in xs)/len(xs)),3))

def analyze(rows, seed=20261201, repeats=500, minimum=20):
    good=[r for r in rows if eligible(r)]
    if len(good)<minimum:raise ValueError(f'유효 응답 {minimum}개 이상 필요합니다.')
    if len(good)>1000:raise ValueError('유효 응답 1000개 한도입니다.')
    rng=random.Random(seed);rng.shuffle(good)
    edges=sorted(((score(a,b),a['id'],b['id']) for a,b in combinations(good,2)),key=lambda x:x[0],reverse=True)
    result={r['id']:('insufficient',None) for r in rows}
    result.update({r['id']:('unpaired',None) for r in good})
    chosen=[];used=set()
    for s,a,b in edges:
        if a not in used and b not in used:
            used.update((a,b));chosen.append(s)
            # No partner IDs or linking codes are retained.
            result[a]=('paired',s);result[b]=('paired',s)
    means=[];baseline=[]
    for _ in range(repeats):
        p=good[:];rng.shuffle(p);ss=[score(p[i],p[i+1]) for i in range(0,len(p)-1,2)]
        means.append(sum(ss)/len(ss));baseline.extend(ss)
    return result,dict(random=stats(baseline),random_means=stats(means),recommended=stats(chosen),eligible=len(good),possible_pairs=len(edges),repetitions=repeats,seed=seed)
