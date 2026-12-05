# CarePrep

Bring a clearer timeline and your own questions to an appointment. CarePrep turns a local JSON notes file into a plain-text visit summary with dated events, questions in your preferred order and room for follow-up notes.

Original, dependency-free Python project. It organizes what you enter; it does not diagnose, prioritize symptoms or recommend treatment.

## Try the fictional example

Requires Python 3.9 or newer. No installation, account or network connection needed.

```sh
python3 careprep.py example.json visit-notes.txt
python3 -m unittest -v
```

Open `visit-notes.txt` in a text editor to review and print. Choose a new output filename each time: existing files are never overwritten. This first version is a command-line tool, not a browser app or PDF generator. Printing and pagination depend on your editor and have not been tested.

## Prepare your notes

Copy `example.json` outside the repository. Set `appointment` to a YYYY-MM-DD date and `purpose` to your reason for the visit. Each optional event has `date` and `note`; each optional question is a string. Events sort oldest first, retaining input order within the same day. Questions retain your order. Dates are recorded as entered, without inferring urgency or whether an event happened before the appointment.

Keep sensitive files outside the repository and any synced folders if you want them only on this device. Input and output are **unencrypted files**. CarePrep makes no network requests, stores no additional history and does not echo notes on validation failures. Your operating system, editor, backups and printer may retain copies. Review before choosing to share or print.

Limits: 1 MB input, 100 events, 30 questions; purpose up to 500 characters, event notes up to 2,000 and questions up to 500. Unknown fields are rejected to prevent silently dropping information. All public examples are fictional.

## Development

Tests cover stable timeline ordering, preserved question order, invalid dates and fields, control characters, plain-text rendering, output overwrite protection and malformed input. Future possibilities: local form entry and editable visit templates. MIT licensed.
