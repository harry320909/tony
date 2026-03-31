# test_phone_bridge.py
from app.core.phone_bridge import PhoneBridge

print("Testing PhoneBridge with ngrok...")
pb = PhoneBridge(use_ngrok=True)
print(f"PhoneBridge created: {pb}")
print(f"Public URL: {pb.public_url}")
print(f"Has get_next_command: {hasattr(pb, 'get_next_command')}")

try:
    pb.start()
    print("PhoneBridge started successfully!")
    print(f"Public URL after start: {pb.public_url}")
    print(f"Ngrok tunnel: {pb.ngrok_tunnel}")
    if pb.ngrok_tunnel:
        print(f"Ngrok public URL: {pb.ngrok_tunnel.public_url}")
except Exception as e:
    print(f"Failed to start: {e}")
    import traceback
    traceback.print_exc()