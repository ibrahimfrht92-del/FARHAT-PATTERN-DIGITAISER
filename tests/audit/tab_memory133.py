"""Controlled close/reopen sequence. Measure live Chromium documents, not just heap."""
from editor_v131 import main
from editor_d import Workspace

def scenario(page):
    page.goto('http://127.0.0.1:18731')
    page.locator('.hero button[onclick="newManualPattern()"]').click()
    session=page.context.new_cdp_session(page)
    work=Workspace(page)
    def measure(label):
        page.wait_for_timeout(500)
        session.send("Runtime.discardConsoleEntries")
        session.send('HeapProfiler.collectGarbage')
        counters=session.send('Memory.getDOMCounters')
        heap=session.send('Runtime.getHeapUsage')['usedSize']
        print(label,counters,round(heap/1048576,3),'JS MiB')
    work.draw('rectangle',[(0,0),(40,20)])
    page.evaluate('async()=>{await chain; if(!part.id)throw Error("no saved pattern")}')
    original=work.saved()['id']
    measure('baseline')
    for i in range(3):
        for _ in range(4):
            page.keyboard.press('Control+n')
            work.draw('rectangle',[(1,1),(21,31)])
            page.evaluate('async()=>{await chain; if(!part.id)throw Error("no saved pattern")}')
        assert page.evaluate('parked.length')==4
        measure('5 active and parked')
        for _ in range(4):
            page.keyboard.press('Control+w')
        assert page.evaluate('parked.length')==0 and work.saved()['id']==original
        measure('1 remaining')
    print('PASS all parked references removed and original still active')

if __name__=='__main__':
    main(scenario)
