import ctypes,json,time
from ctypes import wintypes
import psutil
import native_checks as qa
kit=30764
ws=[w for w in qa.windows({kit}) if w[2]=='LLM-PDA Simulator XR 0.1.1'];assert len(ws)==1
hwnd=ws[0][0]
qa.USER32.SetWindowPos(hwnd,-1,0,0,0,0,0x13);qa.USER32.SetForegroundWindow(hwnd);time.sleep(.3)
qa.USER32.GetForegroundWindow.restype=wintypes.HWND
assert qa.USER32.GetForegroundWindow()==hwnd
rect=wintypes.RECT();qa.USER32.GetWindowRect(hwnd,ctypes.byref(rect))
assert [rect.left,rect.top,rect.right,rect.bottom]==[52,52,1508,991]
# Visually observed Don't Save button in retained_prompt_visible.png; only this
# owned dirty-stage recovery prompt is authorized for interaction.
qa.USER32.SetCursorPos(780,558)
qa.USER32.mouse_event(2,0,0,0,0);qa.USER32.mouse_event(4,0,0,0,0)
qa.USER32.SetWindowPos(hwnd,-2,0,0,0,0,0x13)
began=time.time()
while psutil.pid_exists(kit) and time.time()-began<35:time.sleep(.2)
record={'owned_pid':kit,'normal_close':True,'explicit_dont_save_recovery_click':True,'kit_absent':not psutil.pid_exists(kit),'wait_seconds':time.time()-began,'listeners_after':qa.listeners()}
(qa.OUT/'retained_discard_result.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(json.dumps(record));assert record['kit_absent'] and not record['listeners_after']
