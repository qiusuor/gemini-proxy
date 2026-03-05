import socket
import argparse
import sys

def start_client(remote_ip, remote_port):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((remote_ip, remote_port))
        print("Connected to relay. Ready for chat.")
        
        while True:
            try:
                # Basic REPL prompt
                prompt = input(">>> ")
                if not prompt.strip():
                    continue
                if prompt.lower() in ["exit", "quit"]:
                    break
                
                sock.sendall(prompt.encode('utf-8'))
                
                # Buffer to receive response until marker
                buffer = b""
                while True:
                    data = sock.recv(1024)
                    if not data:
                        print("\nConnection closed by server.")
                        return
                    
                    # Split data by the null marker if present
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
                break
            except KeyboardInterrupt:
                print("\nInterrupted.")
                break
        
        sock.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--remote_ip", type=str, required=True)
    parser.add_argument("--remote_port", type=int, required=True)
    args = parser.parse_args()
    start_client(args.remote_ip, args.remote_port)
