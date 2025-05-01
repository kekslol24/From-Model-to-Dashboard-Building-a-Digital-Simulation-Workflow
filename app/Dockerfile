FROM python:3.12.1

# Set working directory
WORKDIR /app

# Copy all project files
COPY . .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt


# Port for fastAPI
EXPOSE 8000

CMD ["sh", "-c", "uvicorn main:app --server.port=$PORT --server.address=0.0.0.0"]