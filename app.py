from flask import Flask, render_template, request
import requests

# This turns on the Flask web server
app = Flask(__name__)

def scan_url(url):
    # This makes sure the link has http:// so it doesn't crash
    if not url.startswith('http'):
        url = 'http://' + url

    # This is the "report card" we will send to the dashboard
    results = {
        'url': url,
        'status': 'Unknown',
        'headers_missing': [],
        'headers_present': [],
        'score': 100 # Everyone starts with a perfect 100 A+
    }

    security_headers = [
        'Strict-Transport-Security',
        'Content-Security-Policy',
        'X-Frame-Options',
        'X-Content-Type-Options'
    ]

    try:
        # 1. The Network Monitor
        response = requests.get(url, timeout=5)
        results['status'] = f"Online (Status Code: {response.status_code})"

        # 2. The Vulnerability Assessment & Scoring System
        for header in security_headers:
            if header in response.headers:
                results['headers_present'].append(header)
            else:
                results['headers_missing'].append(header)
                results['score'] -= 25 # Deduct 25 points for every missing lock!

    except Exception:
        results['status'] = "Offline or Unreachable!"
        results['score'] = 0 # Instant 0 if the site is dead

    return results

# This tells Flask what to do when someone visits the homepage
@app.route('/', methods=['GET', 'POST'])
def index():
    scan_results = None
    if request.method == 'POST':
        # If the user clicks the "Scan" button, run our scanner!
        target_url = request.form.get('url')
        if target_url:
            scan_results = scan_url(target_url)
            
    # Serve the results to the HTML webpage
    return render_template('index.html', results=scan_results)

if __name__ == '__main__':
    app.run(debug=True)