## status: correct
## linux: no
## ucrt64: yes
## win: yes
## mac: yes
## asan: no
## the Division FMU has no Linux binary

from OMSimulator import CRef, SSP, Settings

Settings.suppressPath = True

# Algebraic loop of two co-simulation FMUs (#1754):
#   add.y = 0.5*add.u1 + add.u2, add.u2 = 10
#   div.y = div.u1/div.u2, div.u1 = 100
#   add.y -> div.u2, div.y -> add.u1
# The solution is add.y = 5 + sqrt(75) = 13.660254 and div.y = 7.320508.
# The loop solver reads the outputs of the loop as the first guess, while
# div.u2 is still 0, so div fails with a division by zero.

model = SSP()
model.addResource('../resources/Modelica.Blocks.Math.Add.fmu', new_name='resources/Add.fmu')
model.addResource('../resources/Modelica.Blocks.Math.Division.fmu', new_name='resources/Division.fmu')
model.addComponent(CRef('default', 'add'), 'resources/Add.fmu').implementation = 'cs'
model.addComponent(CRef('default', 'div'), 'resources/Division.fmu').implementation = 'cs'
model.setValue(CRef('default', 'add', 'k1'), 0.5)
model.addConnection(CRef('default', 'add', 'y'), CRef('default', 'div', 'u2'))
model.addConnection(CRef('default', 'div', 'y'), CRef('default', 'add', 'u1'))

instance = model.instantiate()
instance.setStopTime(0.1)
instance.setValue(CRef('default', 'add', 'u2'), 10.0)
instance.setValue(CRef('default', 'div', 'u1'), 100.0)

try:
  instance.initialize()
  print(f"add.y = {instance.getValue(CRef('default', 'add', 'y')):.6f}", flush=True)
  print(f"div.y = {instance.getValue(CRef('default', 'div', 'y')):.6f}", flush=True)
  instance.simulate()
except RuntimeError as e:
  print(e, flush=True)

instance.terminate()
instance.delete()

## Result:
## info:    Alg. loop (size 2/4)
##            model.root.div
##            model.root.add
## LOG_ASSERT        | debug   | division by zero at time 0, (a=100) / (b=0), where divisor b expression is: u2
## error:   [fmi2logger] [fmi2Error] div/logFmi2Call: fmi2GetReal: terminated by an assertion.
## error:   [initialize] Initialization of system "model.root" failed
## Failed to initialize model: Status.error
## info:    0 warnings
## info:    2 errors
## endResult
