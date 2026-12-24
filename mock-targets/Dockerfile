FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir cryptography
COPY generate_certs.py server.py ./
RUN python generate_certs.py
CMD ["python", "server.py"]
