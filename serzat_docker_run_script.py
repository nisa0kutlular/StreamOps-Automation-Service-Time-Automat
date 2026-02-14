# build_and_run.sh

#!/bin/bash

# SerZaT Docker image build ve run scripti

# Docker image oluştururcak buunla
docker build -t serzat_pipeline:latest .

# docker containerı arka planda çalıştır ve sürekli restartlasın  ,
docker run -d --name serzat_pipeline --restart always serzat_pipeline:latest

echo "SerZaT Docker container başlatıldı ve sürekli çalışacak şekilde ayarlandı!"