#!/usr/bin/env python3
"""subnet-calc: calculate subnet details from an IPv4 address/CIDR.

Usage:
    python3 subnet_calc.py 192.168.1.10/24
    python3 subnet_calc.py 10.0.0.5/8 --split 4
    python3 subnet_calc.py 192.168.1.0/24 --split 4 --list

Zero dependencies, standard library only.
"""

import argparse
import ipaddress
import sys


def parse_target(value):
    """Parse 'IP/prefix' or 'IP/netmask' into an IPv4Interface."""
    try:
        return ipaddress.IPv4Interface(value)
    except ValueError as exc:
        raise SystemExit(f"error: invalid address/CIDR: {value} ({exc})")


def describe(iface):
    """Return an ordered list of (label, value) rows for one interface."""
    net = iface.network
    hosts = list(net.hosts())
    if net.prefixlen == 32:
        first = last = str(net.network_address)
        usable = 1
    elif net.prefixlen == 31:
        first = str(net.network_address)
        last = str(net.broadcast_address)
        usable = 2
    else:
        first = str(hosts[0]) if hosts else "-"
        last = str(hosts[-1]) if hosts else "-"
        usable = len(hosts)

    rows = [
        ("Address", str(iface.ip)),
        ("CIDR", f"{iface.ip}/{net.prefixlen}"),
        ("Netmask", str(net.netmask)),
        ("Wildcard mask", str(net.hostmask)),
        ("Network", str(net.network_address)),
        ("Broadcast", str(net.broadcast_address)),
        ("First usable", first),
        ("Last usable", last),
        ("Total addresses", str(net.num_addresses)),
        ("Usable hosts", str(usable)),
        ("Class", ip_class(iface.ip)),
        ("Private", "yes" if iface.ip.is_private else "no"),
    ]
    return rows


def ip_class(ip):
    """Return the legacy class (A/B/C/D/E) of an IPv4 address."""
    first = int(str(ip).split(".")[0])
    if first < 128:
        return "A"
    if first < 192:
        return "B"
    if first < 224:
        return "C"
    if first < 240:
        return "D (multicast)"
    return "E (reserved)"


def print_rows(rows):
    width = max(len(label) for label, _ in rows)
    for label, value in rows:
        print(f"{label:<{width}}  {value}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Calculate subnet details from an IPv4 address/CIDR."
    )
    parser.add_argument("target", help="e.g. 192.168.1.10/24 or 10.0.0.5/255.255.255.0")
    parser.add_argument(
        "--split",
        type=int,
        metavar="N",
        help="split the network into N equal subnets (N must be a power of 2)",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="with --split, list every resulting subnet",
    )
    args = parser.parse_args(argv)

    iface = parse_target(args.target)
    print_rows(describe(iface))

    if args.split is not None:
        if args.split < 1 or args.split & (args.split - 1):
            raise SystemExit("error: --split N must be a power of 2 (1, 2, 4, 8, ...)")
        try:
            subnets = list(iface.network.subnets(args.split.bit_length() - 1))
        except ValueError as exc:
            raise SystemExit(f"error: cannot split: {exc}")
        print()
        print(f"Split into {len(subnets)} subnets:")
        for sub in subnets:
            print(f"  {sub}  ({sub.num_addresses} addresses)")
            if args.list:
                print(f"    network: {sub.network_address}  broadcast: {sub.broadcast_address}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
