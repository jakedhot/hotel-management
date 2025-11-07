import socket
import threading
import requests
from flask import Flask, request, Response

# Your main app port
MAIN_APP_PORT = 8000
# Public proxy port
PROXY_PORT = 8080

def start_proxy():
    """Start a simple HTTP proxy"""
    proxy_app = Flask(__name__)
    
    @proxy_app.route('/', defaults={'path': ''})
    @proxy_app.route('/<path:path>')
    def proxy(path):
        target = f"http://localhost:{MAIN_APP_PORT}/{path}"
        if request.query_string:
            target += f"?{request.query_string.decode()}"
        
        try:
            resp = requests.request(
                method=request.method,
                url=target,
                headers={k: v for k, v in request.headers if k.lower() != 'host'},
                data=request.get_data(),
                allow_redirects=False,
                timeout=30
            )
            return Response(resp.content, resp.status_code, resp.raw.headers.items())
        except Exception as e:
            return f"❌ Cannot connect to main app: {e}", 503
    
    print(f"🚀 Proxy running on port {PROXY_PORT}")
    proxy_app.run(host='0.0.0.0', port=PROXY_PORT, debug=False)

def get_public_ip():
    """Get your public IP address"""
    try:
        return requests.get('https://api.ipify.org', timeout=5).text
    except:
        return "Cannot determine public IP"

if __name__ == '__main__':
    print("🌍 FREE PUBLIC ACCESS SETUP")
    print("=" * 40)
    print("Your public IP:", get_public_ip())
    print("📍 People can access via your public IP + port forwarding")
    print("💡 Ask visitors to use: http://YOUR-PUBLIC-IP:8080")
    start_proxy()