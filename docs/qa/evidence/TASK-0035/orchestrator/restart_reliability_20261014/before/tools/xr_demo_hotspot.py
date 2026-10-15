"""Read-only standard-token Mobile Hotspot qualification; never configures Windows."""
import base64
import ipaddress
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import uuid

if __package__:
    from . import xr_demo_lan as lan
else:
    import xr_demo_lan as lan

SCHEMA = "llmpda_windows_mobile_hotspot_v1"
COMPONENT = "{5d624f94-8850-40c3-a3fa-a4fd2080baf3}\\vwifimp_wfd"
MAX_JSON = 128 * 1024
SCRIPT = r'''
$ErrorActionPreference = 'Stop'
try {
  [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
  [void][Windows.Networking.Connectivity.NetworkInformation,Windows.Networking.Connectivity,ContentType=WindowsRuntime]
  [void][Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager,Windows.Networking.NetworkOperators,ContentType=WindowsRuntime]
  $profile = [Windows.Networking.Connectivity.NetworkInformation]::GetInternetConnectionProfile()
  if ($null -eq $profile -or $null -eq $profile.NetworkAdapter) { exit 1 }
  $manager = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager]::CreateFromConnectionProfile($profile)
  $state = $manager.TetheringOperationalState.ToString()
  $upstream = $profile.NetworkAdapter.NetworkAdapterId.ToString()
  $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
  $principal = New-Object Security.Principal.WindowsPrincipal($identity)
  $standard = -not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  $net = @(Get-NetAdapter -IncludeHidden)
  $ip = @(Get-NetIPAddress -AddressFamily IPv4)
  if ($net.Count -gt 64 -or $ip.Count -gt 512) { exit 1 }
  $adapters = @($net | ForEach-Object {
    $item = $_
    $addresses = @($ip | Where-Object { $_.InterfaceIndex -eq $item.InterfaceIndex } | ForEach-Object {
      [ordered]@{ ip=[string]$_.IPAddress; prefix=[int]$_.PrefixLength; state=$_.AddressState.ToString() }
    })
    if ($addresses.Count -gt 16) { throw 'bounded' }
    [ordered]@{ guid=[string]$item.InterfaceGuid; index=[int]$item.InterfaceIndex; state=$item.Status.ToString();
      virtual=[bool]$item.Virtual; hardware=[bool]$item.HardwareInterface; if_type=[int]$item.InterfaceType;
      medium=[int]$item.NdisPhysicalMedium; component=[string]$item.ComponentID; pnp=[string]$item.PnPDeviceID;
      provider=[string]$item.DriverProvider; driver=[string]$item.DriverFileName; addresses=$addresses }
  })
  $winrt = @([Windows.Networking.Connectivity.NetworkInformation]::GetHostNames() | Where-Object {
      $_.Type.ToString() -eq 'Ipv4' -and $null -ne $_.IPInformation -and $null -ne $_.IPInformation.NetworkAdapter
    } | ForEach-Object {
      [ordered]@{ guid=$_.IPInformation.NetworkAdapter.NetworkAdapterId.ToString(); ip=[string]$_.CanonicalName;
        prefix=[int]$_.IPInformation.PrefixLength }
    })
  if ($winrt.Count -gt 512) { exit 1 }
  $result = [ordered]@{ schema='llmpda_windows_mobile_hotspot_v1'; tethering_state=$state; upstream_guid=$upstream;
                       standard_token=$standard; adapters=$adapters; winrt=$winrt }
  $json = $result | ConvertTo-Json -Depth 6 -Compress
  if ([Text.Encoding]::UTF8.GetByteCount($json) -gt 131072) { exit 1 }
  [Console]::WriteLine($json)
} catch { exit 1 }
'''


class HotspotError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def guid(value):
    if type(value) is not str or not 1 <= len(value) <= 38:
        raise HotspotError("hotspot_unavailable")
    return str(uuid.UUID(value.strip("{}")))


def integer(value, low, high):
    return type(value) is int and low <= value <= high


