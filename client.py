import socket
import argparse
import sys
import time

def start_client(remote_ip, remote_port):
    print("Gemini-Proxy Client started.")
    while True:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            print(f"Connecting to relay at {remote_ip}:{remote_port}...")
            sock.connect((remote_ip, remote_port))
            print("Connected. Type 'exit' to quit.\n")
            
            while True:
                try:
                    user_input = input(">>> ")
                    if not user_input.strip():
                        continue
                    if user_input.lower() in ["exit", "quit"]:
                        return
                    
                    sock.sendall(user_input.encode('utf-8'))
                    
                    # Read response stream
                    while True:
                        data = sock.recv(4096)
                        if not data:
                            raise ConnectionError("Relay connection dropped.")
                        
                        if b"\0" in data:
                            parts = data.split(b"\0")
                            sys.stdout.write(parts[0].decode('utf-8'))
                            sys.stdout.flush()
                            break
                        else:
                            sys.stdout.write(data.decode('utf-8'))
                            sys.stdout.flush()
                    print("\n")
                except EOFError:
                    return
                except KeyboardInterrupt:
                    print("\nInterrupted.")
                    continue
                    
        except (socket.error, ConnectionError) as e:
            print(f"\nConnection lost ({e}). Reconnecting in 3s...")
            time.sleep(3)
        except Exception as e:
            print(f"\nError: {e}. Reconnecting in 3s...")
            time.sleep(3)
        finally:
            try:
                sock.close()
            except: pass

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--remote_ip", type=str, required=True)
    parser.add_argument("--remote_port", type=int, required=True)
    args = parser.parse_args()
    start_client(args.remote_ip, args.remote_port)
