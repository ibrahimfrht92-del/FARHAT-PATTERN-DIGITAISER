import unittest,tempfile,subprocess,shutil,re
from pathlib import Path
from exports import export
from calibration import board,default,detect,cv
@unittest.skipUnless(shutil.which('pdfinfo') and shutil.which('pdftoppm'),'Poppler required')
class Print(unittest.TestCase):
    def test_physical_pages(self):
        with tempfile.TemporaryDirectory() as t:
            pdf=Path(t)/'test.pdf'
            p=[[(0,0),(1250,0),(1250,500),(0,500)]]
            for fmt,w,h,n in [('board',1500,1500,1),('pdf',1260,525,1),('a4',210,297,14),('a3',297,420,10)]:
                pdf.write_bytes(board(default,'pdf') if fmt=='board' else export(dict(rings=p,raw=p),fmt))
                metadata=subprocess.check_output(['pdfinfo',str(pdf)]).decode()
                W,H=map(float,re.search(r'Page size:\s+([.0-9]+) x ([.0-9]+)',metadata).groups())
                self.assertAlmostEqual(W*25.4/72,w,delta=.01)
                self.assertAlmostEqual(H*25.4/72,h,delta=.01)
                self.assertEqual(int(re.search(r'Pages:\s+(\d+)',metadata)[1]),n)
                if fmt in ('board','pdf'):
                    subprocess.run(['pdftoppm','-singlefile','-r','50.8','-gray',str(pdf),str(pdf)],check=True,stderr=subprocess.DEVNULL)
                    image=cv.imread(str(pdf)+'.pgm',0)
                    if fmt=='board': self.assertEqual(len(detect(image)),12)
                    else:
                        from numpy import where
                        xx=where(image[400]<230)[0]
                        self.assertAlmostEqual((xx.max()-xx.min())/2,1250,delta=1)
                        rule=where(image[1022:1029].min(axis=0)<230)[0]
                        length=(rule.max()-rule.min())/2
                        print('Full-size PDF rasterized ruler mm',length)
                        self.assertAlmostEqual(length,100,delta=1)
