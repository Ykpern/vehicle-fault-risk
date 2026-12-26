"""Process a synthetic time series of vehicle health features, detect elevated score intervals and rank explanatory contributing terms."""
from fault_model import risk

def base_run(data):
    threshold = data.get('alert_threshold', 0.5)
    rows = []
    intervals = []
    start = None
    for i, s in enumerate(data['samples']):
        r = risk(s['temperature'], s['vibration'], s['voltage'])
        above = r['risk'] >= threshold
        if above and start is None:
            start = i
        elif not above and start is not None:
            intervals.append([start, i - 1])
            start = None
        rows.append({'sample': i, 'risk': round(r['risk'], 4), 'leading_factor': max(r['contributions'], key=r['contributions'].get), 'alert': above})
    if start is not None:
        intervals.append([start, len(rows) - 1])
    return {'timeline': rows, 'intervals': intervals, 'peak': max((r['risk'] for r in rows), default=0), 'note': 'Untrained illustrative scores only'}


from fault_state_machine import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
