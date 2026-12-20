"""Run separately for each checkout and input. Linux process only."""
import sys, os, time, hashlib, tempfile, resource
from pathlib import Path
sys.path.insert(0,os.getcwd())

def rss():
    return int(Path('/proc/self/status').read_text().split('VmRSS:')[1].split()[0])/1024

with tempfile.TemporaryDirectory() as td:
    os.environ['FARAHAT_DATA']=td
    start=time.perf_counter()
    import app
    client=app.app.test_client()
    print('import_s %.3f idle_MiB %.1f'%(time.perf_counter()-start,rss()),flush=True)
    data=Path(sys.argv[1]).read_bytes()
    start=time.perf_counter()
    result=client.post('/upload',data=data,headers={'X-Digest':hashlib.sha256(data).hexdigest(),'X-Farahat':'1'})
    assert result.status_code==200,result.data
    job=app.jobs[result.json['job']]
    print('upload_s %.3f'%(time.perf_counter()-start),flush=True)
    while job['state'] not in ('done','error','references') and time.perf_counter()-start<90:
        time.sleep(.025)
    print('total_s %.3f peak_MiB %.1f'%(time.perf_counter()-start,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),job['state'],job.get('reason'),len(job['ids']))
