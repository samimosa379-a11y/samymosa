FROM python:3.10
WORKDIR /code
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
# البورت المخصص لـ Hugging Face هو 7860
EXPOSE 7860
CMD ["python", "app.py"]