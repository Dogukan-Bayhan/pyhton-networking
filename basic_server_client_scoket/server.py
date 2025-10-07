import socket
import time

HOST = "127.0.0.1"
PORT = 65432

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print(f"Server listening on {HOST}:{PORT}")

    while True:
        conn, addr = s.accept()  # BLOKLAYICI nokta 1
        print(f"Connected by {addr}")

        with conn:
            while True:
                data = conn.recv(1024)  # BLOKLAYICI nokta 2
                if not data:
                    break
                print(f"Received from {addr}: {data.decode()}")
                time.sleep(5)  # 🔥 Bilerek 5 saniye bekletiyoruz
                conn.sendall(b"Done")




