# cliente.py

# rodar com streamlit run client.py

import socket
import struct
import json
import streamlit as st
from PIL import Image
import io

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
    st.title("Gerador de Fractal de Mandelbrot")
    st.write("Configure os parâmetros abaixo para gerar o fractal:")
    
    # Interface para configurar parâmetros
    col1, col2 = st.columns(2)
    
    with col1:
        host = st.text_input("Host", value="127.0.0.1")
        port = st.number_input("Porta", value=8000, min_value=1, max_value=65535)
        width = st.number_input("Largura", value=800, min_value=100, max_value=2000)
        height = st.number_input("Altura", value=600, min_value=100, max_value=2000)
    
    with col2:
        max_iter = st.number_input("Máximo de Iterações", value=200, min_value=50, max_value=1000)
        re_start = st.number_input("Re Start", value=-2.0, format="%.2f")
        re_end = st.number_input("Re End", value=1.0, format="%.2f")
        im_start = st.number_input("Im Start", value=-1.0, format="%.2f")
        im_end = st.number_input("Im End", value=1.0, format="%.2f")
    
    if st.button("Gerar Fractal", type="primary"):
        params = {
            "width": int(width),
            "height": int(height),
            "max_iter": int(max_iter),
            "re_start": float(re_start),
            "re_end": float(re_end),
            "im_start": float(im_start),
            "im_end": float(im_end)
        }
        
        with st.spinner("Conectando ao servidor e gerando fractal..."):
            try:
                with socket.create_connection((host, int(port)), timeout=60) as s:
                    send_msg(s, json.dumps(params).encode("utf-8"))
                    resp = recv_msg(s)
                    
                    try:
                        parsed = json.loads(resp.decode("utf-8"))
                        if "error" in parsed:
                            st.error(f"Erro do servidor: {parsed['error']}")
                    except:
                        # não é JSON, é PNG
                        image = Image.open(io.BytesIO(resp))
                        st.success("Fractal gerado com sucesso!")
                        st.image(image, caption="Fractal de Mandelbrot", use_column_width=True)
                        
                        # Opção para baixar a imagem
                        st.download_button(
                            label="Baixar Imagem",
                            data=resp,
                            file_name="mandelbrot_fractal.png",
                            mime="image/png"
                        )
                        
            except ConnectionError as e:
                st.error(f"Erro de conexão: {e}")
            except Exception as e:
                st.error(f"Erro inesperado: {e}")
