# Docker Setup Guide

## Building the Docker Image

Build the image with:
```bash
docker build -t tcp-controller .
```

## Running the Container

### Using Docker Run
```bash
docker run -d \
  --name tcp-controller \
  -p 8501:8501 \
  -p 65433:65433 \
  tcp-controller
```

### Using Docker Compose (Recommended)
```bash
docker-compose up -d
```

## Port Mapping

- **Port 8501**: Streamlit web interface (access at `http://localhost:8501`)
- **Port 65433**: TCP server for vehicle connections

## Useful Commands

### View logs
```bash
docker logs tcp-controller
```

### Follow logs in real-time
```bash
docker logs -f tcp-controller
```

### Stop the container
```bash
docker stop tcp-controller
```

### Start the container
```bash
docker start tcp-controller
```

### Remove the container
```bash
docker rm tcp-controller
```

### Rebuild after code changes
```bash
docker-compose down
docker-compose up -d --build
```

## Accessing the Application

Once the container is running:
- Web Interface: `http://localhost:8501`
- TCP Server: Connect clients to `<host-ip>:65433`

## Network Configuration

The application binds to `0.0.0.0` which allows connections from:
- The host machine
- Other containers in the same Docker network
- External machines (if ports are properly exposed)

## Transferring Docker Image to Linux Machine

### Option 1: Save and Transfer Image File

#### On Windows (Build and Save):
```powershell
# Build the image
docker build -t tcp-controller .

# Save the image to a tar file
docker save -o tcp-controller.tar tcp-controller
```

#### Transfer the file to Linux:
- Use SCP: `scp tcp-controller.tar user@linux-machine:/path/to/destination/`
- Use USB drive/network share
- Use SFTP client like WinSCP

#### On Linux (Load and Run):
```bash
# Load the image
docker load -i tcp-controller.tar

# Verify the image is loaded
docker images | grep tcp-controller

# Run the container
docker run -d --name tcp-controller -p 8501:8501 -p 65433:65433 tcp-controller
```

### Option 2: Use Docker Registry (if available)

#### Push to a registry (Docker Hub, private registry, etc.):
```powershell
# Tag the image
docker tag tcp-controller your-registry/tcp-controller:latest

# Push to registry
docker push your-registry/tcp-controller:latest
```

#### On Linux, pull and run:
```bash
docker pull your-registry/tcp-controller:latest
docker run -d --name tcp-controller -p 8501:8501 -p 65433:65433 your-registry/tcp-controller:latest
```

### Option 3: Transfer Project Files and Build on Linux

Transfer the entire project directory to Linux and build there:
```bash
# On Linux
docker build -t tcp-controller .
docker-compose up -d
```

## Troubleshooting

### Check if container is running
```bash
docker ps
```

### Check container health
```bash
docker inspect tcp-controller | grep -A 5 Health
```

### Access container shell
```bash
docker exec -it tcp-controller /bin/bash
```

### Test TCP connection
```bash
telnet localhost 65433
```
or
```bash
nc localhost 65433
```

### Check image size before transfer
```powershell
docker images tcp-controller
```
