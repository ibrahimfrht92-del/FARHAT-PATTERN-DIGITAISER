"""Ordered, acyclic length rules for straight exterior spans. Explicit recompute only."""
import math
from copy import deepcopy
from curves import flatten
from geometry import evaluate
from cad_geometry import validate_path


def preview(piece,rules):
    if (piece.get('calibration') or {}).get('units')=='px' or not piece.get('paths'):
        raise ValueError('Set sizes first / حدد المقاسات أولاً')
    if not isinstance(rules,list) or not 1<=len(rules)<=64:
        raise ValueError('Use 1–64 rules / أدخل من ١ إلى ٦٤ علاقة')
    paths=deepcopy(piece['paths'])
    nodes=paths[0]
    size=len(nodes)
    by_edge={}
    for rule in rules:
        i=rule['edge']
        if (type(i)!=int or not 0<=i<size or i in by_edge or nodes[i]['k']!='L'
                or nodes[(i+1)%size]['k']!='L'):
            raise ValueError('Choose distinct straight edges followed by lines / اختر أضلاعاً مستقيمة مختلفة تليها خطوط')
        by_edge[i]=rule
    lengths={}
    def solve(i,stack):
        if type(i)!=int or not 0<=i<size or i in stack:
            raise ValueError('Circular or missing reference / مرجع دائري أو غير موجود')
        if i in lengths:
            return lengths[i]
        if i not in by_edge:
            return piece['metrics']['segments'][0][i]['length']
        rule=by_edge[i]
        a,b=rule.get('factor',0),rule.get('add',0)
        if not all(type(x) in (float,int) and math.isfinite(x) and abs(x)<=10000 for x in (a,b)):
            raise ValueError('Invalid length inputs / راجع القيم')
        length=b if not a else a*solve(rule['source'],stack|{i})+b
        if not .01<=length<=10000:
            raise ValueError('Length outside limits / الطول خارج النطاق')
        lengths[i]=length
        return length
    for i in by_edge:
        solve(i,set())
    if len(by_edge)==size:
        raise ValueError('Keep a free closing edge / اترك ضلع إغلاق حرًا')
    start=next(i for i in range(size) if i not in by_edge)
    original=piece['paths'][0]
    for step in range(1,size):
        i=(start+step)%size
        if i not in lengths:
            continue
        j=(i+1)%size
        p,q=original[i]['p'],original[j]['p']
        ratio=lengths[i]/math.dist(p,q)
        nodes[j]['p']=[v+(q[k]-p[k])*ratio for k,v in enumerate(nodes[i]['p'])]
    validate_path(nodes,True)
    proposal=dict(piece,paths=paths,rings=[flatten(p) for p in paths],reviewed=False,physical={})
    result=evaluate(proposal)
    for i,rule in by_edge.items():
        if rule.get('factor') and abs(result['segments'][0][rule['source']]['length']*rule['factor']+
                                     rule.get('add',0)-lengths[i])>1e-6:
            raise ValueError('Dependent geometry moved the reference / تغيّر الضلع المرجعي، اختر مرجعًا ثابتًا')
    return dict(paths=paths,rings=proposal['rings'],width=result['width'],height=result['height'])
