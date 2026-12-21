# SPDX-License-Identifier: GPL-2.0-or-later
"""Run inside Blender 5.0 with --factory-startup --background."""
import bpy,sys,json,time,os,statistics
import numpy as np
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1])
if bpy.app.version[:2]!=(5,0):raise RuntimeError('Test requires Blender 5.0')
stats={}
arrays={}
bpy.ops.wm.read_factory_settings(use_empty=True)
items=[]
for kind,width in [('CLOTH',48),('SOFT_BODY',24)]:

 s=bpy.context.scene
 s.frame_start=1;s.frame_end=16
 bpy.ops.mesh.primitive_grid_add(x_subdivisions=width,y_subdivisions=width,size=2)
 ob=bpy.context.object;ob.location.x=3*len(items)
 n=len(ob.data.vertices)
 pins=ob.vertex_groups.new(name='Pins')
 indices=[v.index for v in ob.data.vertices if v.co.y>.99]
 pins.add(indices,1,'REPLACE')
 mod=ob.modifiers.new(kind,kind)
 if kind=='CLOTH':
  assert n>=2048
  mod.settings.quality=4
  mod.settings.vertex_group_mass=pins.name
  mod.collision_settings.use_collision=True
  mod.collision_settings.use_self_collision=True
  mod.collision_settings.self_distance_min=.005
 else:
  assert n>=512
  mod.settings.use_goal=True
  mod.settings.vertex_group_goal=pins.name
  mod.settings.goal_default=1
  mod.settings.use_edges=True
  mod.settings.use_self_collision=True
  mod.settings.ball_size=.55
 mod.point_cache.frame_start=1;mod.point_cache.frame_end=16
 items.append((kind,ob,n,indices,[]))
t=[]
for f in range(1,17):
 start=time.perf_counter()
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 for kind,ob,n,indices,xyz in items:
  vs=ob.evaluated_get(dg).data.vertices
  coords=np.empty(n*3,dtype=np.float32);vs.foreach_get('co',coords)
  xyz.append(coords.reshape(-1,3))
 t.append(1000*(time.perf_counter()-start))
for kind,ob,n,indices,xyz in items:
 x=np.stack(xyz)
 if abs(x[:,indices]-x[0,indices]).max()>1e-4:raise RuntimeError('Pins drifted '+kind)

 if not np.isfinite(x).all() or abs(x[-1]-x[0]).max()<1e-5:raise RuntimeError('Invalid or static '+kind)
 stats[kind]=dict(vertices=n,combined_median_ms=statistics.median(t[2:]),peak=float(abs(x[-1]-x[0]).max()))
 arrays[kind]=x
print('Simulation checks',stats)
np.savez(out,**arrays)
out.with_suffix('.json').write_text(json.dumps(stats,indent=2))
if len(sys.argv)>sys.argv.index('--')+2:
 ref=np.load(sys.argv[sys.argv.index('--')+2])
 for k,x in arrays.items():
  delta=float(np.max(abs(ref[k]-x)));print(k,'max coordinate delta',delta,flush=True)
  if delta>1e-6:raise RuntimeError('Motion mismatch '+k)
