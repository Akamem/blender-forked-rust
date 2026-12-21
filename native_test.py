# SPDX-License-Identifier: GPL-2.0-or-later
import bpy,sys,numpy as np,tempfile,os
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1])
gpu=out.stem.endswith('gpu')
def sample(o,frame):
 bpy.context.scene.frame_set(frame)
 v=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices
 data=np.empty(len(v)*3,'f');v.foreach_get('co',data)
 if not np.isfinite(data).all():raise RuntimeError('Bad geometry')
 return data.reshape(-1,3)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=48,y_subdivisions=48,size=2)
o=bpy.context.object
g=o.vertex_groups.new(name='Motion')
moving=[v.index for v in o.data.vertices if v.co.y<.98]
g.add(moving,1,'REPLACE')
pinned=[v.index for v in o.data.vertices if v.co.y>=.98]
start=sample(o,1)
mod=o.modifiers.new('Live test','LIVE_PHYSICS')
mod.vertex_group=g.name
mod.use_cuda=gpu
mod.travel=.1
name=o.name
with tempfile.TemporaryDirectory() as temp:
 path=os.path.join(temp,'state.blend')
 bpy.ops.wm.save_as_mainfile(filepath=path)
 bpy.ops.wm.open_mainfile(filepath=path,load_ui=False,use_scripts=False)
 o=bpy.context.scene.objects[name];mod=o.modifiers['Live test']
 if mod.vertex_group!='Motion' or mod.use_cuda!=gpu:raise RuntimeError('Settings did not survive file reload')
 values={}
 for cloth in [False,True]:
  mod.cloth_mode=cloth
  x=np.stack([sample(o,f) for f in range(1,17)])
  if abs(x[:,pinned]-start[pinned]).max()>1e-6 or abs(x[-1]-start).max()<1e-5:raise RuntimeError('Invalid deformation')
  if abs(sample(o,1)-x[0]).max()>1e-6:raise RuntimeError('Timeline reset mismatch')
  values[str(cloth)]=x
 np.savez(out,**values)
 if gpu:
  with np.load(out.with_name('live_cpu.npz')) as ref:
   for k,x in values.items():
    if abs(x-ref[k]).max()>2e-5:raise RuntimeError('GPU differed from CPU')
 print('Live native test passed','CUDA' if gpu else 'CPU')
