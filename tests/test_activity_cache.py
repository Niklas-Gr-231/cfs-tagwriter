# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from cfs_registry import ProfileRegistry,RegistryError
from cfs_progress import show_activity


class RegistryCache(unittest.TestCase):
    def test_unchanged_properties_do_not_reread_or_leak_mutable_state(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'registry.json'
            path.write_text(json.dumps({'schema_version':1,'profiles':[],'printer':{'name':'One'}}))
            registry=ProfileRegistry(path)
            with patch.object(Path,'read_text',side_effect=AssertionError('Unchanged file was read again')):
                for _ in range(50):
                    self.assertEqual(registry.printer['name'],'One')
                    self.assertEqual(registry.sync_source,'local_profiles')
                registry.printer['name']='Mutation'
                registry._load()['printer']['name']='Mutation'
                self.assertEqual(registry.printer['name'],'One')

    def test_edit_atomic_replacement_corruption_and_deletion_are_seen_immediately(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'registry.json'
            def write(target,name):target.write_text(json.dumps({'schema_version':1,'profiles':[],'printer':{'name':name}}))
            write(path,'One');registry=ProfileRegistry(path)
            before=path.stat();write(path,'Two');os.utime(path,ns=(before.st_atime_ns,before.st_mtime_ns+10000000))
            self.assertEqual(registry.printer['name'],'Two')
            other=path.with_suffix('.tmp');write(other,'Three');other.replace(path)
            self.assertEqual(registry.printer['name'],'Three')
            path.write_text('{broken')
            with self.assertRaises(RegistryError):registry.printer
            path.unlink()
            with self.assertRaises(RegistryError):registry.printer


class Activity(unittest.TestCase):
    def test_initial_indeterminate_bar_is_started_and_real_counts_stop_animation(self):
        from unittest.mock import Mock
        bar=Mock();bar.cget.return_value='indeterminate'
        show_activity(bar,{'phase':'Connect'})
        bar.start.assert_called_once_with(25)
        show_activity(bar,{'current':4,'total':10})
        bar.stop.assert_called_once()
        bar.configure.assert_called_with(mode='determinate',maximum=10,value=4)

    def test_unknown_count_switches_back_to_activity(self):
        from unittest.mock import Mock
        bar=Mock();bar.cget.return_value='determinate'
        show_activity(bar,{'phase':'SSH'})
        bar.configure.assert_called_with(mode='indeterminate',maximum=100,value=0)
        bar.start.assert_called_once_with(25)


if __name__=='__main__':unittest.main()
