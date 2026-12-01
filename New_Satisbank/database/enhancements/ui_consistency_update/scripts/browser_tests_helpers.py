import time
def wait(js,expression,seconds=8):
 end=time.time()+seconds
 while time.time()<end:
  if js(expression):return True
  time.sleep(.05)
 return False
