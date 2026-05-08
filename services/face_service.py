"""
Serviço de faces simplificado para testes
Não requer face_recognition
"""

import json
import os
import cv2
import numpy as np
from datetime import datetime
import shutil

class FaceServiceSimple:
    def __init__(self):
        self.data_dir = "data"
        self.faces_dir = os.path.join(self.data_dir, "faces")
        self.profile_dir = os.path.join(self.data_dir, "profile")
        
        # Criar diretórios se não existirem
        os.makedirs(self.faces_dir, exist_ok=True)
        os.makedirs(self.profile_dir, exist_ok=True)
    
    def register_face(self, person_data, image):
        """
        Registra uma nova face no sistema (versão simplificada)
        
        Args:
            person_data: dict com dados da pessoa (nome, matrícula, etc.)
            image: imagem numpy array (OpenCV format)
        
        Returns:
            dict: resultado da operação
        """
        try:
            # Validar imagem
            if image is None or image.size == 0:
                return {"success": False, "message": "Imagem inválida"}
            
            # Detectar rostos usando OpenCV (simplificado)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            if len(faces) == 0:
                return {"success": False, "message": "Nenhum rosto detectado"}
            
            if len(faces) > 1:
                return {"success": False, "message": "Múltiplos rostos detectados"}
            
            # Gerar ID único
            person_id = self._generate_person_id(person_data.get('name', ''))
            
            # Salvar imagem da face
            face_filename = f"{person_id}.jpg"
            face_path = os.path.join(self.faces_dir, face_filename)
            cv2.imwrite(face_path, image)
            
            # Salvar perfil JSON
            profile_data = {
                "id": person_id,
                "name": person_data.get('name', ''),
                "registration": person_data.get('registration', ''),
                "department": person_data.get('department', ''),
                "created_at": datetime.now().isoformat(),
                "face_image": face_filename
            }
            
            profile_path = os.path.join(self.profile_dir, f"{person_id}.json")
            with open(profile_path, 'w', encoding='utf-8') as f:
                json.dump(profile_data, f, ensure_ascii=False, indent=2)
            
            return {
                "success": True,
                "message": "Face cadastrada com sucesso (modo simplificado)",
                "person_id": person_id,
                "profile": profile_data
            }
            
        except Exception as e:
            return {"success": False, "message": f"Erro ao cadastrar face: {str(e)}"}
    
    def get_all_faces(self):
        """Retorna todas as faces cadastradas"""
        profiles = []
        
        try:
            for filename in os.listdir(self.profile_dir):
                if filename.endswith('.json'):
                    profile_path = os.path.join(self.profile_dir, filename)
                    with open(profile_path, 'r', encoding='utf-8') as f:
                        profile = json.load(f)
                        profiles.append(profile)
        except Exception as e:
            print(f"Erro ao carregar perfis: {e}")
        
        return profiles
    
    def get_face_by_id(self, person_id):
        """Retorna uma face específica pelo ID"""
        profile_path = os.path.join(self.profile_dir, f"{person_id}.json")
        
        if os.path.exists(profile_path):
            try:
                with open(profile_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Erro ao carregar perfil {person_id}: {e}")
        
        return None
    
    def update_face(self, person_id, person_data, new_image=None):
        """Atualiza os dados de uma face"""
        try:
            profile = self.get_face_by_id(person_id)
            if not profile:
                return {"success": False, "message": "Pessoa não encontrada"}
            
            # Atualizar dados do perfil
            profile.update({
                "name": person_data.get('name', profile['name']),
                "registration": person_data.get('registration', profile['registration']),
                "department": person_data.get('department', profile['department']),
                "updated_at": datetime.now().isoformat()
            })
            
            # Se houver nova imagem, atualizar
            if new_image is not None:
                # Remover arquivo antigo
                old_face_path = os.path.join(self.faces_dir, profile['face_image'])
                if os.path.exists(old_face_path):
                    os.remove(old_face_path)
                
                # Salvar nova imagem
                face_filename = f"{person_id}.jpg"
                face_path = os.path.join(self.faces_dir, face_filename)
                cv2.imwrite(face_path, new_image)
                profile['face_image'] = face_filename
            
            # Salvar perfil atualizado
            profile_path = os.path.join(self.profile_dir, f"{person_id}.json")
            with open(profile_path, 'w', encoding='utf-8') as f:
                json.dump(profile, f, ensure_ascii=False, indent=2)
            
            return {"success": True, "message": "Face atualizada com sucesso", "profile": profile}
            
        except Exception as e:
            return {"success": False, "message": f"Erro ao atualizar face: {str(e)}"}
    
    def delete_face(self, person_id):
        """Remove uma face do sistema"""
        try:
            profile = self.get_face_by_id(person_id)
            if not profile:
                return {"success": False, "message": "Pessoa não encontrada"}
            
            # Remover arquivos
            face_path = os.path.join(self.faces_dir, profile['face_image'])
            profile_path = os.path.join(self.profile_dir, f"{person_id}.json")
            
            if os.path.exists(face_path):
                os.remove(face_path)
            if os.path.exists(profile_path):
                os.remove(profile_path)
            
            return {"success": True, "message": "Face removida com sucesso"}
            
        except Exception as e:
            return {"success": False, "message": f"Erro ao remover face: {str(e)}"}
    
    def _generate_person_id(self, name):
        """Gera um ID único para a pessoa"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        name_part = name.lower().replace(' ', '_')[:20]
        return f"{name_part}_{timestamp}"