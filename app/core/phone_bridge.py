# app/core/phone_bridge.py
from __future__ import annotations
import base64
import io
import logging
import socket
import threading
import queue
import tempfile
from typing import Optional

try:
    from flask import Flask, request, jsonify, send_file
except ImportError:
    Flask = None

try:
    import pyngrok
    from pyngrok import ngrok
except ImportError:
    pyngrok = None

try:
    import speech_recognition as sr
except ImportError:
    sr = None


HTML_PAGE = """<!DOCTYPE html>
<html lang='en'>
<head>
  <meta charset='utf-8'>
  <title>Tony Phone Bridge</title>
</head>
<body>
  <h3>Tony Phone Bridge</h3>
  <p>Press start, allow camera/microphone. Speech will be sent to Tony.</p>
  <video id='preview' autoplay playsinline width='320' height='240'></video>
  <button id='start'>Start</button>
  <button id='stop'>Stop</button>
  <script>
    const preview = document.getElementById('preview');
    const startBtn = document.getElementById('start');
    const stopBtn = document.getElementById('stop');
    let mediaRecorder;
    let stream;

    async function startBridge() {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: true });
      preview.srcObject = stream;
      const audioStream = new MediaStream(stream.getAudioTracks());
      mediaRecorder = new MediaRecorder(audioStream, { mimeType: 'audio/webm' });

      mediaRecorder.ondataavailable = async (event) => {
        if (!event.data || event.data.size === 0) return;
        const reader = new FileReader();
        reader.onloadend = async () => {
          const b64 = reader.result.split(',')[1];
          await fetch('/upload_audio', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ audio_base64: b64 }),
          });
        };
        reader.readAsDataURL(event.data);
      };

      mediaRecorder.start(3000);
    }

    function stopBridge() {
      if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
      }
      if (stream) {
        stream.getTracks().forEach(track => track.stop());
      }
      preview.srcObject = null;
    }

    startBtn.onclick = startBridge;
    stopBtn.onclick = stopBridge;
  </script>
</body>
</html>"""


class PhoneBridge:
    def __init__(self, host: str = '0.0.0.0', port: int = 5001, use_ngrok: bool = True) -> None:
        self.logger = logging.getLogger('Tony.PhoneBridge')
        self.host = host
        self.port = port
        self.use_ngrok = use_ngrok
        self.app = Flask('tony_phone_bridge') if Flask else None
        self.text_queue: queue.Queue[str] = queue.Queue()
        self.thread: Optional[threading.Thread] = None
        self.ngrok_tunnel = None
        self.public_url = None
        self._register_routes()

    def _register_routes(self) -> None:
        if not self.app:
            return

        @self.app.route('/')
        def index():
            return HTML_PAGE

        @self.app.route('/upload_audio', methods=['POST'])
        def upload_audio():
            try:
                payload = request.get_json(force=True)
                data = payload.get('audio_base64', '')
                raw = base64.b64decode(data)
                self.logger.debug('Received audio chunk, size %d', len(raw))

                transcript = self._transcribe(raw)
                if transcript:
                    self.text_queue.put(transcript)
                    self.logger.info('Transcribed from phone: %s', transcript)
                return jsonify({'success': True, 'transcript': transcript})
            except Exception as exc:
                self.logger.error('Upload failed: %s', exc)
                return jsonify({'success': False, 'error': str(exc)}), 500

        @self.app.route('/status')
        def status():
            return jsonify({'queue_size': self.text_queue.qsize()})

    def _transcribe(self, audio_bytes: bytes) -> Optional[str]:
        if sr is None:
            self.logger.warning('speech_recognition unavailable, cannot transcribe')
            return None

        recognizer = sr.Recognizer()
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
            f.write(audio_bytes)
            f.flush()
            source_path = f.name

        try:
            with sr.AudioFile(source_path) as source:
                audio_data = recognizer.record(source)
                text = recognizer.recognize_google(audio_data, language='en-US')
                return text
        except sr.UnknownValueError:
            return None
        except Exception as exc:
            self.logger.error('Transcription failed: %s', exc)
            return None

    def start(self) -> None:
        if not self.app:
            raise RuntimeError('Flask is not installed')

        if self.thread and self.thread.is_alive():
            return

        # Start ngrok tunnel for direct connection
        if self.use_ngrok and pyngrok:
            try:
                self.ngrok_tunnel = ngrok.connect(self.port)
                self.public_url = self.ngrok_tunnel.public_url
                self.logger.info('Ngrok tunnel created: %s', self.public_url)
            except Exception as exc:
                self.logger.warning('Ngrok tunnel failed (need auth token): %s', exc)
                self.logger.info('Falling back to local network access')
                # Get local IP address
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    s.connect(("8.8.8.8", 80))
                    local_ip = s.getsockname()[0]
                    s.close()
                    self.public_url = f'http://{local_ip}:{self.port}'
                except Exception:
                    self.public_url = f'http://localhost:{self.port}'
        else:
            # Get local IP address for direct connection
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                local_ip = s.getsockname()[0]
                s.close()
                self.public_url = f'http://{local_ip}:{self.port}'
            except Exception:
                self.public_url = f'http://localhost:{self.port}'

        def run():
            self.app.run(host=self.host, port=self.port, threaded=True)

        self.thread = threading.Thread(target=run, daemon=True)
        self.thread.start()
        url = self.public_url or f'http://{self.host}:{self.port}'
        self.logger.info('Phone bridge running at %s', url)
        print(f'\n🔗 Phone bridge URL: {url}')
        print('📱 Open this URL on your phone and press Start to connect mic/camera\n')

    def stop(self) -> None:
        if self.ngrok_tunnel and pyngrok:
            try:
                ngrok.disconnect(self.ngrok_tunnel.public_url)
                self.logger.info('Ngrok tunnel disconnected')
            except Exception as exc:
                self.logger.warning('Ngrok disconnect failed: %s', exc)

        if self.thread and self.thread.is_alive():
            # Flask doesn't have a clean shutdown, but thread will die with main process
            self.logger.info('Phone bridge stopped')

    def get_next_command(self, timeout: float = 0.1) -> Optional[str]:
        try:
            return self.text_queue.get(timeout=timeout)
        except queue.Empty:
            return None
