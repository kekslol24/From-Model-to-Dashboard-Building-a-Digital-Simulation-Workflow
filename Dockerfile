FROM python:3.12.1

# Set working directory
WORKDIR /app

# Copy all project files
COPY . .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Make entrypoint.sh executable
RUN chmod +x entrypoint.sh

# Port for Streamlit
EXPOSE 8501

# Port for fastAPI
EXPOSE 8000

CMD ["./entrypoint.sh"]