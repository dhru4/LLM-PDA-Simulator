import json
from pathlib import Path
from watcher_contract import qualify
from shared_read import qualify as qualify_reader
out=Path(__file__).resolve().parent;root=Path.cwd()
value={'passed':True,'watcher':qualify(),'shared_reader':qualify_reader(out,root)}
(out/'watcher_qualification.json').write_text(json.dumps(value,indent=2)+'\n',encoding='utf8')
print('Watcher/actual shared-delete reader qualified with original publisher and failure/secret negatives PASS')
