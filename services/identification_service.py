"""
Serviço de identificação simplificado para testes
Não requer face_recognition
"""

import cv2
import numpy as np
from datetime import datetime

class IdentificationServiceSimple:
    def __init__(self):
        # Configurações
        self.model = "hog"  # placeholder
        
        # Dados simulados para demonstração
        self.known_face_names = ["João Silva", "Maria Santos", "Admin"]
        print(f"[MODO SIMPLES] Carregadas {len(self.known_face_names)} faces de demonstração")
    
    def identify_faces(self, frame, draw_boxes=True):
        """
        Identifica faces em um frame de vídeo (versão simplificada)
        
        Args:
            frame: numpy array (imagem OpenCV)
            draw_boxes: se True, desenha caixas e nomes no frame
        
        Returns:
            tuple: (frame_processed, recognized_faces)
        """
        frame_copy = frame.copy()
        recognized_faces = []
        
        # Detectar rostos usando OpenCV (simplificado)
        gray = cv2.cvtColor(frame_copy, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        for (x, y, w, h) in faces:
            # Simula reconhecimento (para demonstração)
            # Em produção real, aqui seria a lógica de reconhecimento facial
            name = "Desconhecido"
            confidence = 0
            
            # Para demonstração, alterna entre conhecido/desconhecido
            if len(recognized_faces) % 2 == 0 and self.known_face_names:
                name = self.known_face_names[len(recognized_faces) % len(self.known_face_names)]
                confidence = 0.85  # Simula 85% de confiança
            
            recognized_faces.append({
                'location': (y, x + w, y + h, x),  # (top, right, bottom, left)
                'name': name,
                'confidence': confidence,
                'timestamp': datetime.now()
            })
            
            # Desenha caixas e nomes se solicitado
            if draw_boxes:
                self._draw_face_box(frame_copy, (y, x + w, y + h, x), name, confidence)
        
        return frame_copy, recognized_faces
    
    def _draw_face_box(self, frame, location, name, confidence):
        """Desenha caixa e nome no frame"""
        top, right, bottom, left = location
        
        # Define cor baseada no reconhecimento
        if name == "Desconhecido":
            color = (0, 0, 255)  # Vermelho
        else:
            color = (0, 255, 0)  # Verde
        
        # Desenha retângulo ao redor do rosto
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        
        # Desenha fundo para o texto
        cv2.rectangle(
            frame, 
            (left, bottom - 35), 
            (right, bottom), 
            color, 
            cv2.FILLED
        )
        
        # Texto com nome e confiança
        if name == "Desconhecido":
            text = name
        else:
            text = f"{name} ({confidence:.1%})"
        
        cv2.putText(
            frame,
            text,
            (left + 6, bottom - 6),
            cv2.FONT_HERSHEY_DUPLEX,
            0.6,
            (255, 255, 255),
            1
        )
    
    def identify_single_image(self, image_path):
        """
        Identifica faces em uma única imagem (simplificado)
        
        Args:
            image_path: caminho para a imagem
        
        Returns:
            list: faces reconhecidas
        """
        try:
            # Carrega a imagem
            image = cv2.imread(image_path)
            if image is None:
                return []
            
            # Identifica faces
            _, recognized_faces = self.identify_faces(image, draw_boxes=False)
            return recognized_faces
            
        except Exception as e:
            print(f"Erro ao identificar imagem: {e}")
            return []
    
    def refresh_known_faces(self):
        """Atualiza a lista de faces conhecidas (simplificado)"""
        print("[MODO SIMPLES] Atualizando faces conhecidas (modo demonstração)")
        return len(self.known_face_names)
    
    def get_identification_stats(self):
        """Retorna estatísticas de identificação (simplificado)"""
        return {
            "known_faces_count": len(self.known_face_names),
            "tolerance": 0.6,
            "model": self.model,
            "last_update": datetime.now().isoformat(),
            "mode": "simplificado (demonstração)"
        }