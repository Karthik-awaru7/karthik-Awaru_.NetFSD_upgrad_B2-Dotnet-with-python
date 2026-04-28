import json, os
from datetime import datetime
from collections import Counter

class ReportGenerator:
    def __init__(self, incidents):
        self.incidents = incidents

    def generate_html(self):
        os.makedirs('output', exist_ok=True)

        type_counts = Counter()
        severity_counts = Counter()
        team_counts = Counter()

        rows = ''

        for i in self.incidents:
            incident_type = i.__class__.__name__.replace("Incident", "").lower()

            type_counts[incident_type] += 1
            severity_counts[i.severity] += 1
            team_counts[i.assigned_team] += 1

            sev_color = {
                'critical': '#E24B4A',
                'high': '#EF9F27',
                'medium': '#378ADD',
                'low': '#639922'
            }.get(i.severity, '#888')

            rows += f'''
            <tr>
                <td>{i.id}</td>
                <td>{i.title}</td>
                <td>
                    <span style="
                        background:{sev_color};
                        color:white;
                        padding:4px 10px;
                        border-radius:15px;
                        font-size:12px;">
                        {i.severity.upper()}
                    </span>
                </td>
                <td>{incident_type}</td>
                <td>{i.assigned_team}</td>
                <td>{i.timestamp.strftime("%Y-%m-%d %H:%M")}</td>
                <td>{i.ticket_ids.get("snow","—")}</td>
                <td>{i.ticket_ids.get("jira","—")}</td>
                <td>{i.ticket_ids.get("azure","—")}</td>
            </tr>
            '''

        def chips(counter, colors):
            html = ""
            for key, value in counter.items():
                color = colors.get(key.lower(), "#ddd")
                html += f'''
                <span style="
                    background:{color};
                    padding:6px 12px;
                    border-radius:15px;
                    margin-right:8px;
                    display:inline-block;
                    font-size:13px;">
                    {key}: {value}
                </span>
                '''
            return html

        type_html = chips(type_counts, {
            "network": "#cfe8ff",
            "security": "#ffd6e5",
            "app": "#d7f5d7",
            "general": "#eee"
        })

        severity_html = chips(severity_counts, {
            "critical": "#E24B4A",
            "high": "#EF9F27",
            "medium": "#f0c04a",
            "low": "#56c271"
        })

        team_html = chips(team_counts, {
            "db team": "#dff4ff",
            "network": "#dff4ff",
            "security": "#dff4ff",
            "app team": "#dff4ff"
        })

        # Dashboard Cards
        total_count = len(self.incidents)
        critical_count = severity_counts.get("critical", 0)
        high_count = severity_counts.get("high", 0)
        medium_count = severity_counts.get("medium", 0)

        html = f'''
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>IT Incident Auto-Triage Report</title>

<style>
body {{
    font-family: Arial;
    background:#f4f6f8;
    padding:20px;
}}

h1 {{
    background:#1a2744;
    color:white;
    padding:15px;
    border-radius:8px;
}}

.section {{
    background:white;
    padding:18px;
    border-radius:10px;
    margin-bottom:20px;
    box-shadow:0 1px 4px rgba(0,0,0,.1);
}}

.cards {{
    display:flex;
    gap:15px;
    margin-bottom:20px;
}}

.card {{
    background:white;
    padding:20px;
    width:130px;
    text-align:center;
    border-radius:10px;
    box-shadow:0 1px 4px rgba(0,0,0,.1);
}}

.num {{
    font-size:28px;
    font-weight:bold;
}}

.lbl {{
    font-size:13px;
    color:#666;
    margin-top:5px;
}}

table {{
    width:100%;
    border-collapse:collapse;
    background:white;
    border-radius:10px;
    overflow:hidden;
}}

th {{
    background:#1a3d8f;
    color:white;
    padding:12px;
    text-align:left;
}}

td {{
    padding:12px;
    border-bottom:1px solid #eee;
    font-size:14px;
}}

tr:hover {{
    background:#fafafa;
}}
</style>

</head>

<body>

<h1>
IT Incident Auto-Triage Report —
Generated {datetime.now().strftime("%Y-%m-%d %H:%M")}
</h1>

<div class="cards">

<div class="card">
<div class="num">{total_count}</div>
<div class="lbl">Total</div>
</div>

<div class="card">
<div class="num" style="color:#E24B4A">{critical_count}</div>
<div class="lbl">Critical</div>
</div>

<div class="card">
<div class="num" style="color:#EF9F27">{high_count}</div>
<div class="lbl">High</div>
</div>

<div class="card">
<div class="num" style="color:#378ADD">{medium_count}</div>
<div class="lbl">Medium</div>
</div>

</div>

<div class="section">
<h2>Breakdown by Type</h2>
{type_html}
</div>

<div class="section">
<h2>Breakdown by Severity</h2>
{severity_html}
</div>

<div class="section">
<h2>Breakdown by Team</h2>
{team_html}
</div>

<div class="section">
<h2>Incident Details</h2>

<table>
<thead>
<tr>
<th>ID</th>
<th>Title</th>
<th>Severity</th>
<th>Type</th>
<th>Team</th>
<th>Timestamp</th>
<th>SNOW</th>
<th>Jira</th>
<th>Azure</th>
</tr>
</thead>

<tbody>
{rows}
</tbody>
</table>

</div>

</body>
</html>
'''

        with open('output/report.html', 'w', encoding='utf-8') as f:
            f.write(html)

        print("Report saved to output/report.html")

    def export_json(self):
        os.makedirs('output', exist_ok=True)

        with open('output/summary.json', 'w', encoding='utf-8') as f:
            json.dump(
                [i.to_dict() for i in self.incidents],
                f,
                indent=2,
                default=str
            )

        print("JSON summary saved to output/summary.json")
        

