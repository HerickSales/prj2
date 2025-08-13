# rodar com : python worker.py --host 127.0.0.1 --port 9001
import socket
import struct
import json
import argparse
from mandelbrot_common import render_fatia

def recv_all(sock, n):
    data = bytearray()
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet:
            raise ConnectionError("Socket closed")
        data.extend(packet)
    return bytes(data)

def recv_msg(sock):
    # read 4-byte length, then payload
    header = recv_all(sock, 4)
    length = struct.unpack(">I", header)[0]
    payload = recv_all(sock, length)
    return payload

def send_msg(sock, bts):
    sock.sendall(struct.pack(">I", len(bts)) + bts)

def handle_connection(conn):
    try:
        data = recv_msg(conn)  # JSON task
        task = json.loads(data.decode("utf-8"))
        # expected keys: width, height, y0, y1, re_start, re_end, im_start, im_end, max_iter
        png_bytes = render_fatia(
            task["width"],
            task["y0"],
            task["y1"],
            task["height"],
            task["re_start"],
            task["re_end"],
            task["im_start"],
            task["im_end"],
            task["max_iter"],
        )
        # respond with PNG bytes
        send_msg(conn, png_bytes)
    except Exception as e:
        # send an error JSON
        err = json.dumps({"error": str(e)}).encode("utf-8")
        try:
            send_msg(conn, err)
        except:
            pass
    finally:
        conn.close()

def serve(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, port))
        s.listen(5)
        print(f"[TRABALHADOR] Servindo em {host}:{port}")
        while True:
            conn, addr = s.accept()
            print("[TRABALHADOR] Conexão de", addr)
            handle_connection(conn)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("-p", "--port", type=int, default=9003)
    args = parser.parse_args()
    serve(args.host, args.port)