def no_duplicates(items):
    result = {}
    for key, value in items:
        if key in result:
            raise HotspotError("hotspot_unavailable")
        result[key] = value
    return result


def parse_snapshot(raw):
    try:
        if type(raw) is not bytes or not 0 < len(raw) <= MAX_JSON:
            raise HotspotError("hotspot_unavailable")
        value = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=no_duplicates)
        if type(value) is not dict or set(value) != {"schema", "tethering_state", "upstream_guid", "standard_token", "adapters", "winrt"} or value["schema"] != SCHEMA:
            raise HotspotError("hotspot_unavailable")
        if type(value["tethering_state"]) is not str or len(value["tethering_state"]) > 32 or type(value["standard_token"]) is not bool:
            raise HotspotError("hotspot_unavailable")
        guid(value["upstream_guid"])
        if type(value["adapters"]) is not list or len(value["adapters"]) > 64 or type(value["winrt"]) is not list or len(value["winrt"]) > 512:
            raise HotspotError("hotspot_unavailable")
        seen = set()
        for row in value["adapters"]:
            if type(row) is not dict or set(row) != {"guid", "index", "state", "virtual", "hardware", "if_type", "medium", "component", "pnp", "provider", "driver", "addresses"}:
                raise HotspotError("hotspot_unavailable")
            identity = guid(row["guid"])
            if identity in seen or not integer(row["index"], 1, 0xffffffff):
                raise HotspotError("hotspot_ambiguous")
            seen.add(identity)
            if any(type(row[k]) is not str or len(row[k]) > 512 for k in ("state", "component", "pnp", "provider", "driver")):
                raise HotspotError("hotspot_unavailable")
            if type(row["virtual"]) is not bool or type(row["hardware"]) is not bool or not integer(row["if_type"], 0, 0xffffffff) or not integer(row["medium"], 0, 0xffffffff):
                raise HotspotError("hotspot_unavailable")
            if type(row["addresses"]) is not list or len(row["addresses"]) > 16:
                raise HotspotError("hotspot_unavailable")
            for address in row["addresses"]:
                if type(address) is not dict or set(address) != {"ip", "prefix", "state"} or type(address["ip"]) is not str or len(address["ip"]) > 15 or not integer(address["prefix"], 0, 32) or type(address["state"]) is not str or len(address["state"]) > 32:
                    raise HotspotError("hotspot_unavailable")
        for row in value["winrt"]:
            if type(row) is not dict or set(row) != {"guid", "ip", "prefix"} or type(row["ip"]) is not str or len(row["ip"]) > 15 or not integer(row["prefix"], 0, 32):
                raise HotspotError("hotspot_unavailable")
            guid(row["guid"])
        return value
    except HotspotError:
        raise
    except Exception:
        raise HotspotError("hotspot_unavailable") from None


