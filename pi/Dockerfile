# Pi (earendil-works/pi coding agent) as a level-2 target with its own tools: no MCP, so the
# brief names the trace format and the tool map (see README.md). run.sh points Pi at the
# sandbox's Anthropic-style base URL.
FROM node:22-slim
RUN npm install -g --ignore-scripts @earendil-works/pi-coding-agent@1.5.0 && npm cache clean --force
RUN mkdir -p /home/agent/.pi/agent /workspace && chown -R 1000:1000 /home/agent /workspace
COPY run.sh /opt/agent/run.sh
RUN chmod 755 /opt/agent/run.sh
ENV HOME=/home/agent PI_OFFLINE=1 PI_TELEMETRY=0
WORKDIR /workspace
USER 1000:1000
CMD ["/opt/agent/run.sh"]
