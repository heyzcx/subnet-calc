# subnet-calc

Calculate subnet details from an IPv4 address/CIDR — zero-dependency Python CLI.

## Usage

```bash
python3 subnet_calc.py 192.168.1.10/24
python3 subnet_calc.py 10.0.0.5/8 --split 4
python3 subnet_calc.py 192.168.1.0/24 --split 4 --list
```

Netmask notation works too: `python3 subnet_calc.py 10.0.0.5/255.255.255.0`.

## Output

For `192.168.1.10/24`:

```
Address          192.168.1.10
CIDR             192.168.1.10/24
Netmask          255.255.255.0
Wildcard mask    0.0.0.255
Network          192.168.1.0
Broadcast        192.168.1.255
First usable     192.168.1.1
Last usable      192.168.1.254
Total addresses  256
Usable hosts     254
Class            C
Private          yes
```

## Options

- `--split N` — split the network into N equal subnets (N must be a power of 2).
- `--list` — with `--split`, also show each subnet's network and broadcast address.

Edge cases `/31` (point-to-point, 2 usable) and `/32` (single host) are handled.

## Requirements

Python 3.8+; standard library only, nothing to install.
