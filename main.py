import json
import sys
from utils.classifier import detect_type, detect_severity
from models.incident import NetworkIncident, AppIncident, SecurityIncident, batch_incidents
from models.report import ReportGenerator
import services.servicenow as snow
import services.jira as jira
import services.azure_boards as azure

def load_incidents(filepath='data/incidents.json'):
    with open(filepath) as f:
        raw = json.load(f)
    incidents = []
    for record in raw:
        text = record['title'] + ' ' + record['description']
        inc_type = detect_type(text)
        kwargs = {
            'id': record['id'],
            'title': record['title'],
            'description': record['description'],
            'reported_by': record['reported_by'],
            'timestamp': record['timestamp'],
            'assigned_team': record['assigned_team']
        }
        if inc_type == 'network':
            inc = NetworkIncident(**kwargs)
        elif inc_type == 'security':
            inc = SecurityIncident(**kwargs)
        else:
            inc = AppIncident(**kwargs)
        inc.classify(detect_severity)
        incidents.append(inc)
    return incidents

def main():
    # Optional: filter by --severity critical
    severity_filter = None
    if '--severity' in sys.argv:
        idx = sys.argv.index('--severity')
        if idx + 1 < len(sys.argv):
            severity_filter = sys.argv[idx + 1]

    print('Loading incidents...')
    incidents = load_incidents()
    incidents.sort()  # sorts by severity (critical first)

    if severity_filter:
        incidents = [i for i in incidents if i.severity == severity_filter]
        print(f'Filtered to {len(incidents)} incidents with severity={severity_filter}')

    print(f'\nProcessing {len(incidents)} incidents in batches...\n')

    for batch in batch_incidents(incidents, batch_size=3):
        for incident in batch:
            print(f'Processing {incident.id}: {incident.title[:50]}')
            incident.ticket_ids['snow']  = snow.create_ticket(incident)
            incident.ticket_ids['jira']  = jira.create_ticket(incident)
            incident.ticket_ids['azure'] = azure.create_ticket(incident)
            print(f'  Tickets: SNOW={incident.ticket_ids["snow"]} | Jira={incident.ticket_ids["jira"]} | Azure={incident.ticket_ids["azure"]}\n')

    print('\nGenerating report...')
    report = ReportGenerator(incidents)
    report.generate_html()
    report.export_json()
    print('\nDone! Open output/report.html in your browser.')

if __name__ == '__main__':
    main()