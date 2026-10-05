"""Isolated NEW QA collector check, fake public paths/specs only."""
import json
from pathlib import Path
from moving_source_readonly import opinions
class Node:
    def __init__(self,text,target=False):self.text=text;self.target=target;self.targetPath='/shader.outputs:surface'
    def __str__(self):return self.text
    def IsTargetPath(self):return self.target
    def GetParentPath(self):return '/material.outputs:surface'
class ListOp:
    def __init__(self,present):self.present=present
    def HasItem(self,target):return self.present and target=='/shader.outputs:surface'
    def __str__(self):return 'Explicit[/shader.outputs:surface]'
class Spec:
    def __init__(self,present):self.present=present
    def ListInfoKeys(self):return ['connectionPaths']
    def GetInfo(self,key):return ListOp(self.present)
class Layer:
    realPath='/scene.usda';identifier='/scene.usda';anonymous=False
    def __init__(self,present=True,target=True,parent=True):self.present=present;self.target=target;self.parent=parent
    def ExportToString(self):return 'whole raw serialization retained'
    def GetObjectAtPath(self,path):return Spec(self.present) if str(path)=='/material.outputs:surface' and self.parent else None
    def Traverse(self,path,visit):visit(Node('/material.outputs:surface'));visit(Node('/material.outputs:surface[/shader.outputs:surface]',self.target))
class Stage:
    def __init__(self,layer):self.layer=layer
    def GetLayerStack(self):return [self.layer]
    def GetRootLayer(self):return self.layer
    def GetEditTarget(self):return self
    def GetLayer(self):return self.layer
def plain(v):return str(v)
rows=[]
data=opinions(Stage(Layer()),plain)
rows.append({'name':'retain_target_node_and_parent_complete_opinion','passed':len(data['layers']['/scene.usda']['opinions'])==2 and data['texts']['/scene.usda']=='whole raw serialization retained'})
for name,layer in [('unknown_missing_spec',Layer(target=False)),('missing_authored_parent_member',Layer(present=False)),('missing_parent_spec',Layer(parent=False))]:
    rejected=False
    try:opinions(Stage(layer),plain)
    except ValueError:rejected=True
    rows.append({'name':'reject_'+name,'passed':rejected})
result={'status':'PASS' if all(r['passed'] for r in rows) else 'FAIL','scope':'New QA fake-object collector only, no native/production import/call','checks':rows}
(Path(__file__).parent/'source_reader_selfcheck.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
if result['status']!='PASS':raise SystemExit(1)