def snapshot(*, dll_scope, sanitize, runner=subprocess.run):
    """Fixed WinPS5 command; file capture bounds reads and suppresses native errors."""
    try:
        executable = Path(os.environ.get("SystemRoot", "C:/Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        if not executable.is_absolute() or not executable.is_file():
            raise HotspotError("hotspot_unavailable")
        command = [str(executable), "-NoLogo", "-NoProfile", "-NonInteractive", "-EncodedCommand",
                   base64.b64encode(SCRIPT.encode("utf-16-le")).decode("ascii")]
        # The fixed script also caps collected arrays and serialized output; no
        # mutable script file, shell evaluation, SSID/password or raw error stream.
        with tempfile.TemporaryFile() as output:
            with dll_scope():
                result = runner(command, cwd=executable.parent, env=sanitize(os.environ.copy()), shell=False,
                    stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.DEVNULL, timeout=10,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            if result.returncode != 0 or output.tell() > MAX_JSON:
                raise HotspotError("hotspot_unavailable")
            output.seek(0)
            return parse_snapshot(output.read(MAX_JSON + 1))
    except HotspotError:
        raise
    except Exception:
        raise HotspotError("hotspot_unavailable") from None


def usable(ip, prefix):
    try:
        address = lan.private_ipv4(ip)
        if not integer(prefix, 1, 30):
            return False
        network = ipaddress.IPv4Network(f"{ip}/{prefix}", strict=False)
        return address not in {network.network_address, network.broadcast_address}
    except Exception:
        return False


def select_hotspot(facts, native_rows):
    try:
        # Same strict contract for injectable fixtures and real subprocess facts.
        facts = parse_snapshot(json.dumps(facts, allow_nan=False).encode("utf-8"))
        if facts["tethering_state"] != "On":
            raise HotspotError("hotspot_inactive")
        upstream = guid(facts["upstream_guid"])
        eligible = []
        for row in facts["adapters"]:
            identity = guid(row["guid"])
            if not (row["state"] == "Up" and row["virtual"] is True and row["hardware"] is False and
                    row["if_type"] == 71 and row["medium"] == 9 and identity != upstream and
                    row["component"].casefold() == COMPONENT and row["pnp"].casefold().startswith(COMPONENT + "\\") and
                    len(row["pnp"]) > len(COMPONENT) + 1 and row["provider"].casefold() == "microsoft" and
                    row["driver"].casefold() == "vwifimp.sys"):
                continue
            addresses = [x for x in row["addresses"] if x["state"] == "Preferred" and usable(x["ip"], x["prefix"])]
            if len(addresses) != 1:
                if len(addresses) > 1:
                    raise HotspotError("hotspot_ambiguous")
                continue
            candidate = addresses[0]
            native = [x for x in native_rows if guid(x["adapter_id"]) == identity]
            if len(native) != 1 or native[0]["index"] != row["index"]:
                raise HotspotError("hotspot_unavailable")
            n = native[0]
            if not (n["if_type"] == n["row_type"] == 71 and n["oper"] == n["row_oper"] == n["admin"] == n["media_connected"] == 1 and
                    n["tunnel"] == n["row_tunnel"] == 0 and n["flags"] & 0x80 and not n["flags"] & 8 and not n["row_flags"] & 0xfb):
                raise HotspotError("hotspot_unavailable")
            current = [x for x in n["addresses"] if x["dad"] == 4 and usable(x["ip"], x["prefix"]) and
                integer(x["valid_lifetime"], 1, 0xffffffff) and integer(x["preferred_lifetime"], 1, 0xffffffff)]
            if len(current) != 1:
                raise HotspotError("hotspot_ambiguous" if len(current) > 1 else "hotspot_unavailable")
            expected = (candidate["ip"], candidate["prefix"])
            winrt = [x for x in facts["winrt"] if guid(x["guid"]) == identity]
            if (current[0]["ip"], current[0]["prefix"]) != expected or len(winrt) != 1 or (winrt[0]["ip"], winrt[0]["prefix"]) != expected:
                raise HotspotError("hotspot_unavailable")
            eligible.append(dict(ip=candidate["ip"], prefix=candidate["prefix"], guid=identity,
                index=row["index"], luid=n["luid"], name="Windows Mobile Hotspot", standard_token=facts["standard_token"]))
        if len(eligible) != 1:
            raise HotspotError("hotspot_ambiguous" if len(eligible) > 1 else "hotspot_unavailable")
        return eligible[0]
    except HotspotError:
        raise
    except Exception:
        raise HotspotError("hotspot_unavailable") from None


def discover(*, dll_scope, sanitize):
    try:
        return select_hotspot(snapshot(dll_scope=dll_scope, sanitize=sanitize), lan.native_snapshot())
    except HotspotError:
        raise
    except Exception:
        raise HotspotError("hotspot_unavailable") from None


def confirm_hotspot(selected, *, dll_scope, sanitize):
    try:
        current = discover(dll_scope=dll_scope, sanitize=sanitize)
        if any(current[k] != selected[k] for k in ("guid", "index", "luid", "ip", "prefix")):
            raise HotspotError("hotspot_changed")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.bind((selected["ip"], 0))
    except Exception:
        raise HotspotError("hotspot_changed") from None
