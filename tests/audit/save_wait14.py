"""Exercise numeric construction with a pending previous write."""
from editor_v131 import main
from editor_d import Workspace


def scenario(page):
    page.goto('http://127.0.0.1:18731')
    page.locator('.hero button[onclick="newManualPattern()"]').click()
    work=Workspace(page)
    work.draw('rectangle',[(0,0),(100,80)])
    page.locator('#cad-visible').wait_for(state='attached')
    page.evaluate("""()=>{
      const original=window.fetch
      window.fetch=async (...args)=>{
        const result=await original(...args)
        if(args[0]==='/api/save')await new Promise(resolve=>setTimeout(resolve,850))
        return result
      }
    }""")
    work.draw('line',[(1,1),(2,2)])
    work.draw('line',[(3,3),(4,4)])
    saved=work.saved()
    assert len(saved['construction'])==2, len(saved['construction'])
    print('PASS consecutive numeric drawing with delayed save')


if __name__=='__main__':
    main(scenario)
