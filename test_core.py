import unittest,tempfile,core,sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta
class Rental(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        core.DB=tmp.name+'/test.db'
        core.init()
        self.now=datetime(2026,12,5,8,tzinfo=core.KH)
    def reserve(self):
        return core.run('reserve',self.now,vehicle=1,start='2026-12-05T09:00',finish='2026-12-06T09:30')
    def test_approval(self):
        with self.assertRaises(ValueError):self.reserve()
    def test_race(self):
        core.run('approve',vehicle=1)
        def attempt(i):
            try:self.reserve();return 1
            except sqlite3.IntegrityError:return 0
        with ThreadPoolExecutor(4) as pool:self.assertEqual(sum(pool.map(attempt,range(4))),1)
    def test_return(self):
        core.run('approve',vehicle=1)
        r=self.reserve()['rental'][0]
        self.assertEqual((r['status'],r['total']),('ST-01',2400))
        args=dict(ref=r['ref'],confirmed=True)
        with self.assertRaises(ValueError):core.run('return',cents=0,**args)
        core.run('pickup',cents=1000,**args)
        r=core.run('return',cents=0,**args)['rental'][0]
        self.assertEqual((r['status'],r['total']-r['paid']),('ST-04',1400))
    def test_limits(self):
        for lead,hours in [(0,24),(31*24,24),(1,23),(1,721),(1.25,24)]:
            a=self.now+timedelta(hours=lead)
            with self.assertRaises(ValueError):core.quote(a,a+timedelta(hours=hours),100,self.now)
    def test_adjacent(self):
        core.run('approve',vehicle=1)
        self.reserve()
        self.assertEqual(len(core.run('reserve',self.now,vehicle=1,start='2026-12-06T09:30',finish='2026-12-07T09:30')['rental']),2)
