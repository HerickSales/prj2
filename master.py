# mestre.py
# rodar com  python master.py --host 127.0.0.1 --port 8000 --workers 127.0.0.1:9001 127.0.0.1:9002

import socket
import struct
import json
import threading
import time
from PIL import Image
import io

# ==== utils de rede ====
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

# ==== lógica para falar com workers ====
def worker_task(addr, task, result_slot, timeout=30):
    host, port = addr
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            send_msg(s, json.dumps(task).encode("utf-8"))
            resp = recv_msg(s)
            # Verifica se é erro
            try:
                parsed = json.loads(resp.decode("utf-8"))
                if "error" in parsed:
                    result_slot["error"] = parsed["error"]
                    return
            except:
                pass
            result_slot["png"] = resp
    except Exception as e:
        result_slot["error"] = str(e)

def stitch_slices(width, height, slices):
    final = Image.new("RGB", (width, height))
    for y0, png_bytes in slices:
        img = Image.open(io.BytesIO(png_bytes))
        final.paste(img, (0, y0))
    bio = io.BytesIO()
    final.save(bio, format="PNG")
    return bio.getvalue()

# ==== mestre como servidor ====
class MestreServer:
    def __init__(self, host, port, workers):
        self.host = host
        self.port = port
        self.workers = workers

    def handle_client(self, conn, addr):
        try:
            print(f"[MESTRE] Cliente conectado: {addr}")
            req_data = recv_msg(conn)
            params = json.loads(req_data.decode("utf-8"))

            width = params.get("width", 800)
            height = params.get("height", 600)
            re_start = params.get("re_start", -2.0)
            re_end = params.get("re_end", 1.0)
            im_start = params.get("im_start", -1.0)
            im_end = params.get("im_end", 1.0)
            max_iter = params.get("max_iter", 200)

            # dividir trabalho entre workers
            n = len(self.workers)
            base = height // n
            extra = height % n
            slices_ranges = []
            y = 0
            for i in range(n):
                h = base + (1 if i < extra else 0)
                y1 = y + h
                slices_ranges.append((y, y1))
                y = y1

            results = [dict() for _ in self.workers]
            threads = []
            start_time = time.time()
            for i, addr_w in enumerate(self.workers):
                y0, y1 = slices_ranges[i]
                task = {
                    "width": width,
                    "height": height,
                    "y0": y0,
                    "y1": y1,
                    "re_start": re_start,
                    "re_end": re_end,
                    "im_start": im_start,
                    "im_end": im_end,
                    "max_iter": max_iter,
                }
                t = threading.Thread(target=worker_task, args=(addr_w, task, results[i]))
                t.start()
                threads.append(t)

            for t in threads:
                t.join()

            # juntar fatias
            slices_ok = []
            for i, r in enumerate(results):
                if "png" in r:
                    y0, _ = slices_ranges[i]
                    slices_ok.append((y0, r["png"]))
                else:
                    print(f"[MESTRE] Erro do worker {self.workers[i]}:", r.get("error"))

            if len(slices_ok) == n:
                final_png = stitch_slices(width, height, slices_ok)
                elapsed = time.time() - start_time
                print(f"[MESTRE] Geração concluída em {elapsed:.2f}s")
                send_msg(conn, final_png)
            else:
                err = {"error": "Nem todas as fatias foram processadas"}
                send_msg(conn, json.dumps(err).encode("utf-8"))

        except Exception as e:
            send_msg(conn, json.dumps({"error": str(e)}).encode("utf-8"))
        finally:
            conn.close()

    def serve(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind((self.host, self.port))
            s.listen(5)
            print(f"[MESTRE] Servindo clientes em {self.host}:{self.port}")
            while True:
                conn, addr = s.accept()
                threading.Thread(target=self.handle_client, args=(conn, addr)).start()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--workers", nargs="+", required=True,
                        help="Lista de workers no formato host:port")
    args = parser.parse_args()

    workers_list = []
    for w in args.workers:
        h, p = w.split(":")
        workers_list.append((h, int(p)))

    server = MestreServer(args.host, args.port, workers_list)
    server.serve()
