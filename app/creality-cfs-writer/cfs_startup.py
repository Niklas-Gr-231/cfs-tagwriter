# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Small startup window; background imports never access Tk widgets."""
import json
from pathlib import Path


class StartupScreen:
    def __init__(self,root,tk,ttk,directory,version):
        from cfs_theme import PALETTES
        try:settings=json.loads((directory/'ui-settings.json').read_text(encoding='utf-8'))
        except (OSError,ValueError):settings={}
        dark=isinstance(settings,dict) and settings.get('theme')=='dark'
        colors=PALETTES['dark' if dark else 'light']
        self.root=root;root.withdraw()
        self.window=tk.Toplevel(root);self.window.title('CFS Tagwriter · Startet…')
        self.window.protocol('WM_DELETE_WINDOW',root.destroy)
        self.window.resizable(False,False);self.window.configure(background=colors['bg'])
        width,height=460,205
        self.window.geometry(f'{width}x{height}+{max(0,(root.winfo_screenwidth()-width)//2)}+{max(0,(root.winfo_screenheight()-height)//2)}')
        style=ttk.Style(root)
        if 'clam' in style.theme_names():style.theme_use('clam')
        style.configure('Startup.Horizontal.TProgressbar',background=colors['accent'],troughcolor=colors['field'],borderwidth=0)
        # Reuse only the two existing progress images; no full theme construction.
        mode='dark' if dark else 'light';folder=Path(__file__).with_name('theme-assets')/mode
        self.images=[];elements=[]
        for suffix,filename in (('trough','progress-trough.png'),('pbar','progress-fill.png')):
            name='Startup.'+mode+'.Horizontal.Progressbar.'+suffix
            photo=tk.PhotoImage(master=root,file=str(folder/filename));self.images.append(photo)
            if name not in style.element_names():style.element_create(name,'image',photo,border=(6,0,6,0),sticky='nsew')
            elements.append(name)
        style.layout('Startup.Horizontal.TProgressbar',[(elements[0],{'sticky':'nsew','children':[(elements[1],{'side':'left','sticky':'ns'})]})])
        tk.Label(self.window,text='CFS Tagwriter '+version,bg=colors['bg'],fg=colors['fg'],font=('TkDefaultFont',19,'bold')).pack(anchor='w',padx=26,pady=(25,8))
        self.text=tk.StringVar(value='Funktionen und gespeicherte Einstellungen laden…')
        tk.Label(self.window,textvariable=self.text,bg=colors['bg'],fg=colors['muted'],font=('TkDefaultFont',10),wraplength=408,justify='left').pack(anchor='w',padx=26)
        self.bar=ttk.Progressbar(self.window,mode='indeterminate',style='Startup.Horizontal.TProgressbar')
        self.bar.pack(fill='x',padx=26,pady=(18,8));self.bar.start(25)
        tk.Label(self.window,text='Druckerverbindung und Profile werden anschließend geprüft.',bg=colors['bg'],fg=colors['muted'],font=('TkDefaultFont',9),wraplength=408,justify='left').pack(anchor='w',padx=26)

    def close(self):
        self.bar.stop();self.window.destroy();self.root.deiconify()
