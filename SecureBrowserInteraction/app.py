from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/extension_integration')
def extension_integration():
    return render_template('extension_integration.html')

@app.route('/threat_filtering')
def threat_filtering():
    return render_template('threat_filtering.html')

@app.route('/interaction_tools')
def interaction_tools():
    return render_template('interaction_tools.html')

@app.route('/caching_system')
def caching_system():
    return render_template('caching_system.html')

@app.route('/environment_policies')
def environment_policies():
    return render_template('environment_policies.html')

@app.route('/performance_tracker')
def performance_tracker():
    return render_template('performance_tracker.html')

if __name__ == '__main__':
    app.run(debug=True)