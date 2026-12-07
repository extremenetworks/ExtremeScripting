# LLDP Civic Location (LCI) Builder
## Description
This python script turns a street address into EXOS LLDP-MED civic location commands.
The script runs on a laptop or server. It does not run on an EXOS switch and does not connect to one. It prints the commands so they can be pasted into the switch CLI or added to a config script.
 
LLDP-MED lets a switch tell connected phones and other endpoints where they are physically located. That location is used for things like E911, so an emergency call can be routed with a real street address.
 
EXOS takes the civic location as a single hex string, so every address has to be hand encoded before it can be configured
- *Hand Encoding - Each part of the address (state, city, street, ZIP) has to be given its RFC 4776 CAtype number, its length counted, and every letter converted to ASCII hex. A total length byte, a What byte and the country code are then added to the front. One wrong byte and the location is wrong or the command is rejected.*
 
Doing this by hand for every site, building or closet is slow and easy to get wrong, and the mistakes are hard to spot by looking at a long string of hex.
### BENEFIT
Anyone configuring LLDP-MED location on EXOS can enter a normal address and get a correct, ready to paste command. No byte counting, no ASCII tables, and the breakdown shows exactly how each field was encoded so the result can be checked.
### FEATURE
LLDP-lci_civic.py builds the full LCI (Location Configuration Information) hex string from address fields and prints the EXOS commands to apply it.
 
Each field is encoded as `CAtype | length | ASCII text`, the header (`length | What | country code`) is added to the front, and the length is calculated automatically. The script prints a step by step breakdown of every field so the encoding can be compared against a known good value or a packet capture.
Fields can be passed on the command line, or the script will ask for each one with an example of what to enter.
#### LLDP-lci_civic.py script
The LLDP-lci_civic.py script is a single file with no extra packages. Network engineers can use it as is, or use the `build_lci()` function in their own Python tools to generate location strings for many sites at once.
 
```
E.g. The address 2121 RDU Center Dr, Morrisville, NC 27560 becomes:
    31:01:55:53:01:02:4e:43:03:0b:4d:6f:72:72:69:73:76:69:6c:6c:65:13:04:32:31:32:31:06:0a:52:44:55:20:43:65:6e:74:65:72:12:02:44:72:18:05:32:37:35:36:30
 
    31                       LCI length (49 bytes)
    01                       What (1 = network element / switch)
    55 53                    Country code "US"
    01 02 4e 43              State     "NC"
    03 0b 4d 6f ... 65       City      "Morrisville"
    13 04 32 31 32 31        House     "2121"
    06 0a 52 44 ... 72       Street    "RDU Center"
    12 02 44 72              Suffix    "Dr"
    18 05 32 37 35 36 30     ZIP       "27560"
```
### Address fields
The address is split into separate fields. Most addresses only need **House Number, Street Name, Street Type, City, State and ZIP**. Leave anything else blank.
```
   2121   A    N    RDU Center   Dr   NW,  Morrisville,  NC  27560
    |     |    |        |        |    |         |        |     |
  House  House Dir   Street    Street Dir     City     State  ZIP
  Number Suffix BEFORE Name    Type  AFTER
                               (suffix)
```
 
| Option | Field | CAtype (hex) | What to enter | Example |
|---|---|---|---|---|
| `--state` | State | 01 | 2 letter state code | `NC` |
| `--county` | County | 02 | County name | `Wake` |
| `--city` | City | 03 | City name | `Morrisville` |
| `--house` | House Number | 13 | Just the number | `2121` |
| `--house-suffix` | House Number Suffix | 14 | Letter or fraction after the number | `A` (2121A) |
| `--street-dir` | Street Direction BEFORE name | 10 | Direction in front of the street name | `N` (N Main St) |
| `--street` | Street Name | 06 | Name only, no Dr/St/Ave | `RDU Center` |
| `--suffix` | Street Type (suffix) | 12 | The Dr/St/Ave part | `Dr`, `St`, `Ave`, `Rd`, `Blvd` |
| `--post-dir` | Street Direction AFTER name | 11 | Direction after the street type | `NW` (Main St NW) |
| `--zip` | ZIP Code | 18 | 5 digit ZIP | `27560` |
| `--building` | Building | 19 | Building name or number | `Bldg 3` |
| `--floor` | Floor | 1B | Floor number | `3` |
| `--room` | Room | 1C | Room name or number | `IDF-2` |
| `--unit` | Unit | 1A | Suite or apartment | `Suite 300` |
| `--name` | Name | 17 | Business or resident name | `Extreme Networks` |
| `--loc` | Extra Location Info | 16 | Anything else useful | `Server closet by lobby` |
 
