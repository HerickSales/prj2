# Gerador de Fractal de Mandelbrot com Streamlit

Este projeto foi modificado para usar Streamlit como interface web para gerar fractais de Mandelbrot.

## Como executar



### 1. Execute os workers (em terminais separados)
```bash
python worker.py --host 127.0.0.1 --port 9001
python worker.py --host 127.0.0.1 --port 9002
```

### 2. Execute o servidor master
```bash
python master.py --host 127.0.0.1 --port 8000 --workers 127.0.0.1:9001 127.0.0.1:9002
```

### 3. Execute o cliente Streamlit
```bash
cd /home/hericks/Projetos/7periodo/distrib/prj2
streamlit run client.py
```

A aplicação abrirá automaticamente no navegador em `http://localhost:8501`

## Interface Web

A interface permite configurar:
- **Host e Porta**: Para conexão com o servidor master
- **Dimensões**: Largura e altura da imagem
- **Iterações**: Número máximo de iterações para o cálculo
- **Região Complexa**: Valores de início e fim para as partes real e imaginária

Após clicar em "Gerar Fractal", a imagem será exibida na interface e você poderá baixá-la.

## Recursos

- Interface web intuitiva
- Visualização em tempo real da imagem gerada
- Opção para download da imagem
- Validação de parâmetros
- Feedback de status durante o processamento
