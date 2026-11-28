FROM python:3.12-slim
WORKDIR /app
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && python -m playwright install --with-deps chromium
COPY collector.py store.py notifier.py monitor.py demo_bi.html ./
RUN useradd --create-home monitor && mkdir -p /app/runtime && chown -R monitor:monitor /app/runtime
USER monitor
ENTRYPOINT ["python", "monitor.py"]
CMD ["--scenario", "changed", "--interval", "900"]
