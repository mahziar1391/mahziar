import os
import subprocess
import sys
import time

from pyngrok import ngrok

if __name__ == '__main__':
    auth_token = os.environ.get('NGROK_AUTH_TOKEN')
    if auth_token:
        ngrok.set_auth_token(auth_token)
    else:
        print('NGROK_AUTH_TOKEN is not set. Please set it before running this script.')
        print('Example: setx NGROK_AUTH_TOKEN "<your_token>"')
        sys.exit(1)

    http_tunnel = ngrok.connect(5000, 'http')
    try:
        print(f'Public URL: {http_tunnel.public_url}')
        print('Launching local Flask app: python app.py')
        process = subprocess.Popen([sys.executable, 'app.py'], cwd='.')
        print('Press Ctrl+C to stop.')
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print('Shutting down tunnel and app...')
    finally:
        ngrok.disconnect(http_tunnel.public_url)
        ngrok.kill()
