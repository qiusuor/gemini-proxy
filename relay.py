import socket
import threading
import argparse

def pipe(source, destination):
    try:
        while True:
            data = source.recv(4096)
            if not data:
                break
            destination.sendall(data)
    except Exception:
        pass
    finally:
        source.close()
        destination.close()

def start_relay(in_port, out_port):
    print(f"Relay starting. Waiting for server on port {in_port} and client on port {out_port}...")
    
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind(('0.0.0.0', in_port))
    server_sock.listen(1)
    
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    client_sock.bind(('0.0.0.0', out_port))
    client_sock.listen(1)

    while True:
        s_conn, s_addr = server_sock.accept()
        print(f"Server connected from {s_addr}")
        
        c_conn, c_addr = client_sock.accept()
        print(f"Client connected from {c_addr}")
        
        t1 = threading.Thread(target=pipe, args=(s_conn, c_conn))
        t2 = threading.Thread(target=pipe, args=(c_conn, s_conn))
        
        t1.start()
        t2.start()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--in_port", type=int, required=True)
    parser.add_argument("--out_port", type=int, required=True)
    args = parser.parse_args()
    start_relay(args.in_port, args.out_port)
