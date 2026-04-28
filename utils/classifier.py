import re

# Pre-compiled patterns (re.IGNORECASE = uppercase/lowercase doesn't matter)
network_pattern  = re.compile(r'\b(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}|TCP|UDP|ICMP|VLAN|switch|firewall|DNS|packet|subnet)\b', re.IGNORECASE)
security_pattern = re.compile(r'\b(breach|ransomware|brute.force|malware|phishing|unauthorized|exploit|threat)\b', re.IGNORECASE)
app_pattern      = re.compile(r'\b(error.code|Exception|HTTP.?[45]\d{2}|stack.trace|NullPointer|timeout|API|HTTP)\b', re.IGNORECASE)

critical_kw = re.compile(r'\b(outage|down|breach|ransomware|production|prod)\b', re.IGNORECASE)
high_kw     = re.compile(r'\b(timeout|failing|unavailable|unreachable|brute.force)\b', re.IGNORECASE)
medium_kw   = re.compile(r'\b(slow|degraded|warning|intermittent|phishing|misconfiguration)\b', re.IGNORECASE)


def detect_type(text: str) -> str:
    if security_pattern.search(text):
        return 'security'
    if network_pattern.search(text):
        return 'network'
    if app_pattern.search(text):
        return 'app'
    return 'general'


def detect_severity(text: str) -> str:
    if critical_kw.search(text):
        return 'critical'
    if high_kw.search(text):
        return 'high'
    if medium_kw.search(text):
        return 'medium'
    return 'low'