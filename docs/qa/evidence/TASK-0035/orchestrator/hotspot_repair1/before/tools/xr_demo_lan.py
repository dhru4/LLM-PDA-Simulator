"""Bounded Windows physical LAN discovery and existing-CA leaf issuance only."""
import ctypes as c
import hashlib
import ipaddress
import os
from pathlib import Path
import re
import socket
import ssl
import subprocess
import sys

MKCERT_SHA256 = "d2660b50a9ed59eada480750561c96abc2ed4c9a38c6a24d93e30e0977631398"
MKCERT_BYTES = 4896256
MAX_BUFFER = 1024 * 1024
LEAF_NAMES = ("lan-leaf.pem", "lan-leaf-key.pem")
U32, U64, U16, U8, PTR = c.c_uint32, c.c_uint64, c.c_uint16, c.c_ubyte, c.c_void_p


class LanError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


class Guid(c.Structure):
    _fields_ = [("Data1", U32), ("Data2", U16), ("Data3", U16), ("Data4", U8 * 8)]


class SocketAddress(c.Structure):
    _fields_ = [("pointer", PTR), ("length", c.c_int32)]


class Unicast(c.Structure):
    _fields_ = [("Length", U32), ("Flags", U32), ("Next", PTR), ("Address", SocketAddress),
                ("PrefixOrigin", U32), ("SuffixOrigin", U32), ("DadState", U32),
                ("ValidLifetime", U32), ("PreferredLifetime", U32), ("LeaseLifetime", U32),
                ("OnLinkPrefixLength", U8)]


class Gateway(c.Structure):
    _fields_ = [("Length", U32), ("Reserved", U32), ("Next", PTR), ("Address", SocketAddress)]


class Adapter(c.Structure):
    # Microsoft IP_ADAPTER_ADDRESSES_LH, complete Win64 layout. Pointers remain
    # integers until checked against the owned buffer; never auto-dereference.
    _fields_ = [("Length", U32), ("IfIndex", U32), ("Next", PTR), ("AdapterName", PTR),
        ("FirstUnicastAddress", PTR), ("FirstAnycastAddress", PTR), ("FirstMulticastAddress", PTR),
        ("FirstDnsServerAddress", PTR), ("DnsSuffix", PTR), ("Description", PTR), ("FriendlyName", PTR),
        ("PhysicalAddress", U8 * 8), ("PhysicalAddressLength", U32), ("Flags", U32), ("Mtu", U32),
        ("IfType", U32), ("OperStatus", U32), ("Ipv6IfIndex", U32), ("ZoneIndices", U32 * 16),
        ("FirstPrefix", PTR), ("TransmitLinkSpeed", U64), ("ReceiveLinkSpeed", U64),
        ("FirstWinsServerAddress", PTR), ("FirstGatewayAddress", PTR), ("Ipv4Metric", U32),
        ("Ipv6Metric", U32), ("Luid", U64), ("Dhcpv4Server", SocketAddress), ("CompartmentId", U32),
        ("NetworkGuid", Guid), ("ConnectionType", U32), ("TunnelType", U32),
        ("Dhcpv6Server", SocketAddress), ("Dhcpv6ClientDuid", U8 * 130),
        ("Dhcpv6ClientDuidLength", U32), ("Dhcpv6Iaid", U32), ("FirstDnsSuffix", PTR)]


class IfRow(c.Structure):
    # Whole MIB_IF_ROW2, including all output counters: GetIfEntry2 writes them.
    _fields_ = [("InterfaceLuid", U64), ("InterfaceIndex", U32), ("InterfaceGuid", Guid),
        ("Alias", U16 * 257), ("Description", U16 * 257), ("PhysicalAddressLength", U32),
        ("PhysicalAddress", U8 * 32), ("PermanentPhysicalAddress", U8 * 32),
        ("Mtu", U32), ("Type", U32), ("TunnelType", U32), ("MediaType", U32),
        ("PhysicalMediumType", U32), ("AccessType", U32), ("DirectionType", U32),
        ("InterfaceAndOperStatusFlags", U8), ("OperStatus", U32), ("AdminStatus", U32),
        ("MediaConnectState", U32), ("NetworkGuid", Guid), ("ConnectionType", U32)] + [
        (name, U64) for name in ("TransmitLinkSpeed", "ReceiveLinkSpeed", "InOctets", "InUcastPkts",
            "InNUcastPkts", "InDiscards", "InErrors", "InUnknownProtos", "InUcastOctets",
            "InMulticastOctets", "InBroadcastOctets", "OutOctets", "OutUcastPkts", "OutNUcastPkts",
            "OutDiscards", "OutErrors", "OutUcastOctets", "OutMulticastOctets", "OutBroadcastOctets", "OutQLen")]


