import unittest,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tools'))
from mock_host import Host,Lines,encode,validator
class Simulator(unittest.TestCase):
    def setUp(self):
        self.examples=list(Lines().feed((root/'docs/examples.ndjson').read_bytes()))
        self.host=Host()
        self.host.process(self.examples[0])
    def test_vectors(self):
        self.assertEqual(len(self.examples),9)
        for ex in self.examples:self.assertEqual(list(Lines().feed(encode(ex))),[ex])
    def test_lost_ack(self):
        h=self.host
        cmd=self.examples[3]|dict(session=h.session)
        h.drop=True
        self.assertEqual(len(h.process(cmd)),1)
        self.assertEqual(h.process(cmd),[])
        self.assertEqual(h.state['volume_db_x10'],-320)
        h.state_first=True
        self.assertEqual(h.process(cmd|dict(seq=2))[0]['type'],'state')
        h.process(self.examples[0])
        self.assertEqual(h.process(cmd|dict(seq=3)),[])
    def test_bounded(self):
        frame=encode(self.examples[1])
        p=Lines()
        for data in [b'z'*700+frame,frame.replace(b'1,',b'1.0,'),b'{"v":2,'+frame[1:],b'\xff\n',b'{}\r\n']:
            self.assertFalse(list(p.feed(data)))
        for i in range(200):
            self.assertFalse(list(p.feed(b'z'*512)))
            self.assertLessEqual(len(p.b),513)
        self.assertEqual(list(p.feed(b'\n'+frame)),[self.examples[1]])
    def test_safety(self):
        h=self.host
        cmd=self.examples[3]|dict(session=h.session)
        for k in [-50,1,0,False]:self.assertFalse(validator.is_valid(cmd|dict(delta_db_x10=k)))
        h.edit(volume_db_x10=-105)
        h.process(cmd|dict(delta_db_x10=20));self.assertEqual(h.state['volume_db_x10'],-100)
        h.edit(standby=True)
        self.assertEqual(h.process(cmd|dict(seq=2))[0]['result'],'unavailable')
        self.assertFalse(h.state['muted'])
if __name__=='__main__':unittest.main()