# import json, os
# from datetime import datetime

# class ReportGenerator:
#     def __init__(self, incidents):
#         self.incidents = incidents

#     def generate_html(self):
#         os.makedirs('output', exist_ok=True)
#         rows = ''
#         for i in self.incidents:
#             sev_color = {'critical': '#E24B4A', 'high': '#EF9F27', 'medium': '#378ADD', 'low': '#639922'}.get(i.severity, '#888')
#             rows += f'''<tr>
#                 <td>{i.id}</td>
#                 <td>{i.title}</td>
#                 <td><span style="background:{sev_color};color:white;padding:2px 8px;border-radius:4px;font-size:12px">{i.severity}</span></td>
#                 <td>{i.__class__.__name__.replace("Incident","").lower()}</td>
#                 <td>{i.assigned_team}</td>
#                 <td>{i.timestamp.strftime("%Y-%m-%d %H:%M")}</td>
#                 <td>{i.ticket_ids.get("snow","—")}</td>
#                 <td>{i.ticket_ids.get("jira","—")}</td>
#                 <td>{i.ticket_ids.get("azure","—")}</td>
#             </tr>'''
#         html = f'''<!DOCTYPE html><html><head><meta charset="UTF-8">
#         <title>IT Incident Auto-Triage Report</title>
#         <style>
#           body{{font-family:sans-serif;margin:0;padding:20px;background:#f5f5f5}}
#           h1{{background:#1a2744;color:white;padding:16px 24px;border-radius:8px}}
#           table{{width:100%;border-collapse:collapse;background:white;border-radius:8px;overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.1)}}
#           th{{background:#1a2744;color:white;padding:10px;text-align:left;font-size:13px}}
#           td{{padding:10px;border-bottom:1px solid #eee;font-size:13px}}
#           tr:last-child td{{border-bottom:none}}
#           .summary{{display:flex;gap:16px;margin:16px 0}}
#           .card{{background:white;border-radius:8px;padding:16px 24px;box-shadow:0 1px 4px rgba(0,0,0,.1);text-align:center}}
#           .card .num{{font-size:28px;font-weight:bold;color:#1a2744}}
#           .card .lbl{{font-size:12px;color:#666}}
#         </style></head><body>
#         <h1>IT Incident Auto-Triage Report — Generated {datetime.now().strftime("%Y-%m-%d %H:%M")}</h1>
#         <div class="summary">
#           <div class="card"><div class="num">{len(self.incidents)}</div><div class="lbl">Total</div></div>
#           <div class="card"><div class="num" style="color:#E24B4A">{sum(1 for i in self.incidents if i.severity=="critical")}</div><div class="lbl">Critical</div></div>
#           <div class="card"><div class="num" style="color:#EF9F27">{sum(1 for i in self.incidents if i.severity=="high")}</div><div class="lbl">High</div></div>
#           <div class="card"><div class="num" style="color:#378ADD">{sum(1 for i in self.incidents if i.severity=="medium")}</div><div class="lbl">Medium</div></div>
#         </div>
#         <table><thead><tr><th>ID</th><th>Title</th><th>Severity</th><th>Type</th><th>Team</th><th>Timestamp</th><th>SNOW</th><th>Jira</th><th>Azure</th></tr></thead>
#         <tbody>{rows}</tbody></table></body></html>'''
#         with open('output/report.html', 'w') as f:
#             f.write(html)
#         print('Report saved to output/report.html')

#     def export_json(self):
#         os.makedirs('output', exist_ok=True)
#         with open('output/summary.json', 'w') as f:
#             json.dump([i.to_dict() for i in self.incidents], f, indent=2, default=str)
#         print('JSON summary saved to output/summary.json')