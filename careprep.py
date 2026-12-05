"""Local appointment notes organizer. No diagnosis, advice or network access."""
import argparse
from datetime import date
import json
from pathlib import Path
import sys


def text(value, label, maximum=2000):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError(f'{label} must be nonempty text of at most {maximum} characters')
    if any(ord(c) < 32 and c not in '\n\t' for c in value):
        raise ValueError(f'{label} contains unsupported control characters')
    return value.strip()


def day(value):
    if not isinstance(value, str) or len(value) != 10:
        raise ValueError('Dates must use YYYY-MM-DD')
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise ValueError('Dates must be valid YYYY-MM-DD dates') from None
    if parsed.isoformat() != value:
        raise ValueError('Dates must use YYYY-MM-DD')
    return value


def normalize(data):
    if not isinstance(data, dict) or set(data) - {'appointment', 'purpose', 'events', 'questions'}:
        raise ValueError('Expected an object with appointment, purpose, events and questions only')
    appointment = day(data.get('appointment'))
    purpose = text(data.get('purpose'), 'Purpose', 500)
    events, questions = data.get('events', []), data.get('questions', [])
    if not isinstance(events, list) or len(events) > 100:
        raise ValueError('Events must be a list of at most 100 items')
    if not isinstance(questions, list) or len(questions) > 30:
        raise ValueError('Questions must be a list of at most 30 items')
    clean = []
    for event in events:
        if not isinstance(event, dict) or set(event) != {'date', 'note'}:
            raise ValueError('Each event needs only date and note')
        clean.append({'date': day(event['date']), 'note': text(event['note'], 'Event note')})
    return {'appointment': appointment, 'purpose': purpose,
            'events': sorted(clean, key=lambda item: item['date']),
            'questions': [text(q, 'Question', 500) for q in questions]}


def render(data):
    """Plain text preserves notes without interpreting them as markup."""
    data = normalize(data)
    lines = ['CAREPREP | VISIT NOTES', '=' * 45,
             'Appointment: ' + data['appointment'], '', 'PURPOSE', data['purpose'], '',
             'TIMELINE (oldest first)']
    for event in data['events']:
        lines += [event['date'], *('  ' + line for line in event['note'].splitlines()), '']
    if not data['events']:
        lines.append('(No events entered)')
    lines += ['', 'QUESTIONS (your order)']
    for i, question in enumerate(data['questions'], 1):
        lines += [f'{i}. ' + question, '   Notes: __________________________________________']
    if not data['questions']:
        lines.append('(No questions entered)')
    lines += ['', 'AFTER THE VISIT', 'What was discussed: ___________________________________',
              'Agreed next steps: ____________________________________',
              '', 'Prepared from your entries; not a medical assessment.',
              'Review the summary before sharing it.']
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='Local JSON notes file')
    parser.add_argument('output', type=Path, help='New plain-text summary; existing files are never overwritten')
    args = parser.parse_args(argv)
    try:
        with args.input.open('rb') as source:
            raw = source.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError('Input must be at most 1 MB')
        summary = render(json.loads(raw.decode('utf-8')))
        with args.output.open('x', encoding='utf-8') as target:
            target.write(summary)
    except (OSError, ValueError, UnicodeError) as exc:
        # Avoid echoing input content or private filesystem paths into logs.
        message = str(exc) if isinstance(exc, ValueError) and not isinstance(exc, (json.JSONDecodeError, UnicodeError)) else 'Cannot read input or create output; check JSON format, paths and whether output already exists'
        print('CarePrep: ' + message, file=sys.stderr)
        return 2
    print('Visit summary created locally. Review before sharing.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