class BufferView:
    def __init__(self, buffer, size):
        self.base = c.addressof(buffer)
        self.size = size

    def bytes(self, address, count):
        if type(address) is not int or count < 0 or not self.base <= address <= self.base + self.size - count:
            raise LanError("lan_unavailable")
        return c.string_at(address, count)

    def node(self, address, kind, minimum):
        length = int.from_bytes(self.bytes(address, 4), "little")
        if length < minimum or length > self.size:
            raise LanError("lan_unavailable")
        data = self.bytes(address, length)
        value = kind()
        c.memmove(c.addressof(value), data, min(length, c.sizeof(kind)))
        return value

    def text(self, address, *, wide=False, maximum=512):
        if not address:
            return ""
        width = 2 if wide else 1
        bound = min(maximum, (self.base + self.size - address) // width)
        if bound <= 0:
            raise LanError("lan_unavailable")
        raw = self.bytes(address, bound * width)
        for index in range(bound):
            if raw[index * width:(index + 1) * width] == b"\0" * width:
                return raw[:index * width].decode("utf-16-le" if wide else "ascii")
        raise LanError("lan_unavailable")

    def linked(self, first, kind, minimum, maximum):
        seen = set()
        while first:
            if first in seen or len(seen) >= maximum:
                raise LanError("lan_unavailable")
            seen.add(first)
            value = self.node(first, kind, minimum)
            yield value
            first = value.Next

    def ipv4(self, address):
        if address.length < 16 or address.length > 128:
            raise LanError("lan_unavailable")
        raw = self.bytes(address.pointer, address.length)
        if int.from_bytes(raw[:2], "little") != 2:
            return None
        return str(ipaddress.IPv4Address(raw[4:8]))


def wide_array(value):
    raw = bytes(value)
    for index in range(0, len(raw), 2):
        if raw[index:index + 2] == b"\0\0":
            return raw[:index].decode("utf-16-le")
    raise LanError("lan_unavailable")


def parse_adapters(buffer, size, get_if_entry):
    view = BufferView(buffer, size)
    result = []
    for adapter in view.linked(view.base, Adapter, Adapter.TunnelType.offset + 4, 256):
        row = IfRow()
        row.InterfaceLuid, row.InterfaceIndex = adapter.Luid, adapter.IfIndex
        if get_if_entry(c.byref(row)) != 0:
            continue  # failed hardware qualification never becomes a candidate
        if row.InterfaceLuid != adapter.Luid or row.InterfaceIndex != adapter.IfIndex:
            raise LanError("lan_unavailable")
        gateways = [view.ipv4(x.Address) for x in view.linked(adapter.FirstGatewayAddress, Gateway, 32, 64)]
        addresses = []
        for node in view.linked(adapter.FirstUnicastAddress, Unicast, Unicast.OnLinkPrefixLength.offset + 1, 1024):
            address = view.ipv4(node.Address)
            if address is not None:
                addresses.append(dict(ip=address, prefix=node.OnLinkPrefixLength, dad=node.DadState,
                                      valid_lifetime=node.ValidLifetime, preferred_lifetime=node.PreferredLifetime))
        result.append(dict(adapter_id=view.text(adapter.AdapterName, maximum=256),
            name=view.text(adapter.FriendlyName, wide=True), description=view.text(adapter.Description, wide=True),
            alias=wide_array(row.Alias), luid=int(adapter.Luid), index=int(adapter.IfIndex),
            metric=int(adapter.Ipv4Metric), if_type=int(adapter.IfType), oper=int(adapter.OperStatus),
            flags=int(adapter.Flags), tunnel=int(adapter.TunnelType), row_type=int(row.Type),
            row_tunnel=int(row.TunnelType), row_flags=int(row.InterfaceAndOperStatusFlags),
            row_oper=int(row.OperStatus), admin=int(row.AdminStatus), media_connected=int(row.MediaConnectState),
            gateways=[x for x in gateways if x is not None], addresses=addresses))
    return result


def native_snapshot(*, api=None):
    if sys.platform != "win32" or c.sizeof(PTR) != 8:
        raise LanError("lan_unavailable")
    try:
        if api is None:
            api = c.WinDLL("iphlpapi.dll", winmode=0x800)  # system32 only
            api.GetAdaptersAddresses.argtypes = [U32, U32, PTR, PTR, c.POINTER(U32)]
            api.GetAdaptersAddresses.restype = U32
            api.GetIfEntry2.argtypes = [c.POINTER(IfRow)]
            api.GetIfEntry2.restype = U32
        size = 15000
        for _ in range(3):
            if not 0 < size <= MAX_BUFFER:
                break
            buffer = c.create_string_buffer(size)
            required = U32(size)
            status = api.GetAdaptersAddresses(2, 2 | 4 | 8 | 0x80, None, buffer, c.byref(required))
            if status == 111:
                if required.value <= size:
                    break
                size = required.value
                continue
            if status != 0 or not 0 < required.value <= size:
                break
            return parse_adapters(buffer, required.value, api.GetIfEntry2)
    except LanError:
        raise
    except Exception:
        pass
    raise LanError("lan_unavailable") from None


PRIVATE = tuple(ipaddress.IPv4Network(x) for x in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
VIRTUAL = re.compile(r"(?i)(?:\b(?:tap|tun|vpn|wsl|virtual)\b|wintun|wireguard|openvpn|hyper[- ]?v|vethernet|vmware|virtualbox|loopback|container|wan miniport)")


def private_ipv4(value):
    address = ipaddress.IPv4Address(value)
    if str(address) != value or not any(address in network for network in PRIVATE):
        raise LanError("lan_unavailable")
    return address


def candidates(snapshot):
    found = {}
    try:
        for row in snapshot:
            text = " ".join(row[k] for k in ("name", "description", "alias", "adapter_id"))
            if len(text) > 1800 or VIRTUAL.search(text):
                continue
            if not (row["if_type"] in {6, 71} and row["row_type"] == row["if_type"] and
                    row["oper"] == row["row_oper"] == row["admin"] == row["media_connected"] == 1 and
                    row["tunnel"] == row["row_tunnel"] == 0 and row["flags"] & 0x80 and not row["flags"] & 8 and
                    row["row_flags"] & 5 == 5 and not row["row_flags"] & 0xfa):
                continue
            if not (type(row["metric"]) is int and 0 <= row["metric"] <= 0xffffffff and row["luid"] > 0 and row["index"] > 0):
                continue
            gateway = any(ipaddress.IPv4Address(g) != ipaddress.IPv4Address("0.0.0.0") for g in row["gateways"])
            for unicast in row["addresses"]:
                try:
                    ip = private_ipv4(unicast["ip"])
                    prefix = unicast["prefix"]
                    if not (type(prefix) is int and 1 <= prefix <= 30 and unicast["dad"] == 4 and
                            type(unicast["valid_lifetime"]) is int and type(unicast["preferred_lifetime"]) is int and
                            0 < unicast["valid_lifetime"] <= 0xffffffff and 0 < unicast["preferred_lifetime"] <= 0xffffffff):
                        continue
                    network = ipaddress.IPv4Network(f"{ip}/{prefix}", strict=False)
                    if ip in {network.network_address, network.broadcast_address}:
                        continue
                except (ValueError, LanError):
                    continue
                candidate = dict(ip=str(ip), luid=row["luid"], adapter_id=row["adapter_id"], name=row["name"],
                    metric=row["metric"], if_type=row["if_type"], gateway=gateway)
                identity = (row["luid"], str(ip))
                if identity in found and found[identity] != candidate:
                    raise LanError("lan_unavailable")
                found[identity] = candidate
    except Exception:
        raise LanError("lan_unavailable") from None
    return sorted(found.values(), key=lambda x: (not x["gateway"], x["metric"], x["if_type"] != 6,
                  x["adapter_id"], x["luid"], int(ipaddress.IPv4Address(x["ip"]))))


def select_lan(snapshot):
    eligible = candidates(snapshot)
    if not eligible:
        raise LanError("lan_unavailable")
    return eligible[0]


def confirm_lan(selected, *, snapshot=native_snapshot):
    try:
        if not any(x["luid"] == selected["luid"] and x["ip"] == selected["ip"] for x in candidates(snapshot())):
            raise LanError("lan_changed")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.bind((selected["ip"], 0))
    except Exception:
        raise LanError("lan_changed") from None


def rewrite_endpoints(config, control, ip, certificate, key):
    private_ipv4(ip)
    if config.get("lan_approved") is not True or control.get("lan_approved") is not True or control.get("origins") != [config.get("origin")]:
        raise LanError("lan_templates")
    for value in (config, control):
        if type(value["port"]) is not int or not 1 <= value["port"] <= 65535:
            raise LanError("lan_templates")
        value.update(address=ip, authority=f'{ip}:{value["port"]}', certificate=str(certificate), private_key=str(key))
    config["origin"] = "https://" + config["authority"]
    control["origins"] = [config["origin"]]


def issuer_material(profile, *, physical_path, private_acl):
    """Admission before subprocess; private file hashes remain internal only."""
    try:
        repo = Path(profile["repo_root"])
        tool = physical_path(profile["mkcert_executable"], repo)
        private_acl(tool)
        if tool.stat().st_size != MKCERT_BYTES or hashlib.sha256(tool.read_bytes()).hexdigest() != MKCERT_SHA256:
            raise LanError("lan_tool")
        ca = physical_path(profile["ca_certificate"], repo)
        if ca.name != "rootCA.pem":
            raise LanError("lan_ca")
        directory = physical_path(ca.parent, repo, directory=True)
        private_acl(directory)
        key = physical_path(directory / "rootCA-key.pem", repo)
        def fingerprint(path):
            physical_path(path, repo)
            private_acl(path)
            info = path.stat()
            if not 0 < info.st_size <= 65536:
                raise LanError("lan_ca")
            return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, hashlib.sha256(path.read_bytes()).digest())
        identities = (fingerprint(ca), fingerprint(key))
        ssl.create_default_context(cafile=str(ca))
        return tool, directory, identities, lambda: (fingerprint(ca), fingerprint(key))
    except LanError:
        raise
    except Exception:
        raise LanError("lan_ca") from None


def issue_leaf(profile, run, ip, owned_files, *, physical_path, private_acl, dll_scope, sanitize, runner=subprocess.run):
    try:
        private_ipv4(ip)
        tool, directory, identities, recheck = issuer_material(profile, physical_path=physical_path, private_acl=private_acl)
        run = physical_path(run, Path(profile["repo_root"]), directory=True)
        private_acl(run)
        leaf, key = (run / name for name in LEAF_NAMES)
        if leaf.exists() or key.exists():
            raise LanError("lan_certificate")
        owned_files.update(LEAF_NAMES)  # partial outputs belong to unchanged cleanup
        env = sanitize(os.environ.copy())
        env["CAROOT"] = str(directory)
        failed = False
        try:
            with dll_scope():
                result = runner([str(tool), "-cert-file", str(leaf), "-key-file", str(key), ip],
                    cwd=run, env=env, shell=False, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL, timeout=20, creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        except Exception:
            failed = True
        if recheck() != identities:
            raise LanError("lan_ca")
        if failed or result.returncode != 0:
            raise LanError("lan_certificate")
        for path in (leaf, key):
            physical_path(path, Path(profile["repo_root"]))
            private_acl(path)
            if not 0 < path.stat().st_size <= 65536:
                raise LanError("lan_certificate")
        return leaf, key
    except LanError:
        raise
    except Exception:
        raise LanError("lan_certificate") from None
