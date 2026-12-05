# Cleartext

Masks a few structured identifiers in plain text.

- email addresses
- Indian mobile numbers, with an optional `+91` or a leading `0`
- PAN, five letters then four digits then a letter, any case
- Aadhaar only when it is written as four-four-four, with spaces or hyphens
- payment card numbers of 13 to 19 digits that pass the Luhn check

A bare 12-digit string is left alone. Years, room numbers, and amounts like 399 are left alone. A PAN sitting inside a GSTIN is left alone, because there is no word break in front of it.

```bash
PYTHONPATH=src python3 -m cleartext examples/note.txt
```

```
Priya mailed [email] about the refund.
PAN on the form: [pan]
Call [phone] after 6.
Aadhaar as written: [aadhaar]
Card: [card]
The mess bill was 399 in 2024.
```

`--counts` prints the tally on stderr. With no file, it reads stdin.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

No third-party packages.
