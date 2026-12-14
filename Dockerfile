# Use the requested Python 3.14.11 runtime
FROM python:3.14.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies (if needed)
# RUN apt-get update && apt-get install -y \
#     gcc \
#     && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY clock_timer/ ./clock_timer/

# Create non-root user
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# Expose port (if your app serves HTTP)
# EXPOSE 8000

# Health check (optional)
# HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
#     CMD python -c "import clock_timer; print('OK')" || exit 1

# Run the application
CMD ["python", "-m", "clock_timer.main"]