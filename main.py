from json import dump as json_dump
from unicodedata import normalize
from os import path, utime
import email.utils as eut
from requests import get
from csv import reader

SEPARATOR = ":"
SAVE_FILE_PATH = path.join(path.dirname(path.abspath(__file__)), "oui.json")

URL = "https://standards-oui.ieee.org/oui/oui.csv"
HEADERS = {
	"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
	"Accept": "text/csv,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
	"Referer": "https://standards-oui.ieee.org/",
}



response = get(URL, headers = HEADERS)
response.raise_for_status()

lines = response.text.splitlines()
csv = reader(lines); next(csv)

ouis: dict[str, str] = {}

for row in csv:
	if len(row) < 3: continue

	mac    = row[1].strip()
	vendor = row[2].strip()

	if mac:
		mac    = SEPARATOR.join( mac[i:i+2] for i in range(0, 6, 2) )
		vendor = " ".join( normalize("NFKD", vendor).encode("ascii", "ignore").decode("ascii").split() )
		
		ouis[mac] = vendor

with open(SAVE_FILE_PATH, "w", encoding = "utf-8") as file:
	json_dump(ouis, file, indent = 4, ensure_ascii = False)

last_modified = response.headers.get("Last-Modified", None)
if last_modified:
	print(f"Last Updated: {last_modified}")
	new_timestamp = eut.parsedate_to_datetime(last_modified).timestamp()
	utime(SAVE_FILE_PATH, (new_timestamp, new_timestamp))

print(f"Saved {len(ouis)} OUI's to {SAVE_FILE_PATH}")