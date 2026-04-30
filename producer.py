from kafka import KafkaProducer
import json
import time

print("STARTING PRODUCER...")

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

with open("/mnt/d/BDA AAT/data/movie_lines.txt", encoding="latin1") as f:
    for line in f:
        print("READING LINE...")

        parts = line.split("+++$+++")
        
        if len(parts) >= 5:
            text = parts[4].strip()

            data = {"dialogue": text}

            producer.send("movie_topic", data)
            print("📤 Sent:", data)

            time.sleep(1)