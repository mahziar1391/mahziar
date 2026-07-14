# Python Web Messenger

A web-based messenger application built with Python, Flask, and WebSocket support.

## Features
- Real-time text chat
- User login with username only
- Message history during runtime
- Web-based interface for all devices

## Run
1. Install dependencies: `python -m pip install -r requirements.txt`
2. Start the app: `python app.py`
3. Open browser at `http://127.0.0.1:5000`

## Access from other devices on the same network
- Make sure your laptop and phone are on the same Wi-Fi network.
- Open the app in your browser on your laptop.
- Copy the local address shown in the share box and open it on your phone.
- If your phone still cannot connect, check that your firewall allows incoming traffic on port `5000`.

## Public sharing with ngrok
1. Sign up for an ngrok account and get your auth token.
2. Set the token as an environment variable: `setx NGROK_AUTH_TOKEN "<your_token>"`
3. Run the helper script: `python run_public.py`
4. Share the printed `Public URL` with your friends.

## VS Code Task
- Run the `Run Python Web Messenger` task from the VS Code Run Tasks command palette to start the server.
