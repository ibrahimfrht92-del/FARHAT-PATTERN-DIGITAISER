from editor_d import Workspace
from editor_v131 import main
from pathlib import Path
import os

def scenario(p):
    p.goto('http://127.0.0.1:18731')
    p.locator('.hero button[onclick="newManualPattern()"]').click()
    work=Workspace(p)
    work.draw('rectangle',[(0,0),(125,50)])
    p.locator('#cad-visible').wait_for(state='attached')
    p.get_by_text('Preview allowance').click()
    p.locator('dialog input').fill('0.5')
    p.locator('dialog svg polygon').first.wait_for(state='attached')
    p.screenshot(path=Path(os.environ['SCREEN_DIR'])/'allowance.png')
    p.locator('dialog button[value="apply"]').click()
    p.locator("dialog").wait_for(state="detached")
    assert work.saved()['offset']==5
    p.locator('#review-drawing').click()
    p.once('dialog',lambda d:d.accept())
    p.get_by_text('Approve outline and check export eligibility').click()
    p.locator('#review-text').filter(has_text='Digital export allowed').wait_for()
    print('PASS signed dialog and approval')

if __name__=='__main__':
    main(scenario)
