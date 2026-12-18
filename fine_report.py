"""Summarize paired run logs. Keep rejection, absence and metric failures separate."""
import json
import math
from pathlib import Path
from fine_trials import LEVELS, WIDTHS, binary, np

DIR=Path('evidence/v111')
KINDS=('v','slot','acute','hole')

def read(suite):
    pairs=[]
    expected=24 if suite in ('sensor','small') else 12
    for version in ('before','after'):
        data=[json.loads(line) for line in (DIR/f'{version}-{suite}.jsonl').read_text().splitlines()]
        if len(data)!=expected:raise ValueError(f'Incomplete {version} {suite}')
        pairs.append(data)
    for a,b in zip(*pairs):
        for key in ['fixture','n','phase','requested','sha']:
            if a[key]!=b[key]:raise ValueError(f'Unpaired {suite} {key}')
    return pairs

def table(*headers):
    print('\n|'+'|'.join(headers)+'|')
    print('|'+'---|'*len(headers))

def row(*values):
    print('|'+'|'.join(f'{v:.3f}' if isinstance(v,float) else str(v) for v in values)+'|')

def summary(data):
    print('# V1.1.1 synthetic fine-feature results')
    total=sum(len(a) for a,b in data.values())
    print(f'\n{total} paired camera frames, identical SHA-256 per pair. All geometric errors are in mm.')
    print('A frame passes only if every feature passes every applicable error check at 1 mm, the hole count matches and, for the single-notch frames, the full boundary passes.')
    table('Fixture','Frames','Before rejected','After rejected','Before passed','After passed')
    for key,(a,b) in data.items():
        row(key,len(a),*[sum('error' in x for x in cases) for cases in (a,b)],
            *[sum(bool(x.get('pass')) for x in cases) for cases in (a,b)])
    print('\n## 1250 × 500 mm control with 8 mm hole and 10 mm deep V')
    print('\nFull HD includes internal boundaries. Outer HD excludes holes. A detached tip can give a misleading full HD if it is treated as a hole. Depth and opening are measurements. Tip error is Euclidean distance.')
    for key in ('fill','direct','cut'):
        print(f'\n### {key}')
        table('px','V width','Before full HD','After full HD','Before outer HD','After outer HD',
              'After depth','After opening','After tip error','After hole HD','Result')
        for a,b in zip(*data[key]):
            f,h=[v['rings'] for v in b['rows']]
            row(a['n'],a['requested'],a['boundary_all']['rings'],b['boundary_all']['rings'],
                a['whole']['rings'],b['whole']['rings'],f['depth'],f['opening'],f['tip'],h['boundary'],
                'pass' if b['pass'] else 'fail')
    print('\n## Stage diagnosis for 2 mm V')
    print('\nDepth from the adjacent edge, measured on the binary contour, the refined trace and the fitted geometry. Source depth is the last dark pixel centre in the 4500 raster relative to the design edge. The analytic controls have no prior raster.')
    table('Fixture','px','Source depth','Binary','Old refined','Old fit','New refined','New fit','Last supported row','Old holes','New holes')
    for key in ('fill','cut','direct'):
        if key=='direct':depth='analytic'
        else:
            g,_=binary(2,key=='fill')
            depth=float(np.where(g[1500:1540,2244:2257]<145)[0].max()/3)
        for a,b in zip(*data[key]):
            if a['requested']!=2:continue
            before,after=[v['rows'][0] for v in (a,b)]
            f=next(x for x in b['warnings'] if x['kind']=='cut')
            row(key,a['n'],depth,before['extracted'].get('depth','missing'),
                *[x[k].get('depth','missing') for x in (before,after) for k in ('raw','rings')],
                f.get('observed_end_mm','inspect'),a['holes'],b['holes'])
    print('\n## Independent sensor sweep')
    print('\nSmallest tested size that passed for every returned view and every larger tested size in the main sweep. This is an empirical lower end of the passing series. Rejected views have no measurements and remain failures in the frame table. Sampling is the lower singular value at each feature, in source px/mm. Worst errors include only that passing series.')
    table('px','Views returned / tested','Feature','Local px/mm range','Min tested pass','Worst HD','Worst depth','Worst opening or diameter','Worst tip or centre')
    for n in LEVELS:
        views=[a for a in data['sensor'][1] if a['n']==n and 'rows' in a]
        for kind in KINDS:
            fields=[v for a in views for v in a['rows'] if v['kind']==kind]
            rates=[v['local'] for v in fields]
            floor=next((w for w in WIDTHS if all(v['pass'] for v in fields if v['width']>=w)),None)
            if not floor or len(fields)!=len(views)*len(WIDTHS):raise ValueError('Incomplete feature series')
            accepted=[v['rings'] for v in fields if v['width']>=floor]
            hole=kind=='hole'
            def worst(k):return max(q[k] for q in accepted)
            row(n,f'{len(views)}/8',kind,f'{min(rates):.3f}–{max(rates):.3f}',floor,worst('boundary'),
                '—' if hole else worst('depth_error'),worst('diameter_error' if hole else 'opening_error'),
                worst('center' if hole else 'tip'))
    print('\n### Feature passes out of all eight attempted poses')
    print('\nColumn headings are opening widths or hole diameters in mm. Both an absent contour and a rejected view count against the numerator. The 0.5 and 0.75 mm controls were rendered together in a separate stress sweep.')
    table('px','Feature','.5','.75',*map(str,WIDTHS))
    for n in LEVELS:
        for kind in KINDS:
            values=[]
            for w in (.5,.75,*WIDTHS):
                values.append(sum(f['pass'] for a in data['small' if w<1 else 'sensor'][1] if a['n']==n
                                  for f in a.get('rows',[]) if f['kind']==kind and f['width']==w))
            row(n,kind,*values)
    print('\n### Warnings and rejected frames')
    for key in ('sensor','small','fill','cut','direct'):
        cases=data[key][1]
        returned=[a for a in cases if 'rows' in a]
        flagged=sum(bool(a['warnings']) for a in returned)
        failed=[(a,f) for a in returned for f in a['rows'] if not f['pass']]
        nearby=sum(any(math.dist(m['position'],[f['x'],f['y']])<=11 for m in a['warnings']) for a,f in failed)
        note=(f'{nearby}/{len(failed)} failed features had a flag within 11 mm of the nominal mouth or hole centre.'
              if failed else 'No individual feature failed.')
        print(f'\n* {key} flagged {flagged}/{len(returned)} returned frames. {note}')
        for a in cases:
            if 'error' in a:print(f"  * {a['n']} phase {a['phase']} rejected. {a['error']}")
    print('\nProximity checks only associate flags with separated controls. A flag is a request to inspect the paper. It does not validate its shape or dimensions.')

if __name__=='__main__':
    summary({k:read(k) for k in ('fill','direct','cut','sensor','small')})
