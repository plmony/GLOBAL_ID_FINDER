import csv
import io
import re
from collections import defaultdict

HEADERS = ("#", "Order Number", "Customer Number", "Site", "Global ID")
TEMPLATE = 'username = ""\npassword = ""\nsecurity_token = ""\ndomain = "login"'


class InputError(ValueError):
    pass


def credentials(raw):
    # Password inputs can strip newlines when pasting.
    fields = {}
    rest = raw.strip()
    while rest:
        match = re.match(r'(username|password|security_token|domain)\s*=\s*"([^"\r\n]*)"', rest)
        if not match or match[1] in fields:
            raise InputError("Vérifiez le format des quatre lignes de connexion.")
        fields[match[1]] = match[2]
        rest = rest[match.end():].strip()
    if len(fields) != 4 or not all(fields.values()):
        raise InputError("Renseignez les quatre paramètres Salesforce.")
    if fields["domain"] not in ("login", "test"):
        raise InputError("Le domaine doit être login ou test.")
    return fields


def orders(raw):
    raw = raw.lstrip("\ufeff").strip("\r\n")
    first = next((line for line in raw.splitlines() if line.strip()), "")
    sep = max(("\t", ";", ","), key=first.count)
    rows = []
    for n, line in enumerate(csv.reader(io.StringIO(raw), delimiter=sep), 1):
        cells = [s.strip() for s in line]
        if not any(cells):
            continue
        if not rows and [s.lower() for s in cells] == [s.lower() for s in HEADERS[1:4]]:
            continue
        if len(cells) != 3 or not all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,99}", s) for s in cells):
            raise InputError(f"Ligne {n} : vérifiez les trois colonnes et les identifiants.")
        rows.append(tuple(cells))
    if not rows:
        raise InputError("Ajoutez au moins une commande.")
    return rows


def market(site):
    return "GB" if site.lower() == "dior_gb" else "FR"


def lookup(sf, rows):
    groups = defaultdict(dict)
    for _, customer, site in rows:
        groups[market(site)][customer] = None
    found = defaultdict(set)
    for country, customers in groups.items():
        ids = list(customers)
        for start in range(0, len(ids), 100):
            keys = ",".join(f"'ECOMMERCE{c}{country}'" for c in ids[start:start + 100])
            query = (
                "SELECT System_Consumer__c,System_Identifier__c FROM External_Identifier__c "
                "WHERE Name = 'Ecommerce' AND System_Market__c IN ('GB','FR') "
                f"AND System_Identifier_Unique_Id__c IN ({keys})"
            )
            for record in sf.query_all_iter(query):
                if record["System_Consumer__c"]:
                    found[country, str(record["System_Identifier__c"])].add(record["System_Consumer__c"])
    result = []
    conflicts = 0
    for i, (order, customer, site) in enumerate(rows, 1):
        matches = found[market(site), customer]
        conflicts += len(matches) > 1
        result.append((i, order, customer, site, next(iter(matches)) if len(matches) == 1 else ""))
    return result, conflicts


def export(rows, sep=";"):
    out = io.StringIO()
    writer = csv.writer(out, delimiter=sep)
    writer.writerow(HEADERS)
    writer.writerows(rows)
    return out.getvalue()
