from datetime import datetime

SEVERITY_ORDER = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}

class Incident:
    def __init__(self, id, title, description, reported_by, timestamp, assigned_team):
        self.id = id
        self.title = title
        self.description = description
        self.reported_by = reported_by
        self.timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        self.assigned_team = assigned_team
        self._severity = None
        self.ticket_ids = {}

    def classify(self):
        raise NotImplementedError('Subclasses must implement classify()')

    @property
    def severity(self):
        return self._severity

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'reported_by': self.reported_by,
            'timestamp': str(self.timestamp),
            'assigned_team': self.assigned_team,
            'severity': self._severity,
            'ticket_ids': self.ticket_ids
        }

    def __str__(self):
        return f'[{self.id}] {self.title} | Severity: {self._severity}'

    def __repr__(self):
        return f'Incident(id={self.id}, severity={self._severity})'

    def __lt__(self, other):
        return SEVERITY_ORDER.get(self._severity, 9) < SEVERITY_ORDER.get(other._severity, 9)


class NetworkIncident(Incident):
    def __init__(self, affected_host='unknown', protocol='unknown', **kwargs):
        super().__init__(**kwargs)
        self.affected_host = affected_host
        self.protocol = protocol

    def classify(self, detect_severity_fn):
        self._severity = detect_severity_fn(self.title + ' ' + self.description)

    def escalate(self):
        print(f'[ESCALATE] Paging on-call network team for {self.id}')


class AppIncident(Incident):
    def __init__(self, app_name='unknown', error_code='unknown', **kwargs):
        super().__init__(**kwargs)
        self.app_name = app_name
        self.error_code = error_code

    def classify(self, detect_severity_fn):
        self._severity = detect_severity_fn(self.title + ' ' + self.description)

    def get_stack_trace(self):
        return f'[STACK TRACE] Log snippet for {self.id}: <no stack trace in mock mode>'


class SecurityIncident(Incident):
    def __init__(self, threat_type='unknown', source_ip='0.0.0.0', **kwargs):
        super().__init__(**kwargs)
        self.threat_type = threat_type
        self.source_ip = source_ip

    def classify(self, detect_severity_fn):
        self._severity = detect_severity_fn(self.title + ' ' + self.description)

    def notify_soc(self):
        print(f'[SOC ALERT] Security incident {self.id} reported to SOC team!')


class IncidentIterator:
    def __init__(self, incidents, severity_filter=None):
        self.incidents = incidents
        self.severity_filter = severity_filter
        self._filtered = [i for i in incidents if severity_filter is None or i.severity == severity_filter]
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._index >= len(self._filtered):
            raise StopIteration
        item = self._filtered[self._index]
        self._index += 1
        return item


def batch_incidents(incidents, batch_size=3):
    """Yield incidents in batches of batch_size."""
    for i in range(0, len(incidents), batch_size):
        yield incidents[i: i + batch_size]