### Files
* [LLDP-lci_civic.py](LLDP-lci_civic.py)
* [README.md](README.md)
* [RFC 4776 - DHCP Option for Civic Addresses Configuration Information](https://www.rfc-editor.org/rfc/rfc4776)
* [EXOS Command: configure lldp ports vendor-specific med location-identification](https://documentation.extremenetworks.com/Switch%20Engine%20v33.1.1%20Command%20References/GUID-7F79DF79-3168-424A-86D1-4D2C36B099B0.shtml)
 
### Requirements
- Python 3.8 and later. No extra packages.
- To apply the output: an EXOS / Switch Engine switch with LLDP enabled on the ports.
- LLDP-MED capabilities must be advertised before the location TLV. The script prints that command first.
 
### Usage
`python LLDP-lci_civic.py [-h] [--country COUNTRY] [--what WHAT] [--ports PORTS] [-q] [address fields]`
 
Command line parameters:
```
  -h, --help           show this help message and exit
  --country COUNTRY    2 letter country code (default US)
  --what WHAT          What value: 0 = DHCP server, 1 = network element
                       (default), 2 = client
  --ports PORTS        Switch ports for the command, for example 1-24 or
                       1:1-1:48 (default all)
  -q, --quiet          Print only the final hex string
  --state TEXT         State: 2 letter state code. Example: NC
  --county TEXT        County: County name. Example: Wake
  --city TEXT          City: City name. Example: Morrisville
  --house TEXT         House Number: Just the number. Example: 2121
  --house-suffix TEXT  House Number Suffix: Letter or fraction after the
                       number. Example: A in 2121A, 1/2 in 2121 1/2
  --street-dir TEXT    Street Direction BEFORE name: Direction in front of the
                       street name. Example: N in 2121 N Main St
  --street TEXT        Street Name: Name only, no Dr/St/Ave. Example:
                       RDU Center
  --suffix TEXT        Street Type (suffix): The Dr/St/Ave part after the
                       name. Examples: Dr, St, Ave, Rd, Blvd, Ln, Ct
  --post-dir TEXT      Street Direction AFTER name: Direction after the street
                       type. Example: NW in 2121 Main St NW
  --zip TEXT           ZIP Code: 5 digit ZIP. Example: 27560
  --building TEXT      Building: Building name or number. Example: Bldg 3
  --floor TEXT         Floor: Floor number. Example: 3
  --room TEXT          Room: Room name or number. Example: IDF-2
  --unit TEXT          Unit: Suite or apartment. Example: Suite 300
  --name TEXT          Name: Business or resident name. Example: Extreme
                       Networks
  --loc TEXT           Extra Location Info: Anything else useful. Example:
                       Server closet by lobby
```
or
If no address fields are specified, LLDP-lci_civic.py will prompt for the information. Press Enter to skip a field:
```
# python LLDP-lci_civic.py
Enter each field, or press Enter to skip it.
 
  (2 letter state code. Example: NC)
State: NC
  (County name. Example: Wake)
County:
  (City name. Example: Morrisville)
City: Morrisville
  (Just the number. Example: 2121)
House Number: 2121
...
  (Example: 1-24, 1:1-1:48, or press Enter for all)
Ports: 1-24
```
is the same as:
```
# python LLDP-lci_civic.py --state NC --city Morrisville --house 2121 --street "RDU Center" --suffix Dr --zip 27560 --ports 1-24
```
 
#### Example 1
In this example, we build the location for 2121 RDU Center Dr, Morrisville, NC 27560 on ports 1-24.
The output has three parts: how each field was encoded, how the length was calculated, and the switch commands.
 
By comparing each field line with the final string, you can see exactly which bytes came from which part of the address.
 
```
# python LLDP-lci_civic.py --state NC --city Morrisville --house 2121 --street "RDU Center" --suffix Dr --zip 27560 --ports 1-24
1. Encode each CAtype element to ASCII hex:
 
State (01): "NC" = 4e 43 (Length = 2 -> 02) -> 01 02 4e 43 (4 bytes)
City (03): "Morrisville" = 4d 6f 72 72 69 73 76 69 6c 6c 65 (Length = 11 -> 0B) -> 03 0b 4d 6f 72 72 69 73 76 69 6c 6c 65 (13 bytes)
House Number (13): "2121" = 32 31 32 31 (Length = 4 -> 04) -> 13 04 32 31 32 31 (6 bytes)
Street Name (06): "RDU Center" = 52 44 55 20 43 65 6e 74 65 72 (Length = 10 -> 0A) -> 06 0a 52 44 55 20 43 65 6e 74 65 72 (12 bytes)
Street Type (suffix) (12): "Dr" = 44 72 (Length = 2 -> 02) -> 12 02 44 72 (4 bytes)
ZIP Code (18): "27560" = 32 37 35 36 30 (Length = 5 -> 05) -> 18 05 32 37 35 36 30 (7 bytes)
 
2. Calculate LCI Length:
 
Total element bytes = 46
Add 3 bytes (for What + Country Code) = 49 bytes (31 in hex)
 
LCI hex: 31:01:55:53:01:02:4e:43:03:0b:4d:6f:72:72:69:73:76:69:6c:6c:65:13:04:32:31:32:31:06:0a:52:44:55:20:43:65:6e:74:65:72:12:02:44:72:18:05:32:37:35:36:30
 
3. Switch commands (EXOS / Switch Engine):
 
# Turn on LLDP-MED capabilities first (required before the location TLV)
configure lldp ports 1-24 advertise vendor-specific med capabilities
# Set the civic location
configure lldp ports 1-24 advertise vendor-specific med location-identification civic-based 31:01:55:53:01:02:4e:43:03:0b:4d:6f:72:72:69:73:76:69:6c:6c:65:13:04:32:31:32:31:06:0a:52:44:55:20:43:65:6e:74:65:72:12:02:44:72:18:05:32:37:35:36:30
```
#### Example 2
This example shows an office address with a suite and floor on a stacked switch, ports 1:1-1:48.
 
Only the commands are shown below. Extra fields such as `--unit` and `--floor` are simply added to the end of the string, and the length byte grows to match.
```
# python LLDP-lci_civic.py --house 2121 --street "RDU Center" --suffix Dr --city Morrisville --state NC --zip 27560 --unit "Suite 300" --floor 3 --ports 1:1-1:48
...
3. Switch commands (EXOS / Switch Engine):
 
# Turn on LLDP-MED capabilities first (required before the location TLV)
configure lldp ports 1:1-1:48 advertise vendor-specific med capabilities
# Set the civic location
configure lldp ports 1:1-1:48 advertise vendor-specific med location-identification civic-based 3F:01:55:53:01:02:4e:43:03:0b:4d:6f:72:72:69:73:76:69:6c:6c:65:13:04:32:31:32:31:06:0a:52:44:55:20:43:65:6e:74:65:72:12:02:44:72:18:05:32:37:35:36:30:1b:01:33:1a:09:53:75:69:74:65:20:33:30:30
```
To get only the hex string, for use in another script, add `-q`:
```
# python LLDP-lci_civic.py -q --state NC --city Morrisville --house 2121 --street "RDU Center" --suffix Dr --zip 27560
31:01:55:53:01:02:4e:43:03:0b:4d:6f:72:72:69:73:76:69:6c:6c:65:13:04:32:31:32:31:06:0a:52:44:55:20:43:65:6e:74:65:72:12:02:44:72:18:05:32:37:35:36:30
```
#### Example 3
This example shows what happens when an input is not valid. The script stops with a plain message and does not print a command, so a bad string never makes it onto a switch.
 
Each field is limited to 255 characters, the whole LCI must fit in 255 bytes, and the country code must be exactly 2 letters.
```
# python LLDP-lci_civic.py --country USA --state NC
Country code must be exactly 2 letters (for example US).
 
# python LLDP-lci_civic.py --street "a street name longer than 255 characters ..."
Street Name is too long (max 255 characters).
```
 
### Notes
- Text is encoded as plain ASCII, so avoid accented characters.
- These commands are for EXOS / Switch Engine. Fabric Engine (VOSS) does not use hex for this. It uses `lldp location-identification civic-address` with plain text fields on the interface.
 
## Disclaimer
This script is provided as is, with no warranty of any kind. It is not an Extreme Networks product and is not supported by Extreme Networks.
Always check the generated location on a test port, and confirm it with your E911 provider, before rolling it out. The author is not responsible for incorrect locations, failed emergency call routing, or any other problem that comes from using this script.
 