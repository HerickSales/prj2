# cliente.py
import socket
import struct
import json

def recv_all(sock, n):
    data = bytearray()
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet:
            raise ConnectionError("Socket closed")
        data.extend(packet)
    return bytes(data)

def recv_msg(sock):
    header = recv_all(sock, 4)
    length = struct.unpack(">I", header)[0]
    payload = recv_all(sock, length)
    return payload

def send_msg(sock, bts):
    sock.sendall(struct.pack(">I", len(bts)) + bts)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--width", type=int, default=800)
    parser.add_argument("--height", type=int, default=600)
    parser.add_argument("--max_iter", type=int, default=200)
    args = parser.parse_args()

    params = {
        "width": args.width,
        "height": args.height,
        "max_iter": args.max_iter,
        "re_start": -2.0,
        "re_end": 1.0,
        "im_start": -1.0,
        "im_end": 1.0
    }

    with socket.create_connection((args.host, args.port), timeout=60) as s:
        send_msg(s, json.dumps(params).encode("utf-8"))
        resp = recv_msg(s)
        try:
            parsed = json.loads(resp.decode("utf-8"))
            if "error" in parsed:
                print("Erro:", parsed["error"])
        except:
            # não é JSON, é PNG
            with open("resultado_cliente.png", "wb") as f:
                f.write(resp)
            print("Imagem salva como resultado_cliente.png")
