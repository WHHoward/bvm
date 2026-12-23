"""Synthetic-only regression checks for the bounded CSV reader and exact plot inputs."""
import csv
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import postprocess as post
from vault import Denied, identify

NAMES = ['time','I(state)','V(out)','I(unplotted)']
COLS = [NAMES[0],NAMES[2],NAMES[1]]


class CheckRows(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='bvm-row-test-')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root/'run').mkdir()
        self.raw = self.root/'run/raw.csv'
        with self.raw.open('w', newline='') as f:
            writer = csv.writer(f,quoting=csv.QUOTE_NONNUMERIC)
            writer.writerow(NAMES)
            for i in range(71):
                writer.writerow([i*1e-14, (i//10)*1e-8,
                                 (-1)**i * float('0.012345678901234567'), 0.0])
        self.raw.write_bytes(self.raw.read_bytes().rstrip(b'\r\n'))

    def checked(self, pin=None):
        return post.read_checked(self.root,'run',pin or identify(self.root,'run/raw.csv'),NAMES,COLS)

    def test_partitions_exact(self):
        ref = pd.read_csv(self.raw,float_precision='round_trip')[COLS]
        for size, workers in [(37,1),(160,2),(post.BLOCK,1)]:
            with patch.object(post,'BLOCK',size),patch.object(post,'workers',return_value=workers):
                actual=self.checked()
                self.assertEqual(list(actual),COLS)
                np.testing.assert_array_equal(actual.to_numpy().view('uint64'),
                                              ref.to_numpy().view('uint64'))

    def test_invalid_even_if_unplotted(self):
        clean=self.raw.read_bytes()
        for bad in [b'NaN',b'inf',b'0,1',b'',b'3\0',b'1e999']:
            self.raw.write_bytes(clean.rsplit(b',',1)[0]+b','+bad)
            with self.assertRaises((Denied,ValueError)):
                self.checked()

    def test_version_and_header(self):
        pin=identify(self.root,'run/raw.csv')
        self.raw.write_bytes(self.raw.read_bytes().replace(b'I(unplotted)',b'I(state)'))
        with self.assertRaises(Denied):
            self.checked(pin)
        with self.assertRaises(Denied):
            self.checked()

    def test_plateau_and_signed_zero(self):
        df=pd.DataFrame({'time':np.arange(10)*1e-14,
                         'I(state)':[0.,0.,0.,-0.,-0.,-0.,1.,1.,1.,1.],
                         'I(b)': [0.,0.,0.,0.,0.,0.,1.,2.,2.,2.]})
        for plateau,idx in [(True,[0,2,3,5,6,7,9]),(False,list(range(10)))]:
            f=self.root/('state' if plateau else 'window')
            self.assertEqual(post.export_csv(df,f,plateau),len(idx))
            values=pd.read_csv(f,dtype=np.float64,float_precision='round_trip').to_numpy()
            np.testing.assert_array_equal(values.view('uint64'),df.iloc[idx].to_numpy().view('uint64'))

    def test_half_open_common_range(self):
        data=pd.DataFrame({'time':np.arange(5)*1e-12,'V(out)':[1.,2.,3.,4.,100.]})
        groups=[dict(window_ps=w,y_group='out',signals=['V(out)']) for w in [[0,2],[2,4]]]
        post.set_ranges(data,groups)
        for g in groups:
            self.assertEqual(g['y_range'],[850.,4150.])
            self.assertEqual(g['y_unit'],'mV')


if __name__=='__main__':
    os.umask(0o077)
    unittest.main()
