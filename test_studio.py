import unittest, tempfile, json
from pathlib import Path
from unittest.mock import patch
import studio
from forgeai import build,folder
class StudioChecks(unittest.TestCase):
    def test_progress(self):
        events=[]
        with tempfile.TemporaryDirectory() as d:
            build("annual leave and benefits",folder("demos/hr/docs"),d,progress=lambda stage,x,n:events.append(x))
        self.assertEqual(events,sorted(events))
        self.assertEqual((events[0],events[-1]),(0,1))
    def test_archive(self):
        with tempfile.TemporaryDirectory() as d,patch("studio.LIB",Path(d)):
            data=studio.pack(studio.ROOT/"runs/hr")
            k=studio.save("Demo",data)
            studio.update(k,dict(studio.library()[k],name="New title",archived=True))
            self.assertTrue(studio.library()[k]["archived"])
            self.assertEqual(studio.library()[k]["name"],"New title")
            self.assertEqual(studio.unpack((Path(d)/(k+".zip")).read_bytes())[1]["cases"],len(studio.results(data,"final")))
