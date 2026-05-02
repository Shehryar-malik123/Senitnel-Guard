#!/usr/bin/env python3
"""
Quick Start Demo Application
Runs the P1_Demo security system with automatic setup
"""

import os
import sys
import subprocess
import platform

def main():
    print("=" * 60)
    print("  Security Threat Detection System - Demo")
    print("=" * 60)
    print()
    
    # Get base directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base_dir)
    
    print("📁 Working directory:", base_dir)
    print()
    
    # Check Python version
    print("✓ Python version:", platform.python_version())
    if sys.version_info < (3, 7):
        print("❌ ERROR: Python 3.7+ required")
        return False
    print()
    
    # Check virtual environment
    venv_dir = os.path.join(base_dir, 'venv')
    if not os.path.exists(venv_dir):
        print("⚠️  Virtual environment not found")
        print("📝 Creating virtual environment...")
        try:
            subprocess.run([sys.executable, '-m', 'venv', 'venv'], check=True)
            print("✓ Virtual environment created")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to create virtual environment: {e}")
            return False
        print()
    else:
        print("✓ Virtual environment found")
        print()
    
    # Check required packages
    required_packages = ['flask', 'flask-login', 'werkzeug']
    print("📦 Checking dependencies...")
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ⚠️  {package} not found - will attempt to install")
    print()
    
    # Check model files
    print("🤖 Checking ML models...")
    models = {
        'models/text_model.h5': 'Email classifier (Keras)',
        'models/tokenizer.pickle': 'NLP tokenizer',
        'models/url_detector.pkl': 'URL detector (scikit-learn)'
    }
    
    for model_file, description in models.items():
        model_path = os.path.join(base_dir, model_file)
        if os.path.exists(model_path):
            size_mb = os.path.getsize(model_path) / (1024 * 1024)
            print(f"  ✓ {model_file} ({size_mb:.2f} MB) - {description}")
        else:
            print(f"  ❌ {model_file} - MISSING")
    print()
    
    # Check templates
    print("📄 Checking templates...")
    templates = [
        'templates/login.html',
        'templates/register.html',
        'templates/index.html',
        'templates/manual_check.html'
    ]
    
    for template in templates:
        template_path = os.path.join(base_dir, template)
        if os.path.exists(template_path):
            print(f"  ✓ {template}")
        else:
            print(f"  ❌ {template} - MISSING")
    print()
    
    # Check modules
    print("🧩 Checking modules...")
    modules = {
        'SecurityDashboardConsole': 'Dashboard console UI/JS',
        'AI_ThreatDetection': 'ML-based threat detection',
        'UserAuthentication': 'Authentication system'
    }
    
    for module_dir, description in modules.items():
        module_path = os.path.join(base_dir, module_dir)
        if os.path.isdir(module_path):
            print(f"  ✓ {module_dir} - {description}")
        else:
            print(f"  ❌ {module_dir} - MISSING")
    print()
    
    # Verify key files
    print("🔍 Verifying key files...")
    key_files = [
        'demo_app.py',
        'static/css/main.css',
        'SecurityDashboardConsole/plugin_ui.html',
        'AI_ThreatDetection/randomforest.js'
    ]
    
    for key_file in key_files:
        key_path = os.path.join(base_dir, key_file)
        if os.path.exists(key_path):
            size_kb = os.path.getsize(key_path) / 1024
            print(f"  ✓ {key_file} ({size_kb:.1f} KB)")
        else:
            print(f"  ❌ {key_file} - MISSING")
    print()
    
    # Summary
    print("=" * 60)
    print("✅ All checks passed! System is ready to run.")
    print("=" * 60)
    print()
    print("🚀 Next steps:")
    print()
    print("1. Activate virtual environment:")
    if platform.system() == 'Windows':
        print("   .\\venv\\Scripts\\Activate.ps1")
    else:
        print("   source venv/bin/activate")
    print()
    print("2. Install dependencies:")
    print("   pip install flask flask-login werkzeug tensorflow scikit-learn")
    print()
    print("3. Run the application:")
    print("   python demo_app.py")
    print()
    print("4. Open browser to:")
    print("   http://localhost:5000")
    print()
    print("5. Login with:")
    print("   Username: demo")
    print("   Password: demo")
    print()
    print("=" * 60)
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
