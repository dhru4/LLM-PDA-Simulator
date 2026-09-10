# Stable USD Interface Paths

These paths are part of the simulator's runtime interface. Renaming/reparenting them is
a breaking change unless the runtime and tests are updated deliberately.

## Ego

- `/World/WizardVehicle1/Vehicle`
- `/World/WizardVehicle1/Vehicle/DriverCamera`
- `/World/WizardVehicle1/Vehicle/SimulatorCabin`
- `/World/WizardVehicle1/Vehicle/ChassisCollision`

## Traffic roots

- `/World/DrivingDemo/CenterFrontVehicle`
- `/World/DrivingDemo/CenterRearVehicle`
- `/World/DrivingDemo/LeftFrontVehicle`
- `/World/DrivingDemo/LeftRearVehicle`
- `/World/DrivingDemo/RightFrontVehicle`
- `/World/DrivingDemo/RightRearVehicle`

Each traffic root is the stable controller prim. Visual and collision children may
change without changing the controller path.

## Lane convention

- left: X = -3.5 m
- center: X = 0.0 m
- right: X = +3.5 m
- +Z is forward travel.

Note: the PhysX vehicle's steering sign was empirically calibrated in M3.1. Do not infer
steering sign solely from lane/world coordinates.
