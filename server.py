import socket
import subprocess
import argparse
import sys
import time
import os

def run_gemini_command(command, sock):
    try:
        # We wrap command to handle multi-line and potential issues
        process = subprocess.Popen(
            ['gemini', command],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            env=os.environ.copy() # Inherit environment (PATH, etc.)
        )
        
        for line in process.stdout:
            sock.sendall(line.encode('utf-8'))
        
        process.wait()
        # Marker for end of output
        sock.sendall(b"\0")
        return True
    except Exception as e:
        print(f"Error running gemini: {e}")
        sock.sendall(f"Server error executing command: {e}\n".encode('utf-8'))
        sock.sendall(b"\0")
        return False

def start_server(remote_ip, remote_port):
    while True:
        try:
            print(f"Attempting to connect to relay at {remote_ip}:{remote_port}...")
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(None) # Infinite wait for data
            sock.connect((remote_ip, remote_port))
            print("Connected to relay. Waiting for commands...")
            
            while True:
                data = sock.recv(8192)
                if not data:
                    print("Disconnected from relay.")
                    break
                
                command = data.decode('utf-8').strip()
                if not command:
                    continue
                
                print(f"Received: {command}")
                if not run_gemini_command(command, sock):
                    break # Restart connection on fatal subprocess errors
                    
        except (socket.error, ConnectionError) as e:
            print(f"Socket error: {e}. Reconnecting in 5s...")
            time.sleep(5)
        except Exception as e:
            print(f"Unexpected error: {e}. Reconnecting in 5s...")
            time.sleep(5)
        finally:
            try:
                sock.close()
            except: pass

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--remote_ip", type=str, required=True)
    parser.add_argument("--remote_port", type=int, required=True)
    args = parser.parse_args()
    start_server(args.remote_ip, args.remote_port)
