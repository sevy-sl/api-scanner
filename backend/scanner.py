import httpx
from urllib.parse import urlparse

def check_security_headers(headers):
    issues = []
    security_headers = {
        'strict-transport-security': {
            'type': 'Missing_Header',
            'name': 'HSTS',
            'category': 'transport_security',
            'severity': 'High',
            'description': 'Strict-Transport-Security is missing (HTTPS downgrade protection)'
        },'content-security-policy': {
            'type': 'Missing_Header',
            'name': 'CSP',
            'category': 'browser_security',
            'severity': 'High',
            'description': 'Content-Security-Policy is missing (XSS mitigation)'
        }, 'x-frame-options': {
            'type': 'Missing_Header',
            'name': 'X-Frame-Options',
            'category': 'browser_security',
            'severity': 'Medium',
            'description': 'Prevents clickjacking attacks'
        }, 'x-content-type-options': {
            'type': 'Missing_Header',
            'name': 'X-Content-Type-Options',
            'category': 'browser_security',
            'severity': 'Medium',
            'description': 'Prevents MIME sniffing attacks'
        }
        }
    h = {k.lower(): v for k, v in headers.items()}


    for header in security_headers.keys():
        if header not in h:
            issues.append(security_headers[header])
    
    return issues

def check_server_exposure(headers):
    issues = []

    server = headers.get('server')
    x_powered = headers.get('x-powered-by')

    if server:
        issues.append({
            'type': 'Information_Disclosure',
            'name': 'Server Header Exposure',
            'category': 'information_disclosure',
            'severity': 'Low',
            'description': f'Server reveals technology: {server}'
        })
    if x_powered:
        issues.append({
            'type': 'Information_Disclosure',
            'name': 'X-Powered-By Exposure',
            'category': 'information_disclosure',
            'severity': 'Low',
            'description': f'Technology stack exposed: {x_powered}'
        })

    return issues

def check_url_behavior(url, response):
    issues = []

    parsed = urlparse(str(response.url))

    if parsed.scheme != 'https':
        issues.append({
            'type': 'Transport',
            'name': 'No HTTPS',
            'category': 'transport_security',
            'severity': 'High',
            'description': 'Website is not using HTTPS'
        })
    if len(response.history) == 0 and url.startswith('http://'):
        issues.append({
            'type': 'Redirect',
            'name': 'No HTTPS Redirect',
            'category': 'transport_security',
            'severity': 'Medium',
            'description': 'HTTP does not redirect to HTTPS'
        })
    
    return issues

def group_issues(issues):
    res = {}
    
    for i in issues:
        c = i['category']

        if c not in res:
            res[c] = []

        issue = i.copy() 
        issue.pop('category')

        res[c].append(issue)

    return res

weights = {
    'High': 25,
    'Medium': 10,
    'Low': 5
}
            
def compute_category_scores(issues):
    final_scores = {}

    for i in issues:
        c = i['category']
        
        if c not in final_scores:
            final_scores[c] = 100
            
        final_scores[c] -= weights.get(i['severity'], 5)
    
    for s in final_scores:
        final_scores[s] = max(final_scores[s], 0)

    return final_scores

async def scan_url(url: str):
    result = {
        'url': url,
        'status_code': None,
        'redirects': [],
        'security_issues': [],
        'security_scores': {},
        'error': None
    }

    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            response = await client.get(url)

            result['status_code'] = response.status_code
            result['redirects'] = [str(r.url) for r in response.history]

            headers = response.headers
            issues = []
            issues += check_security_headers(headers)
            issues += check_server_exposure(headers)
            issues += check_url_behavior(url, response)
            result['security_issues'] = group_issues(issues)
            result['security_scores'] = compute_category_scores(issues)


    except httpx.RequestError as e:
        result['error'] = f'Request failed: {e}'

    return result