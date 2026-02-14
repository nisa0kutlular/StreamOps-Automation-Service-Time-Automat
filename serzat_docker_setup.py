

# Dockerfile

dockerfile_content = '''
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY serzat_pipeline.py .
CMD ["python", "serzat_pipeline.py"]
'''

with open('Dockerfile', 'w') as f:
    f.write(dockerfile_content)

# requirements.txt
requirements_content = '''
pandas
numpy
scikit-learn
lightgbm
xgboost
joblib
requests
schedule
'''

with open('requirements.txt', 'w') as f:
    f.write(requirements_content)

#serzat pipeline ile aynı klasöre koy ya da oluştur ki dockerbuild ile çalıştırılabilsin 