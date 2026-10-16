"""Optional authenticated XR control boundary; importing pure modules needs no Kit."""


def __getattr__(name):
    if name == "GatewayExtension":
        from .extension import GatewayExtension
        return GatewayExtension
    raise AttributeError(name)


__all__ = ["GatewayExtension"]
