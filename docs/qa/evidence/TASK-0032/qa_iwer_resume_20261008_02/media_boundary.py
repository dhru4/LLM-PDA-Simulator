import pathlib,json,hashlib,re,time
root=pathlib.Path('D:/ov/LLM-PDA-Simulator')
source=(root/'clients/xr_participant/vendor/cloudxr.js').read_text()
match=re.search(r"fetch\('(?P<url>data:image/avif;base64,[^']+)'\)",source);assert match
header=(root/'tools/serve_xr_participant.py').read_text().splitlines()[237]
value={'observation_utc':time.time(),'static_sdk_fetch_method':'GET (no init argument)','static_url_scheme':'data','static_url_mime':'image/avif','static_url_sha256':hashlib.sha256(match['url'].encode()).hexdigest(),'static_url_characters':len(match['url']),'source_header_line238':header,'http_status':'NOT_APPLICABLE to data URL; browser failure has no exposed status','browser_error':'TypeError: Failed to fetch','csp_violation_reason_tool_captured':False,'inference':'Pinned SDK local data fetch conflicts with served connect-src lacking data:; exact browser CSP violation was not exposed by current tool','settings_or_source_changed':False}
(pathlib.Path(__file__).parent/'meta/csp_source_boundary.json').write_text(json.dumps(value,indent=2));print(json.dumps(value,indent=2))
