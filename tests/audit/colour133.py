import tempfile
from pathlib import Path
from editor_v131 import main

def scenario(page):
    page.goto('http://127.0.0.1:18731')
    page.locator('nav').get_by_role('button',name='New digitization').click()
    import base64
    content=page.evaluate("""()=>{
      const canvas=document.createElement('canvas')
      canvas.width=480
      canvas.height=800
      const ctx=canvas.getContext('2d')
      const fill=ctx.createLinearGradient(0,0,480,0)
      fill.addColorStop(0,'#777')
      fill.addColorStop(1,'#eee')
      ctx.fillStyle=fill
      ctx.fillRect(0,0,480,800)
      ctx.fillStyle='#efde98'
      ctx.fillRect(100,100,200,600)
      return canvas.toDataURL().split(',')[1]
    }""")
    page.locator('#files').set_input_files(dict(name='yellow.png',mimeType='image/png',buffer=base64.b64decode(content)))
    page.locator("#queue > section").first.wait_for()
    # Wait for a nonempty response and a terminal state, not a truthy JS promise.
    for _ in range(120):
        jobs=page.request.get('http://127.0.0.1:18731/jobs').json()
        if jobs and all(j['state'] in ('done','error') for j in jobs.values()):
            break
        page.wait_for_timeout(250)
    else:
        raise AssertionError('Extraction did not complete within the polling budget')
    job=list(jobs.values())[-1]
    print(job['state'],job.get('reason'))
    assert job['state']=='done'
    page.get_by_text('Edit piece 1').first.click()
    page.locator('#cad').wait_for()
    assert abs(page.evaluate('part.metrics.width')-200)<2

if __name__=='__main__':
    main(scenario)
