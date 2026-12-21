"""Small, dependency-free portfolio demonstrations using synthetic records only.

Run: python -m unittest discover -s examples -v
"""
from datetime import date


def weekly_metrics(incidents, start, end):
    """Count event dates separately from the current active population."""
    if start > end:
        raise ValueError('start must be on or before end')
    def in_period(value):
        return value is not None and start <= date.fromisoformat(value) <= end
    active = [r for r in incidents if r['state'] in {'Open', 'Pending'}]
    return {
        'created': sum(in_period(r['created']) for r in incidents),
        'resolved': sum(in_period(r.get('resolved')) for r in incidents),
        'closed': sum(in_period(r.get('closed')) for r in incidents),
        'current_active': len(active),
        'current_aged_15_plus': sum(r['age_days'] >= 15 for r in active),
    }


def access_findings(accounts, people, as_of):
    """Generate review flags, never an automatic access-removal decision."""
    if len({a['id'] for a in accounts}) != len(accounts):
        raise ValueError('duplicate account id')
    findings = []
    for account in accounts:
        flags = []
        person = people.get(account.get('person_id'))
        if person is None:
            flags.append('identity_unmatched')
        elif person['employment'] == 'Departed':
            flags.append('departed_person')
        if account['role'] == 'Admin':
            flags.append('privileged_review')
        activity = account.get('last_active')
        if activity is None:
            flags.append('activity_unknown')
        elif (as_of - date.fromisoformat(activity)).days >= 90:
            flags.append('inactive_90_plus')
        findings.append({'account_id': account['id'], 'flags': flags,
                         'decision': 'Requires owner review' if flags else 'No rule flags'})
    return findings


def lifecycle(events):
    """Deduplicate immutable IDs, order ISO UTC events, then validate continuity."""
    unique = {}
    for event in events:
        if event['id'] in unique and unique[event['id']] != event:
            raise ValueError('conflicting duplicate event')
        unique[event['id']] = event
    ordered = sorted(unique.values(), key=lambda x: (x['at'], x['id']))
    if not ordered:
        return {'state': None, 'reopens': 0, 'event_count': 0}
    state = ordered[0]['from']
    reopens = 0
    for event in ordered:
        if event['from'] != state:
            raise ValueError('incomplete or inconsistent state sequence')
        if state in {'Resolved', 'Closed'} and event['to'] in {'Open', 'Pending'}:
            reopens += 1
        state = event['to']
    return {'state': state, 'reopens': reopens, 'event_count': len(ordered)}
