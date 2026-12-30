import sys,unittest,math
from dataclasses import replace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from drive import P,G,cylinder,solve,gearbox_bench,validate,TAU

class Kinematics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.timeline=solve()
    def test_ratio(self):
        self.assertIsNone(G.ratio(0))
        for gear,value in zip([1,2,3,4,-1],[3.5,2.1,35/24,1,-3.5]):
            self.assertAlmostEqual(G.ratio(gear),value)
        for u in gearbox_bench():
            v=G.ratio(u['gear'])
            self.assertAlmostEqual(u['main'],u['input']/v if v else 0)
            self.assertLessEqual(sum(bool(u[k]) for k in ['sleeve12','sleeve34','reverse']),1)
    def test_ignition(self):
        # Just after each compression TDC.
        for i,k in enumerate((0,2,3,1)):
            row=[cylinder(i*math.pi+.0001,d) for d in range(4)]
            self.assertEqual([d for d,c in enumerate(row) if c[-1]<math.pi],[k])
            self.assertEqual(row[k][4:6],(0,0))
        self.assertAlmostEqual(cylinder(0,0)[2]-cylinder(math.pi,0)[2],86)
    def test_no_backward_flip(self):
        for a,b in zip(self.timeline,self.timeline[1:]):
            self.assertGreater(b['crank'],a['crank'])
            if b['frame']<541:self.assertGreater(b['travel'],a['travel'])
            if 579<=b['frame']<=642:self.assertLess(b['travel'],a['travel'])
            if b['gear']!=a['gear']:
                self.assertEqual(a['clutch'],1)
                self.assertEqual(b['clutch'],1)
                self.assertIn(0,[a['gear'],b['gear']])
    def test_limit_and_steering(self):
        self.assertEqual(len(self.timeline),865)
        self.assertLess(max(validate(self.timeline).values()),1e-7)
        for state in self.timeline:
            if state['k']>1.e-6:
                ro=P.wheelbase/math.tan(state['steerr'])
                ri=P.wheelbase/math.tan(state['steerl'])
                self.assertAlmostEqual(ro-ri,P.track,4)
            if state['clutch']==0:self.assertEqual(state['rpm'],state['inp'])
        self.assertEqual(max(q['frontlift'] for q in self.timeline),43)
        self.assertEqual(max(q['rearlift'] for q in self.timeline),37)
        for name in ['x','y','yaw','explode','frontlift','rearlift','wheel']:
            self.assertAlmostEqual(self.timeline[736][name],self.timeline[-1][name])
    def test_faults(self):
        for key,frame,delta in [('rl',103,.01),('rr',434,-.015),('inp',322,19),('wheel',440,10),('crank',224,.5),('rpm',114,200)]:
            rows=[q.copy() for q in self.timeline]
            rows[frame][key]+=delta
            with self.subTest(key=key),self.assertRaises(AssertionError):validate(rows)
    def test_rescale(self):
        pack=replace(P,radius=320.)
        self.assertAlmostEqual(solve(pack,224)[-1]['travel'],pack.radius*TAU,places=5)
        self.assertAlmostEqual(self.timeline[224]['travel'],300*TAU,places=5)
if __name__=='__main__':unittest.main()
