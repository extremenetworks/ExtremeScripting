#!/usr/bin/env python3
"""
Build an LLDP-MED civic location (LCI) hex string from address fields.

Output layout:
  LCI length (1 byte) | What (1 byte) | Country code (2 bytes ASCII) | CAtype elements...
Each CAtype element is:
  CAtype (1 byte) | value length (1 byte) | value (ASCII bytes)

CAtype numbers come from RFC 4776 (they are shown in hex in the breakdown).

Examples:
  python LLDP-lci_civic.py --state NC --city Morrisville --house 2121 --street "RDU Center" --suffix Dr --zip 27560 --ports 1-24
  python LLDP-lci_civic.py            (no arguments: asks for each field, press Enter to skip)
"""

import argparse
import sys

# (argument name, label, RFC 4776 CAtype number in decimal, plain-English hint)
# Order here is the order elements are written into the LCI.
FIELDS = [
    ("state",        "State",                 1,  "2 letter state code. Example: NC"),
    ("county",       "County",                2,  "County name. Example: Wake"),
    ("city",         "City",                  3,  "City name. Example: Morrisville"),
    ("house",        "House Number",          19, "Just the number. Example: 2121"),
    ("house_suffix", "House Number Suffix",   20, "Letter or fraction after the number. Example: A in 2121A, 1/2 in 2121 1/2"),
    ("street_dir",   "Street Direction BEFORE name", 16, "Direction in front of the street name. Example: N in 2121 N Main St"),
    ("street",       "Street Name",           6,  "Name only, no Dr/St/Ave. Example: RDU Center"),
    ("suffix",       "Street Type (suffix)",  18, "The Dr/St/Ave part after the name. Examples: Dr, St, Ave, Rd, Blvd, Ln, Ct"),
    ("post_dir",     "Street Direction AFTER name", 17, "Direction after the street type. Example: NW in 2121 Main St NW"),
    ("zip",          "ZIP Code",              24, "5 digit ZIP. Example: 27560"),
    ("building",     "Building",              25, "Building name or number. Example: Bldg 3"),
    ("floor",        "Floor",                 27, "Floor number. Example: 3"),
    ("room",         "Room",                  28, "Room name or number. Example: IDF-2"),
    ("unit",         "Unit",                  26, "Suite or apartment. Example: Suite 300"),
    ("name",         "Name",                  23, "Business or resident name. Example: Extreme Networks"),
    ("loc",          "Extra Location Info",   22, "Anything else useful. Example: Server closet by lobby"),
]

EXAMPLE = """\
How an address breaks into fields:

   2121   A    N    RDU Center   Dr   NW,  Morrisville,  NC  27560
    |     |    |        |        |    |         |        |     |
  House  House Dir   Street    Street Dir     City     State  ZIP
  Number Suffix BEFORE Name    Type  AFTER
                               (suffix)

Most addresses only need: House Number, Street Name, Street Type, City, State, ZIP.
Leave anything you don't have blank.
"""


class LCIError(ValueError):
    """Raised when an input can't be encoded into a valid LCI."""


def hx(data: bytes) -> str:
    return " ".join(f"{b:02x}" for b in data)


def build_lci(values: dict, country: str = "US", what: int = 1, verbose: bool = True) -> str:
    """Return the LCI as a colon separated hex string.

    Raises LCIError for bad input, so other scripts can catch it
    instead of being stopped.
    """
    country = (country or "").strip().upper()
    if len(country) != 2 or not country.isascii() or not country.isalpha():
        raise LCIError("Country code must be exactly 2 letters (for example US).")
    if what not in (0, 1, 2):
        raise LCIError("What must be 0 (DHCP server), 1 (network element) or 2 (client).")
    country_bytes = country.encode("ascii")

    elements = b""
    lines = []

    for key, label, catype, _ in FIELDS:
        value = (values.get(key) or "").strip()
        if not value:
            continue
        try:
            data = value.encode("ascii")
        except UnicodeEncodeError:
            raise LCIError(f"{label} has a non-ASCII character. Use plain letters only "
                           f"(for example e instead of é).") from None
        if len(data) > 255:
            raise LCIError(f"{label} is too long (max 255 characters).")
        element = bytes([catype, len(data)]) + data
        elements += element
        lines.append(f'{label} ({catype:02X}): "{value}" = {hx(data)} '
                     f"(Length = {len(data)} -> {len(data):02X}) -> {hx(element)} ({len(element)} bytes)")

    if not elements:
        raise LCIError("No address fields given.")

    total = len(elements) + 3  # What byte + 2 byte country code
    if total > 255:
        raise LCIError(f"LCI is {total} bytes, which is over the 255 byte limit.")

    lci = bytes([total, what]) + country_bytes + elements

    if verbose:
        print("1. Encode each CAtype element to ASCII hex:\n")
        print("\n".join(lines))
        print("\n2. Calculate LCI Length:\n")
        print(f"Total element bytes = {len(elements)}")
        print(f"Add 3 bytes (for What + Country Code) = {total} bytes ({total:02X} in hex)\n")

    return ":".join(f"{b:02X}" if i == 0 else f"{b:02x}" for i, b in enumerate(lci))


def main():
    parser = argparse.ArgumentParser(
        description="Build an LLDP-MED civic location (LCI) hex string.",
        epilog=EXAMPLE,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--country", default="US", help="2 letter country code (default US)")
    parser.add_argument("--what", type=int, default=1, choices=(0, 1, 2),
                        help="What value: 0 = DHCP server, 1 = network element (default), 2 = client")
    parser.add_argument("--ports", default=None,
                        help="Switch ports for the command, for example 1-24 or 1:1-1:48 (default all)")
    parser.add_argument("-q", "--quiet", action="store_true", help="Print only the final hex string")
    for key, label, _, hint in FIELDS:
        parser.add_argument(f"--{key.replace('_', '-')}", dest=key, metavar="TEXT", help=f"{label}: {hint}")
    args = parser.parse_args()

    values = {key: getattr(args, key) for key, _, _, _ in FIELDS}

    # No address fields on the command line: ask for them.
    # Prompts go to stderr so -q output stays just the hex string.
    if not any(v and v.strip() for v in values.values()):
        out = sys.stderr
        print(EXAMPLE, file=out)
        print("Enter each field, or press Enter to skip it.\n", file=out)
        try:
            for key, label, _, hint in FIELDS:
                print(f"  ({hint})", file=out)
                print(f"{label}: ", end="", file=out, flush=True)
                values[key] = input().strip()
            if args.ports is None:
                print("  (Example: 1-24, 1:1-1:48, or press Enter for all)", file=out)
                print("Ports: ", end="", file=out, flush=True)
                args.ports = input().strip()
        except (EOFError, KeyboardInterrupt):
            sys.exit("\nCancelled.")
        print(file=out)

    ports = (args.ports or "").strip() or "all"

    try:
        lci = build_lci(values, args.country, args.what, verbose=not args.quiet)
    except LCIError as e:
        sys.exit(str(e))

    if args.quiet:
        print(lci)
        return

    print(f"LCI hex: {lci}\n")
    print("3. Switch commands (EXOS / Switch Engine):\n")
    print("# Turn on LLDP-MED capabilities first (required before the location TLV)")
    print(f"configure lldp ports {ports} advertise vendor-specific med capabilities")
    print("# Set the civic location")
    print(f"configure lldp ports {ports} advertise vendor-specific med location-identification civic-based {lci}")


if __name__ == "__main__":
    main()