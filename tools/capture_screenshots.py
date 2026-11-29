# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Capture the real UI using synthetic fixtures only, with no device access.

Linux development utility: a display, Pillow and ImageMagick `import` are needed.
Run in Xvfb with a screen of at least 1400x1550. Output is freely selectable.
Existing profiles, keyrings, serial ports and printers are never loaded.
"""
from copy import deepcopy
import argparse,io,json,os,subprocess,sys,tempfile,time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import tkinter as tk
from tkinter import ttk
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app/creality-cfs-writer'))
import cfs_codec as codec
from cfs_writer import make_application
from cfs_labels import document


def fixtures():
    rows=[]
    for number,(kind,color,name,nozzle) in enumerate((('PETG','#4BB8E8','Himmelblau','Hi'),('PLA','#F0B844','Sonnengelb','Hi'),('PETG','#71C7A0','Mintgrün','Ob'))):
        title=kind+' '+name+' 0.4 '+nozzle;code=str(99021+number)
        params={'name':title,'filament_vendor':'Example '+nozzle,'filament_type':kind,'nozzle_temperature':'240' if kind=='PETG' else '215',
                'hot_plate_temp':'70' if kind=='PETG' else '60','textured_plate_temp':'70' if kind=='PETG' else '60',
                'filament_flow_ratio':'0.97','filament_max_volumetric_speed':'18','pressure_advance':'0.035',
                'enable_pressure_advance':'1','filament_cost':'20','default_filament_colour':color}
        rows.append({'id':code,'material_id':code,'name':title,'brand':'Example '+nozzle,'type':kind,'color':color,
                     'source':'printer_cloud','registry_managed':True,'registry_material_id':code,
                     'registry_registration_status':'installed','profile_setting_id':'demo-'+code,
                     'values_source':'slicer','origin':'local','resolved':params,
                     'record':{'printerIntName':'F012','nozzleDiameter':['0.4'],'kvParam':params}})
    return rows


def capture(destination):
    destination.mkdir(parents=True,exist_ok=True);profiles=fixtures();errors=[]
    class Registry:
        sync_source='printer_cloud';profile_status={};entries=[]
        printer={'name':'Demo K2 Pro','ip':'192.0.2.10','printer_int_name':'F012','nozzle_diameter':'0.4'}
        def materials(self):return deepcopy(profiles)
        def refresh_material(self,item):return deepcopy(item)
        def printer_choices(self):return [deepcopy(self.printer)]
        def cloud_catalog(self,**kwargs):return {'printer_int_name':'F012','nozzle_diameter':'0.4','profiles':{p['id']:deepcopy(p) for p in profiles}}
    class Bridge:
        uid='11223344'
        profile={'material_id':'99021','color':'#4BB8E8','weight_g':825,'serial':'123456','name':profiles[0]['name']}
        def hello(self):return {'protocol':1,'reader_version':0x92,'firmware_version':'1.1.0'}
        def read_tag(self):return {'uid':self.uid,'formatted':True,'profile':deepcopy(self.profile)}
        def write_tag(self,uid,spec,backup):return {'uid':uid,'verified':True,'backup':'Demo: kein physischer Tag verändert'}
        def close(self):pass
    dialogs={'filedialog':SimpleNamespace(askopenfilenames=lambda **kw:(),askopenfilename=lambda **kw:'',asksaveasfilename=lambda **kw:'',askdirectory=lambda **kw:''),
             'messagebox':SimpleNamespace(showerror=lambda *a,**kw:errors.append(a),showinfo=lambda *a,**kw:None,askyesno=lambda *a,**kw:False),
             'colorchooser':SimpleNamespace(askcolor=lambda **kw:(None,None))}
    with tempfile.TemporaryDirectory(prefix='cfs-demo-screens-') as directory,patch.dict(os.environ,{'CFS_APP_DATA':directory}),patch('cfs_writer.profile_initial_directory',return_value=Path('/demo/filament-profile')),patch('urllib.request.urlopen',side_effect=AssertionError('Screenshots must not access the network')):
        Path(directory,'ui-settings.json').write_text(json.dumps({'theme':'dark','first_start_notice_acknowledged':True}))
        registry=Registry();registry.path=Path(directory)/'registry.json';registry.path.write_text('{}')
        root=tk.Tk();root.report_callback_exception=lambda *args:errors.append(args)
        App=make_application(tk,ttk,dialogs,codec,lambda port:Bridge(),lambda:[],True,registry)
        app=App(root);app.pair_session.clock=lambda:'12:34:56';root.geometry('1200x1400+0+0')
        def settle(seconds=.12):
            deadline=time.monotonic()+seconds
            while time.monotonic()<deadline:root.update();time.sleep(.005)
        def idle():
            deadline=time.monotonic()+5
            while app.busy and time.monotonic()<deadline:settle(.025)
            settle();assert not app.busy
        def shot(name):
            settle()
            raw=subprocess.check_output(['import','-display',os.environ['DISPLAY'],'-window',str(root.winfo_id()),'png:-'])
            with Image.open(io.BytesIO(raw)) as picture:
                # Re-encode pixels only: no dates, paths, comments or EXIF metadata.
                clean=Image.frombytes('RGB',picture.size,picture.convert('RGB').tobytes())
                clean.save(destination/name,format='PNG',optimize=True)
        try:
            settle();idle()
            app.printer_hint_var.set('DEMO · K2 Pro · künstliche Profile, keine echten Drucker- oder Benutzerdaten')
            app.port_var.set('DEMO');app.toggle_connection();idle()
            app.read_tag();idle()
            app.status_var.set('Demo: Tag eingelesen · Profil, Farbe und Restmenge übernommen.')
            shot('main-dark.png')
            app.two_tags_var.set(True);app.toggle_two_tags();app.read_tag();idle();app.write_tag();idle()
            app.bridge.uid='AABBCCDD';app.read_tag();idle();app.write_tag();idle()
            app.theme_var.set('light');app.apply_theme(False)
            shot('two-tags-light.png')
            app.two_tags_var.set(False);app.toggle_two_tags()
            from cfs_label_ui import show
            docs=[document(p,registry.printer,'demo') for p in profiles]
            root.geometry('1200x950+0+0');app.status_var.set('Demo-Etiketten · frei erfundene Werte, keine Kalibrierempfehlung.')
            show(app,tk,ttk,dialogs,docs);settle(.3);shot('labels-light.png');app.close_main_page()
            app.theme_var.set('dark');app.apply_theme(False)
            from cfs_slicer_sync_ui import show as show_sync
            plan=[{'identity':p['profile_setting_id'],'name':p['name'],'material_id':p['id'],'action':action}
                  for p,action in zip(profiles,('copy_created','copy_updated','copy_unchanged'))]
            prepared={'preview':{'plan':plan},'details':{p['profile_setting_id']:{'filename':'Demo-Profil.json','changes':{'kvParam.filament_flow_ratio':{'vorher':'0.96','Slicer':'0.97'}} if n==1 else {}} for n,p in enumerate(profiles)}}
            paths=[]
            for number,p in enumerate(profiles):
                path=Path(directory)/('Demo-Profil-'+str(number)+'.json')
                path.write_text(json.dumps(p['resolved']));paths.append(str(path))
            Path(directory,'slicer-sync-settings.json').write_text(json.dumps({'folder':'/demo/filament-profile','files':paths}))
            with patch.object(app,'remembered_ssh_password',return_value=''),patch('cfs_slicer_sync.prepare',return_value=prepared):
                show_sync(app,tk,ttk,dialogs,codec);settle();idle()
                assert app.slicer_sync_fields['state']['counts']=={'new':1,'updated':1,'unchanged':1}
                app.status_var.set('Demo: 1 neues Profil · 1 Aktualisierung · 1 unverändertes Profil. Keine Übertragung.')
                shot('profile-sync-dark.png');app.close_main_page()
            assert not errors,errors
        finally:root.destroy()
    print('Vier reale App-Screenshots mit ausschließlich synthetischen Daten und ohne Bildmetadaten erstellt.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('destination',type=Path)
    capture(parser.parse_args().destination.expanduser().resolve())
