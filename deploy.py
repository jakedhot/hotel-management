import os
import sys
import subprocess
import socket
from datetime import datetime

def check_port_available(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) != 0

def deploy():
    print("🚀 Starting Hotel Management System Deployment...")
    
    # Check if we're in the right directory
    if not os.path.exists('app') or not os.path.exists('run.py'):
        print("❌ Error: Please run this script from the project root directory")
        sys.exit(1)
    
    # Check if required packages are installed
    try:
        import flask
        import flask_sqlalchemy
        import flask_login
        import flask_wtf
    except ImportError:
        print("❌ Required packages not installed. Installing...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
    
    # Check if port 5000 is available
    if not check_port_available(5000):
        print("❌ Port 5000 is already in use. Please free the port or modify run.py to use a different port.")
        sys.exit(1)
    
    # Set environment variables
    os.environ['FLASK_APP'] = 'run.py'
    os.environ['FLASK_ENV'] = 'production'
    os.environ['SECRET_KEY'] = 'your-production-secret-key-change-this'
    
    print("✅ All checks passed!")
    print("📦 Starting the application...")
    print("🌐 The application will be available at: http://localhost:5000")
    print("🔑 Default admin login: admin / admin123")
    print("⏹️  Press Ctrl+C to stop the server")
    
    # Start the application
    try:
        subprocess.run([sys.executable, 'run.py'])
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

if __name__ == '__main__':
    deploy()