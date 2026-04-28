from config import MOCK_API, SNOW_INSTANCE, SNOW_USER, SNOW_PASS
from utils.decorators import log_call, retry
import requests, itertools

_counter = itertools.count(1)

@log_call
@retry(times=3)
def create_ticket(incident):
    urgency_map = {'critical': 1, 'high': 1, 'medium': 2, 'low': 3}
    payload = {
        'short_description': incident.title,
        'description': incident.description,
        'urgency': urgency_map.get(incident.severity, 3),
        'category': 'incident',
        'assignment_group': incident.assigned_team
    }
    if MOCK_API:
        print(f'[MOCK ServiceNow] Payload: {payload}')
        return f'MOCKSNOW-{next(_counter):03}'
    url = f'https://{SNOW_INSTANCE}.service-now.com/api/now/table/incident'
    resp = requests.post(url, json=payload, auth=(SNOW_USER, SNOW_PASS))
    resp.raise_for_status()
    return resp.json()['result']['sys_id']


# import requests, base64
# from config import SNOW_BASE_URL, SNOW_USERNAME, SNOW_PASSWORD, MOCK_API
# from utils.decorators import log_call, retry

# @log_call
# @retry(times=3)
# def create_incident(incident):
#     if MOCK_API:
#         print(f"[MOCK] ServiceNow payload: {incident.title}")
#         return f"MOCK-SNOW-{incident.id}"
    
#     payload = {
#         "short_description": incident.title,
#         "description": incident.description,
#         "urgency": "1" if incident.severity == "critical" else "2",
#         "category": incident.incident_type,
#         "assignment_group": incident.assigned_team
#     }
#     resp = requests.post(
#         SNOW_BASE_URL,
#         auth=(SNOW_USERNAME, SNOW_PASSWORD),
#         json=payload
#     )
#     resp.raise_for_status()
#     return resp.json()["result"]["sys_id"]