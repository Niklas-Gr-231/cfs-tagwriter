# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Keep the reviewed documentation images metadata-free and release-linked."""
from pathlib import Path
import struct
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from build_distribution import release_notes,release_versions


class DemoScreenshots(unittest.TestCase):
    def test_reviewed_images_contain_pixels_only(self):
        files=list((ROOT/'docs/screenshots').glob('*.png'))
        self.assertEqual(len(files),4)
        for path in files:
            raw=path.read_bytes();self.assertEqual(raw[:8],b'\x89PNG\r\n\x1a\n')
            offset=8;kinds=[]
            while offset<len(raw):
                length=struct.unpack('>I',raw[offset:offset+4])[0]
                kind=raw[offset+4:offset+8];kinds.append(kind);offset+=12+length
            self.assertEqual(offset,len(raw))
            self.assertEqual(set(kinds),{b'IHDR',b'IDAT',b'IEND'},path.name)

    def test_readme_and_release_reference_all_four_version_pinned_images(self):
        version=release_versions()['APP_VERSION'];notes=release_notes(version)
        readme=(ROOT/'README.md').read_text(encoding='utf-8')
        for path in (ROOT/'docs/screenshots').glob('*.png'):
            self.assertIn('docs/screenshots/'+path.name,readme)
            self.assertIn('/v'+version+'/docs/screenshots/'+path.name,notes)
        self.assertIn('künstlichen Demo-Daten',notes)
