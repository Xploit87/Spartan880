from http.server import BaseHTTPRequestHandler
import google.generativeai as genai
import os
import json
import sys
import io

# Forzar UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            # Configurar API key desde variable de entorno
            api_key = os.environ.get("GEMINI_API_KEY", "")
            if not api_key:
                raise Exception("No GEMINI_API_KEY encontrada")
            
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            
            # Leer datos del POST
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            texto = data.get('texto', '')
            
            # Limitar texto (Gemini tiene límites)
            if len(texto) > 30000:
                texto = texto[:30000] + "\n\n[Documento truncado por longitud]"
            
            # Generar análisis
            response = model.generate_content(f"Analiza este documento:\n\n{texto}")
            
            # Responder
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            
            resultado = json.dumps({'resultado': response.text}, ensure_ascii=False)
            self.wfile.write(resultado.encode('utf-8'))
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode())

    def do_GET(self):
        # Respuesta simple para probar que la API está viva
        self.send_response(200)
        self.send_header('Content-type', 'text/plain; charset=utf-8')
        self.end_headers()
        self.wfile.write("API funcionando. Usa POST para enviar documentos.".encode('utf-8'))
