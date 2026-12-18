import unittest

import cv2 as cv
import numpy as np

from alternative_calibration import grid_proposal, rectify_alternative


class AlternativeCalibration(unittest.TestCase):
    def setUp(self):
        self.gray=np.zeros((720, 1000),np.uint8)

    def test_manual_perspective_units_and_holdout(self):
        photo=np.float32([[70,60],[896,85],[925,620],[54,634]])
        reference=np.float32([[0,0],[40,0],[40,28],[0,28]])
        inverse=cv.getPerspectiveTransform(reference,photo)
        held=np.float32([[[7,5],[18,21],[33,14]]])
        measured=cv.perspectiveTransform(held,inverse)[0]
        options=dict(width=40,height=28,units='cm',
                     fit=np.c_[photo,reference].tolist(),checks=np.c_[measured,held[0]].tolist())
        result,report=rectify_alternative(self.gray,'manual',options)
        self.assertEqual(report['board'],dict(width=400,height=280))
        self.assertLess(report['check_max'],.001)
        self.assertGreater(result.shape[0],500)
        options['checks'][0][2]+=.5
        with self.assertRaisesRegex(ValueError,'residual'):
            rectify_alternative(self.gray,'manual',options)

    def test_grid_proposal_requires_regular_spacing_and_explicit_pitch(self):
        for x in range(160,881,120):
            cv.line(self.gray,(x,100),(x,580),255,2)
        for y in range(100,581,120):
            cv.line(self.gray,(160,y),(880,y),255,2)
        suggestion=grid_proposal(self.gray)
        self.assertIsNotNone(suggestion)
        self.assertEqual((suggestion['width'],suggestion['height']),(6,4))
        suggestion.update(units='in',spacing=0)
        with self.assertRaisesRegex(ValueError,'spacing'):
            rectify_alternative(self.gray,'grid',suggestion)
        self.assertIsNone(grid_proposal(np.zeros_like(self.gray)))

    def test_scale_requires_explicit_confirmation(self):
        options=dict(width=200,height=150,units='mm',
                     fit=[[50,50,0,0],[450,350,200,150]],
                     checks=[[150,150,50,50],[350,250,150,100]])
        with self.assertRaisesRegex(ValueError,'already rectified'):
            rectify_alternative(self.gray,'scale',options)
        _,report=rectify_alternative(self.gray,'scale',dict(options,already_rectified=True))
        self.assertEqual(report['method'],'scale')
        self.assertLess(report['check_max'],.001)

    def test_free_retains_pixels(self):
        image,report=rectify_alternative(self.gray,'free',{})
        self.assertIs(image,self.gray)
        self.assertEqual(report['units'],'px')
        self.assertEqual(report['warnings'],['unscaled'])
