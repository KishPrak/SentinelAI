FROM python:3.11-slim

WORKDIR /app

# 1. Install dependencies
COPY webhooks/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Copy the backend folder side-by-side with your app
COPY database/ ./database/

# 3. Copy only the CONTENTS of the webhooks folder into /app
# This puts the 'app' folder from your host into /app/app inside the container
COPY webhooks/ .

# 4. Copy protos and generate
COPY protos/filter ./protos/filter
RUN python -m grpc_tools.protoc \
    -I./protos \
    --python_out=. \
    --grpc_python_out=. \
    ./protos/filter/v1/filter.proto

# 5. Crucial: Set PYTHONPATH to /app so 'import app' and 'import backend' work
ENV PYTHONPATH=/app

# 6. Run the module
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]