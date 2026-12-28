"""C02-B.1 private drawing contract. Constants only, no populated rows."""
STEM = "ORION-AGX-Orin-Preview"
LIBRARY = STEM + ".kicad_sym"
SHEET = STEM + ".kicad_sch"
PROJECT = STEM + ".kicad_pro"
NATIVE = (PROJECT, SHEET, LIBRARY, "sym-lib-table")
NICK = "ORION_PRIVATE_PREVIEW"
PART = "Jetson_AGX_Orin_64GB_PREVIEW"
VALUE = "JETSON_AGX_ORIN_64GB"
IDENTITY = NICK + ":" + PART
TITLE = "NVIDIA Jetson AGX Orin 64GB"
OWNER = "ABDERRAHIM AKABL"
STATUS = "RESTRICTED ENGINEERING PREVIEW"
WARNINGS = ("ELECTRICALLY UNQUALIFIED", "DO NOT CONNECT",
            "NO FOOTPRINT ASSIGNED", "NOT FOR MANUFACTURING")
TABLE = ('(sym_lib_table (version 7) (lib (name "' + NICK + '") (type "KiCad") '
         '(uri "${KIPRJMOD}/' + LIBRARY + '") (options "") (descr "Private inspection only")))\n')
ROWS = (
    ("01   /   MAIN INPUTS AND GROUND BANKS", (1,2,3,4,5,6)),
    ("02   /   STANDBY, CONTROL AND IDENTIFICATION", (7,8,9,10,30,25)),
    ("03   /   UPHY, CLOCKS AND ETHERNET", (12,13,14,15,16,21)),
    ("04   /   CAMERA, DISPLAY, USB AND MEDIA", (17,18,19,20,27,28)),
    ("05   /   PERIPHERALS, DEBUG AND RESERVED", (22,23,24,26,29,11)),
)
# Electrical type remains a candidate even on a slot without an extra hold.
TAGS = dict(input="IN", output="OUT", power_in="PWR", bidirectional="I/O",
            open_collector="OC", unspecified="?", no_connect="NC", passive="PASS")
HOLDS = dict(DIRECTION_HOLD="BLOCK", DRIVE_HOLD="BLOCK", LEGACY_OPEN="LEGACY NC",
             COMMERCIAL_OPEN="JAO NC", RESERVED_OPEN="RSVD NC", PRESENCE_LOOP="LOOP",
             INTERNAL_GROUND_ID="ID GND", INTERNAL_OPEN_ID="ID OPEN",
             MANDATORY_0R_GROUND="0R TO GND", RTC_LIMIT_HOLD="V LIMIT",
             INTERFACE_REVIEW="REVIEW", MODE_REVIEW="MODE", STRAP_REVIEW="STRAP",
             TEMPLATE_QUARANTINE="QUAR", UNUSED_CLOCK="UNUSED")
# Stroke and fill pairs for strong print contrast. Every color has a textual equivalent.
PALETTE = {
    "block": ("167 38 63 1", "255 210 220 1"),
    "quarantine": ("96 65 153 1", "236 226 255 1"),
    "open": ("74 91 113 1", "232 239 247 1"),
    "review": ("159 82 26 1", "255 236 208 1"),
}
HEADERS = ("211 233 250 1", "203 237 234 1", "215 229 255 1", "227 223 253 1", "212 235 240 1")
