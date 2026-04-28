from config import MOCK_API, JIRA_DOMAIN, JIRA_EMAIL, JIRA_TOKEN, JIRA_PROJECT_KEY
from utils.decorators import log_call, retry
import requests, base64, itertools

_counter = itertools.count(1)

@log_call
@retry(times=3)
def create_ticket(incident):
    priority_map = {'critical': 'Highest', 'high': 'High', 'medium': 'Medium', 'low': 'Low'}
    payload = {
        'fields': {
            'project': {'key': JIRA_PROJECT_KEY},
            'summary': incident.title,
            'description': {'type': 'doc', 'version': 1, 'content': [{'type': 'paragraph', 'content': [{'type': 'text', 'text': incident.description}]}]},
            'issuetype': {'name': 'Bug'},
            'priority': {'name': priority_map.get(incident.severity, 'Low')},
            'labels': [incident.assigned_team]
        }
    }
    if MOCK_API:
        print(f'[MOCK Jira] Payload: {payload["fields"]["summary"]}')
        return f'PROJ-{next(_counter):03}'
    token = base64.b64encode(f'{JIRA_EMAIL}:{JIRA_TOKEN}'.encode()).decode()
    url = f'https://{JIRA_DOMAIN}.atlassian.net/rest/api/3/issue'
    resp = requests.post(url, json=payload, headers={'Authorization': f'Basic {token}', 'Content-Type': 'application/json'})
    resp.raise_for_status()
    return resp.json()['key']


# import requests, base64
# from config import JIRA_BASE_URL, JIRA_EMAIL, JIRA_TOKEN, JIRA_PROJECT_KEY, MOCK_API
# from utils.decorators import log_call, retry

# def get_auth_header():
#     token = base64.b64encode(f"{JIRA_EMAIL}:{JIRA_TOKEN}".encode()).decode()
#     return {"Authorization": f"Basic {token}", "Content-Type": "application/json"}

# @log_call
# @retry(times=3)
# def create_issue(incident):
#     if MOCK_API:
#         print(f"[MOCK] Jira payload: {incident.title}")
#         return f"MOCK-JIRA-{incident.id}"
    
#     payload = {
#         "fields": {
#             "project": {"key": JIRA_PROJECT_KEY},
#             "summary": incident.title,
#             "description": {"type": "doc", "version": 1,
#                 "content": [{"type": "paragraph", "content":
#                 [{"type": "text", "text": incident.description}]}]},
#             "issuetype": {"name": "Bug"},
#             "priority": {"name": "Highest" if incident.severity == "critical" else "High"},
#             "labels": [incident.incident_type]
#         }
#     }
#     resp = requests.post(JIRA_BASE_URL, headers=get_auth_header(), json=payload)
#     resp.raise_for_status()
#     return resp.json()["key"]