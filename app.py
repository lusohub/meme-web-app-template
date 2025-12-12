import os
import json
from flask import Flask, render_template, request
from google.cloud import pubsub_v1

app = Flask(__name__)

PROJECT_ID = os.environ.get('GCP_PROJECT_ID')
TOPIC_ID = os.environ.get('PUBSUB_TOPIC_ID')

publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID) if PROJECT_ID and TOPIC_ID else None

@app.route('/health')
def health():
    return {'status': 'healthy'}, 200

@app.route('/ready')
def ready():
    if topic_path:
        return {'status': 'ready'}, 200
    return {'status': 'not ready'}, 503

@app.route('/', methods=['GET', 'POST'])
def index():
    status_msg = None
    
    if request.method == 'POST':
        topico = request.form.get('topico')
        
        if topico and topic_path:
            try:
                message_json = json.dumps({"instruction": topico})
                message_bytes = message_json.encode('utf-8')
                
                future = publisher.publish(topic_path, message_bytes)
                future.result()
                
                status_msg = f"Pedido enviado: '{topico}'"
                print(f"Mensagem publicada ID: {future.result()}")
                
            except Exception as e:
                status_msg = f"Erro ao enviar: {e}"
        elif not topic_path:
            status_msg = "error configuring Pub/Sub client."

    return render_template('index.html', status=status_msg)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)