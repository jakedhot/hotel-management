import subprocess
import json
import requests

class ZeroTierManager:
    def __init__(self):
        self.network_id = None
    
    def get_network_status(self):
        """Get ZeroTier network status"""
        try:
            # Try to get ZeroTier info
            result = subprocess.run(['zerotier-cli', 'info'], capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ ZeroTier is running")
                return True
            else:
                print("❌ ZeroTier not running or zerotier-cli not found")
                return False
        except:
            print("❌ ZeroTier command line tools not available")
            return False
    
    def get_connected_members(self):
        """Display connected members"""
        print("\n👥 CONNECTED MEMBERS:")
        print("-" * 30)
        # This would require ZeroTier Central API
        print("Check https://my.zerotier.com for member list")
        print("Authorize new members in the web panel")
    
    def show_quick_setup(self):
        """Show quick setup instructions"""
        print("\n🎯 QUICK SETUP GUIDE:")
        print("=" * 40)
        print("1. Download: https://zerotier.com")
        print("2. Install and run ZeroTier")
        print("3. Create network at https://my.zerotier.com")
        print("4. Join network with your Network ID")
        print("5. Authorize members in web panel")
        print("6. Access via ZeroTier IP:8000")

def main():
    manager = ZeroTierManager()
    
    print("🌍 ZEROTIER NETWORK MANAGER")
    print("=" * 40)
    
    manager.get_network_status()
    manager.get_connected_members()
    manager.show_quick_setup()
    
    print("\n💡 TIPS:")
    print("- Keep ZeroTier running in background")
    print("- Authorize only trusted devices")
    print("- Your app must run on 0.0.0.0 not 127.0.0.1")
    print("- Use port 8000 for the hotel system")

if __name__ == '__main__':
    main()