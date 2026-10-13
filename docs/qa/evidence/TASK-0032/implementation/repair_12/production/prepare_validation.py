"""Prepare the same offline checks for the newly approved two-file scope."""
from pathlib import Path
OUT=Path(__file__).resolve().parent
source=(OUT.parents[1]/'repair_11/production/validate.py').read_text(encoding='utf-8')
source=source.replace("'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py',",'')
source=source.replace('qa_cycle_10','qa_cycle_11').replace('d5d9b280b1e582a93ae88a5cad045439a5ca749343dac31498c6da6cf50f197c','ab42aa64796b6662226fc5e8388085c3ab48af7230aadf1d7a943d3e51c70cff')
source=source.replace('OUT.parent/name',"OUT.parent.parent/'repair_11'/name")
a=source.index('def recover_previous(name):');b=source.index('before=checkpoint()',a)
source=source[:a]+'''def recover_previous(name):
    path=OUT/(Path(name).name+'.before')
    assert sha(path)==baseline['files'][name]['sha256']
    return path.read_text(encoding='utf-8')
'''+source[b:]
source=source.replace('unaffected48_unchanged','unaffected49_unchanged').replace('qa10_77_unchanged','qa11_96_unchanged')
assert not (OUT/'validate.py').exists()
(OUT/'validate.py').write_text(source,encoding='utf-8',newline='\n')
