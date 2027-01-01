import os, tempfile, unittest
from pathlib import Path
from PIL import Image

class Metadata:
    def __init__(self, values):
        self.values = values
    def get_ifd(self, tag):
        assert tag == 34853
        return self.values

class PlacesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        global app
        from unittest.mock import patch
        with patch.dict(os.environ, {'LOCALAPPDATA': self.tmp.name}):
            import app
        self.original_cache = app.cache
        app.cache = self.root / "cache"
        app.cache.mkdir()

    def tearDown(self):
        app.cache = self.original_cache
        app.items.clear()

    def test_coordinates(self):
        values = {1:b"N", 2:(10,30,0), 3:"W", 4:(20,15,0)}
        self.assertEqual(app.gps(Metadata(values)), [10.5,-20.25])
        for bad in [(91,0,0), (1,60,0), (0,0,60)]:
            self.assertIsNone(app.gps(Metadata(values | {2:bad})))
        self.assertIsNone(app.gps(Metadata({})))
        self.assertIsNone(app.gps(Metadata(values | {2:(0,0,0),4:(0,0,0)})))

    def test_recursive_scan_and_preview(self):
        folder = self.root / "photos"
        sub = folder / "album"
        sub.mkdir(parents=True)
        image = Image.new("RGB",(100,80),"navy")
        image.save(folder / "one.jpg")
        source = sub / "two.png"
        image.save(source)
        before = source.read_bytes()
        (folder / "broken.jpg").write_bytes(b"invalid")
        app.scan(folder,False)
        self.assertEqual(len(app.items),1)
        app.scan(folder,True)
        self.assertEqual(len(app.items),2)
        self.assertEqual(app.state["errors"],1)
        entry = next(d for d in app.items.values() if d["album"]=="album")
        self.assertIsNone(entry["gps"])
        self.assertTrue(app.preview(entry,True).startswith(b"\xff\xd8"))
        self.assertEqual(source.read_bytes(),before)

if __name__ == '__main__':
    unittest.main()
