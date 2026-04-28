from config import MOCK_API, AZURE_ORG, AZURE_PROJECT, AZURE_PAT
from utils.decorators import log_call, retry
import requests, base64, itertools

_counter = itertools.count(1)

@log_call
@retry(times=3)
def create_ticket(incident):
    priority_map = {'critical': 1, 'high': 2, 'medium': 3, 'low': 4}
    payload = [
        {'op': 'add', 'path': '/fields/System.Title', 'value': incident.title},
        {'op': 'add', 'path': '/fields/Microsoft.VSTS.Common.Priority', 'value': priority_map.get(incident.severity, 4)},
        {'op': 'add', 'path': '/fields/System.AssignedTo', 'value': incident.assigned_team}
    ]
    if MOCK_API:
        print(f'[MOCK Azure Boards] Payload: {payload[0]["value"]}')
        return f'AZURE-{next(_counter):03}'
    token = base64.b64encode(f':{AZURE_PAT}'.encode()).decode()
    url = f'https://dev.azure.com/{AZURE_ORG}/{AZURE_PROJECT}/_apis/wit/workitems/$Bug?api-version=7.1'
    resp = requests.post(url, json=payload, headers={'Authorization': f'Basic {token}', 'Content-Type': 'application/json-patch+json'})
    resp.raise_for_status()
    return str(resp.json()['id'])