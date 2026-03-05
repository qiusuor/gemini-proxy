import socket
import subprocess
import argparse
import sys
import threading

def handle_connection(remote_ip, remote_port):
    while True:
        try:
            print(f"Connecting to relay at {remote_ip}:{remote_port}...")
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((remote_ip, remote_port))
            print("Connected to relay.")
            
            while True:
                data = sock.recv(4096)
                if not data:
                    break
                
                command = data.decode('utf-8').strip()
                if not command:
                    continue
                
                print(f"Executing: {command}")
                
                # Use subprocess to run gemini-cli
                # Note: gemini-cli's name might be 'gemini'
                process = subprocess.Popen(
                    ['gemini', command],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )
                
                for line in process.stdout:
                    sock.sendall(line.encode('utf-8'))
                
                process.wait()
                # Use a specific marker to indicate end of output
                sock.sendall(b"\0")
                
            sock.close()
        except Exception as e:
            print(f"Error: {e}. Retrying in 5 seconds...")
            import time
            time.sleep(5)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--remote_ip", type=str, required=True)
    parser.add_argument("--remote_port", type=int, required=True)
    args = parser.parse_args()
    handle_connection(args.remote_ip, args.remote_port)
