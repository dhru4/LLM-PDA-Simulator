import json,time
from ctypes import wintypes
from PIL import ImageGrab
import native_checks as qa
ws=[w for w in qa.windows({30764}) if w[2]=='LLM-PDA Simulator XR 0.1.1']
assert len(ws)==1,ws
hwnd=ws[0][0]
qa.USER32.SetWindowPos(hwnd,-1,0,0,0,0,0x13)
qa.USER32.SetForegroundWindow(hwnd)
time.sleep(.3)
rect=wintypes.RECT();qa.USER32.GetWindowRect(hwnd,qa.ctypes.byref(rect))
ImageGrab.grab(bbox=(rect.left,rect.top,rect.right,rect.bottom)).save(qa.OUT/'retained_prompt_visible.png')
qa.USER32.SetWindowPos(hwnd,-2,0,0,0,0,0x13)
print(json.dumps({'rect':[rect.left,rect.top,rect.right,rect.bottom],'pid':30764,'title':ws[0][2]}))
