import unittest,subprocess,shutil,tempfile
from pathlib import Path
import cv2
import numpy as np
from exports import export


@unittest.skipUnless(shutil.which('pdftoppm'),'Poppler')
class Scales(unittest.TestCase):
    def test_y(self):
        rings=[[[0,0],[85,0],[85,65],[0,65]]]
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'page'
            for fmt in ('pdf','a4','a3'):
                pdf=export(dict(rings=rings,raw=rings),fmt)
                subprocess.run(['pdftoppm','-singlefile','-r','101.6','-gray','-',str(path)],input=pdf,check=True,stderr=subprocess.PIPE)
                pixels=cv2.imread(str(path)+'.pgm',0)
                col=8 if fmt=='pdf' else 28
                region=pixels[:,col-1:col+2].min(axis=1)
                if fmt!='pdf':
                    region=region[-640:-160]
                y=np.where(region<225)[0]
                self.assertAlmostEqual((y.max()-y.min())/4,100,delta=.5)
