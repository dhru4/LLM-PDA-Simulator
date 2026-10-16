from pathlib import Path
source=Path('docs/qa/evidence/TASK-0033/qa_cycle_4/native_checks.py')
s=source.read_text(encoding='utf8').split('def wait_ready(')[0]
s=s.replace('148f840cffd7929962c192c3d71c19253328e5ae25a25b21af9c2c659adb98cb','b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63')
Path(__file__).with_name('native_helpers.py').write_text(s,encoding='utf8')
