# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Check actual startup animation and UI heartbeat during slow backend loading."""
import json,os,sys,tempfile,time,subprocess
from pathlib import Path
from unittest.mock import patch
import tkinter as tk

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'app/creality-cfs-writer'),str(ROOT/'app/creality-cfs-cloud')]
import cfs_writer
from cfs_startup import StartupScreen

original_import=cfs_writer.importlib.import_module
original_screen=StartupScreen.__init__
original_app=cfs_writer.make_application
screens=[];heartbeats=[];errors=[];built=[]
def slow_import(name):
    if name=='cfs_codec':time.sleep(.45)
    return original_import(name)
def screen(self,*args):
    original_screen(self,*args);screens.append(self)
    self.root.report_callback_exception=lambda *exc:errors.append(exc)
    def beat():
        if self.window.winfo_exists():
            heartbeats.append(float(self.bar.cget('value')))
            self.root.after(30,beat)
    self.root.after(30,beat)
    if '--screenshots' in sys.argv:
        path=Path(sys.argv[sys.argv.index('--screenshots')+1])/'startup.png'
        self.root.after(180,lambda:subprocess.run(['import','-display',os.environ['DISPLAY'],'-window',str(self.window.winfo_id()),str(path)],check=True))
def app(*args,**kwargs):
    cls=original_app(*args,**kwargs)
    class Checked(cls):
        def __init__(self,root):
            super().__init__(root);built.append(self)
            def complete():
                assert root.winfo_ismapped()
                root.destroy()
            root.after(250,complete)
    return Checked
with tempfile.TemporaryDirectory() as directory:
    os.environ['CFS_APP_DATA']=directory
    Path(directory,'ui-settings.json').write_text(json.dumps({'theme':'dark','first_start_notice_acknowledged':True}))
    with patch.object(cfs_writer.importlib,'import_module',side_effect=slow_import),patch.object(StartupScreen,'__init__',screen),patch.object(cfs_writer,'make_application',app):
        assert cfs_writer.main(['--demo'])==0
assert len(screens)==1 and len(built)==1 and not errors,errors
assert len(heartbeats)>=5 and len(set(heartbeats))>=3,heartbeats
print('Startup smoke passed: splash animated during background loading, UI heartbeat remained active, main window opened.')
