import unittest
from census import census,empty_structural_roots,no_prefetch_binding
B='/LLMPDA_QA_RendererLifetime_fixture'
class Prim:
    def __init__(self,path,kind='Xform',children=(),attrs=()):self.path=path;self.kind=kind;self.children=list(children);self.attrs=attrs;self.calls=[]
    def GetPath(self):return self.path
    def GetTypeName(self):return self.kind
    def HasAttribute(self,name):return name in self.attrs
    def GetChildren(self,prefetch):self.calls.append(prefetch);assert prefetch is False;return self.children
    def GetAllChildren(self):return self.children

class CensusTests(unittest.TestCase):
    def test_absent_fabric_binding_is_not_failure_or_children_pass(self):
        calls=[]
        result=no_prefetch_binding(lambda p:calls.append(p),B,B+'/system')
        self.assertEqual(calls,[B,B+'/system'])
        self.assertEqual(result['GetChildren_false'],'SKIPPED_NOT_NEEDED_ABSENT_ROOT')
        self.assertTrue(all(not x['present'] for x in result['roots'].values()))
        self.assertTrue(empty_structural_roots(census(lambda p:None,B,B,fabric=True)))
    def test_valid_root_exercises_false_binding_without_fallback(self):
        root=Prim(B)
        result=no_prefetch_binding(lambda p:root if p==B else None,B,B+'/system')
        self.assertEqual(root.calls,[False]);self.assertEqual(result['GetChildren_false'],'PASS')
        class Bad(Prim):
            def GetChildren(self,prefetch):raise TypeError('binding')
        with self.assertRaises(TypeError):no_prefetch_binding(lambda p:Bad(B),B,B)
    def test_nondrawable_resources_are_not_empty_structural_bases(self):
        for kind in ('Material','Shader','UnknownResource','Scope'):
            child=Prim(B+'/retained',kind);root=Prim(B,children=[child])
            result=census(lambda p:root,B,B)
            self.assertTrue(result['complete']);self.assertFalse(any(n['drawable'] for n in result['nodes']))
            self.assertFalse(empty_structural_roots(result));self.assertEqual(sum(result['type_counts'].values()),2)
    def test_empty_structural_and_absent_roots(self):
        root=Prim(B);self.assertTrue(empty_structural_roots(census(lambda p:root,B,B)))
        self.assertTrue(empty_structural_roots(census(lambda p:None,B,B)))
    def test_drawable_base_not_empty_even_without_children(self):
        for kind,attrs in [('Mesh',()),('Sphere',()),('Xform',('points',)),('UnknownSchema',())]:
            result=census(lambda p:Prim(B,kind,attrs=attrs),B,B);self.assertFalse(empty_structural_roots(result))
    def test_complete_system_subtree_no_prefetch(self):
        mesh=Prim(B+'/system/mesh','Mesh',attrs=('points',));system=Prim(B+'/system',children=[mesh]);base=Prim(B,children=[system]);lookup={p.path:p for p in (base,system,mesh)}
        result=census(lookup.get,B,system.path,fabric=True)
        self.assertTrue(result['complete']);self.assertEqual(len(result['nodes']),3);self.assertEqual(result['roots'][B]['descendant_count'],2)
        self.assertTrue(all(p.calls==[False] for p in (base,system,mesh)));self.assertEqual(result['type_counts']['Mesh'],1)
    def test_bound_128_complete_129_unknown(self):
        for total in (128,129):
            base=Prim(B,children=[Prim(B+'/n'+str(i)) for i in range(total-1)])
            result=census(lambda p:base,B,B)
            self.assertEqual(result['complete'],total==128)
            if total==129:self.assertEqual(result['limit'],'prim128')
    def test_depth8_complete_depth9_unknown(self):
        for depth in (8,9):
            root=Prim(B);p=root
            for i in range(depth):c=Prim(p.path+'/n');p.children=[c];p=c
            result=census(lambda path:root,B,B);self.assertEqual(result['complete'],depth==8)
            if depth==9:self.assertEqual(result['limit'],'depth8')
    def test_outside_prefix_and_parent_traversal_rejected(self):
        calls=[]
        for path in ('/other',B+'/../other'):
            result=census(lambda p:calls.append(p),B,path);self.assertFalse(result['complete'])
        self.assertEqual(calls,[])
        result=census(lambda p:Prim(B,children=[Prim('/other')]),B,B);self.assertFalse(result['complete']);self.assertEqual(result['error_name'],'ValueError')
    def test_native_binding_error_preserved_without_fallback(self):
        class WrongBinding(Prim):
            def GetChildren(self,prefetch):raise TypeError('fixture')
        result=census(lambda p:WrongBinding(B),B,B,fabric=True)
        self.assertFalse(result['complete']);self.assertEqual(result['error_name'],'TypeError');self.assertFalse(empty_structural_roots(result))
    def test_getpath_identity_and_attribute_errors_incomplete(self):
        result=census(lambda p:Prim(B+'/wrong'),B,B);self.assertFalse(result['complete'])
        class Bad(Prim):
            def HasAttribute(self,name):raise RuntimeError('must retain only name')
        result=census(lambda p:Bad(B),B,B);self.assertFalse(result['complete']);self.assertEqual(result['error_name'],'RuntimeError')
if __name__=='__main__':unittest.main(verbosity=2)
