"""Compare against an optional git show bb06d73:cutting_layout.py in PYTHONPATH."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import cutting_layout
piece=dict(id='bolster',meta=dict(requiredQty=2,grainRule='half'),rings=[[[0,0],[90,0],[90,20],[20,20],[20,60],[0,60]]],
           archived=False,metrics=dict(validation=dict(contour=True)))
case=dict(width=125,machine=125,length=250,margin=5,gap=5,rows=[],auto=True)
def run(module):
    start=time.perf_counter()
    result=module.layout([piece],case)
    assert result['valid']
    print(module.__name__,result['used'],round(result['utilization'],2),round((time.perf_counter()-start)*1000,2),'ms')
    return result
if __name__=='__main__':
    if '--baseline' in sys.argv:
        import prior_layout
        assert run(prior_layout)['used']==135
    current=run(cutting_layout)
    assert current['used']==70
    assert run(cutting_layout)['rows']==current['rows']
