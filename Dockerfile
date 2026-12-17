FROM markitdown-mcp:latest

USER root
COPY bridge_server.py /opt/markitdown-bridge/bridge_server.py
USER nobody:nogroup

ENTRYPOINT ["python", "/opt/markitdown-bridge/bridge_server.py"]
