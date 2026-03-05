import socket
import threading
import argparse
import time

def pipe(source, destination, name):
    try:
        while True:
            data = source.recv(8192)
            if not data:
                print(f"[{name}] Connection closed by source.")
                break
            destination.sendall(data)
    except Exception as e:
        print(f"[{name}] Error: {e}")
    finally:
        try:
            source.close()
        except: pass
        try:
            destination.close()
        except: pass

def start_relay(in_port, out_port):
    # Server side listener (where gemini-server connects)
    server_side = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_side.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_side.bind(('0.0.0.0', in_port))
    server_side.listen(5)

    # Client side listener (where gemini-client connects)
    client_side = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_side.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    client_side.bind(('0.0.0.0', out_port))
    client_side.listen(5)

    print(f"Relay active. Server port: {in_port}, Client port: {out_port}")

    while True:
        print("Waiting for server and client to connect...")
        s_conn, s_addr = server_side.accept()
        print(f"Server connected from {s_addr}")
        
        c_conn, c_addr = client_side.accept()
        print(f"Client connected from {c_addr}")
        
        # Start bidirectional piping
        t1 = threading.Thread(target=pipe, args=(s_conn, c_conn, "S->C"), daemon=True)
        t2 = threading.Thread(target=pipe, args=(c_conn, s_conn, "C->S"), daemon=True)
        
        t1.start()
        t2.start()
        
        # We wait for these threads to finish (one of them will close both sockets)
        while t1.is_alive() or t2.is_alive():
            time.sleep(1)
        print("Session ended. Resetting for next connection.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--in_port", type=int, required=True)
    parser.add_argument("--out_port", type=int, required=True)
    args = parser.parse_args()
    start_relay(args.in_port, args.out_port)
