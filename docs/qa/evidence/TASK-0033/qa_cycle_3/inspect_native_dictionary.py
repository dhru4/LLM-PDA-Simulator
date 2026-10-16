import json,os,sys
from pathlib import Path
KIT=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit')
handles=[os.add_dll_directory(str(KIT)),os.add_dll_directory(str(KIT/'kernel'))]
sys.path.insert(0,str(KIT/'kernel/py'))
import carb.dictionary
carb.get_framework().load_plugins(loaded_file_wildcards=['carb.dictionary.plugin'],search_paths=[str(KIT/'kernel/plugins')])
facts=dict(binding_doc=carb.dictionary.Item.get.__doc__)
item=None; dictionary=None
try:
    dictionary=carb.dictionary.get_dictionary()
    item=dictionary.create_item(None,'',carb.dictionary.ItemType.DICTIONARY)
    item.get('package/packageId')
    facts['one_argument_get']='unexpected success'
except Exception as error:
    facts.update(one_argument_get=type(error).__name__,error=str(error))
finally:
    if dictionary is not None and item is not None:
        facts['explicit_default_read']=item.get('package/packageId',None)
        dictionary.destroy_item(item)
out=Path(__file__).resolve().parent/'native_dictionary_signature.json'
out.write_text(json.dumps(facts,indent=2)+'\n')
print(json.dumps(facts))
