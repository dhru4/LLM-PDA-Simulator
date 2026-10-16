from pathlib import Path
OUT=Path(__file__).resolve().parent
text=(OUT.parent/'run_validation.py').read_text(encoding='utf-8').replace('parents[6]','parents[7]')
start=text.index('allowed=');end=text.index('\n',start)
text=text[:start]+"allowed={'tests/test_xr_interface_web_host.py'}"+text[end:]
text=text.replace('unaffected_files=46','unaffected_files=50').replace('approved_startup_and_signaling_scope=True,','test_transport_address_only=True,')
# Also verify the original sealed repair evidence without rewriting any receipt.
needle='before=checkpoint()'
verification="""def verify_original_seal():
    entries=json.loads((OUT.parent/'sealed_hashes.json').read_text(encoding='utf-8'))
    for name,expected in entries.items():assert hashlib.sha256((OUT.parent/name).read_bytes()).hexdigest()==expected,name
    return len(entries)
verify_original_seal()
"""
text=text.replace(needle,verification+needle).replace('after=checkpoint();assert after==before','after=checkpoint();assert after==before;verify_original_seal()')
(OUT/'run_validation.py').write_text(text,encoding='utf-8',newline='\n')
