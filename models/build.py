"""Rebuild models.js: blender --background --python models/build.py [-- shark hero ...]"""
import importlib, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib
only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for name in only or ['shark', 'tung', 'hero', 'guns', 'zombie', 'patapim', 'props', 'home', 'cars', 'siren', 'capu', 'hunter']:
    importlib.import_module(name).build()
out = os.environ.get('OUT') or os.path.join(here, '..', 'models.js')
lib.save(out)
