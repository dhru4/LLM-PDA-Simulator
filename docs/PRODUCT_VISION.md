# Product Vision

## Purpose

Evolve the LLM-PDA Simulator from a single-study prototype into a modular research simulation
platform for autonomous-driving, embodied-AI, human-AI interaction, and human-autonomy studies.

The platform should allow a researcher to configure and run rigorous studies without rewriting the
core simulator for every experiment.

## Intended research uses

The platform should support studies involving, among other topics:

- autonomous and assisted driving;
- driver takeover and supervisory control;
- passenger interaction with automated vehicles;
- embodied/in-vehicle AI assistants;
- trust, transparency, explanations, and personalization;
- workload, fatigue, attention, and human state;
- multimodal HMI (visual, audio, tactile);
- human-AI teaming and decision support;
- integration of external research devices and sensors.

This is a direction statement, not permission for an agent to add experimental factors on its own.
Study design remains researcher-controlled.

## Product principles

1. **Research validity first.** Repeatability and data integrity take priority over flashy behavior.
2. **Modular experiments.** Scenario, Condition, HMI, decision provider, devices, and logging should
   remain separable where practical.
3. **Device-neutral core.** External hardware should integrate through adapters/providers rather than
   vendor-specific logic embedded in core experiment code.
4. **Observable behavior.** Important simulator decisions and state transitions should be loggable and
   testable.
5. **Deterministic reset.** A trial must be reproducible from its configuration and initial conditions.
6. **Extensible AI layer.** Rule, LLM, RAG, and future decision systems should plug into standardized
   provider interfaces.
7. **Researcher control.** The researcher chooses study factors, thresholds, participant wording, and
   safety-relevant behavior.
8. **QA before convenience.** New capability does not become a release candidate until independent QA
   passes.

## External-device direction

Future device support should prefer a provider/adapter boundary with common concepts such as:

- connect / disconnect;
- health / availability;
- timestamped samples or commands;
- calibration metadata where needed;
- loss-of-device behavior;
- deterministic logging of device state;
- graceful operation when an optional device is absent.

Potential transports include vendor SDKs, USB/HID, serial, UDP/TCP, WebSocket, ROS 2, Lab Streaming
Layer, CAN, or other mechanisms. No specific transport is mandatory unless a task requires it.

## Out of scope without explicit approval

- replacing the validated PhysX ego architecture;
- silently changing the traffic model from deterministic kinematic control;
- allowing perception to mutate the world;
- coupling a specific vendor device directly to core scientific logic;
- changing experimental definitions to simplify implementation;
- treating a visually plausible result as sufficient evidence of correctness.
