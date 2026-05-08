import customtkinter as ctk
import tkinter as tk
from PIL import Image, ImageTk
import cv2
import time
from datetime import datetime
from components.camview import CamView
from components.card import Card
from services.identification_service import IdentificationService
from services.face_service import FaceService

class MainView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        
        self.parent = parent
        self.controller = controller
        
        # Serviços
        self.identification_service = IdentificationService()
        self.face_service = FaceService()
        
        # Estado
        self.is_camera_running = False
        self.recognition_active = True
        self.recognized_faces = []
        self.last_recognition_time = 0
        self.recognition_interval = 1.0  # Segundos
        
        # Cache de imagens
        self.face_images_cache = {}
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura a interface da tela principal"""
        # Configurar grid principal
        self.grid_rowconfigure(0, weight=0)  # Header
        self.grid_rowconfigure(1, weight=1)  # Conteúdo
        self.grid_rowconfigure(2, weight=0)  # Footer
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        self.header = ctk.CTkFrame(self, height=60)
        self.header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkLabel(
            self.header,
            text="Reconhecimento Facial em Tempo Real",
            font=("Arial", 24, "bold")
        ).pack(side="left", padx=20)
        
        # Controles do header
        controls_frame = ctk.CTkFrame(self.header, fg_color="transparent")
        controls_frame.pack(side="right", padx=20)
        
        self.camera_toggle = ctk.CTkSwitch(
            controls_frame,
            text="Câmera",
            command=self.toggle_camera,
            font=("Arial", 12)
        )
        self.camera_toggle.pack(side="left", padx=5)
        self.camera_toggle.select()
        
        self.recognition_toggle = ctk.CTkSwitch(
            controls_frame,
            text="Reconhecimento",
            command=self.toggle_recognition,
            font=("Arial", 12)
        )
        self.recognition_toggle.pack(side="left", padx=5)
        self.recognition_toggle.select()
        
        # Conteúdo principal
        self.content_frame = ctk.CTkFrame(self)
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=3)  # Câmera
        self.content_frame.grid_columnconfigure(1, weight=1)  # Informações
        
        # Componente de câmera
        self.cam_view = CamView(self.content_frame, width=800, height=600)
        self.cam_view.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.cam_view.set_recognition_callback(self.process_frame)
        
        # Painel de informações
        self.info_panel = ctk.CTkFrame(self.content_frame)
        self.info_panel.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="nsew")
        self.info_panel.grid_rowconfigure(0, weight=0)  # Estatísticas
        self.info_panel.grid_rowconfigure(1, weight=1)  # Lista de reconhecidos
        self.info_panel.grid_rowconfigure(2, weight=0)  # Ações
        self.info_panel.grid_columnconfigure(0, weight=1)
        
        # Estatísticas
        stats_frame = ctk.CTkFrame(self.info_panel, height=100)
        stats_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        self.stats_label = ctk.CTkLabel(
            stats_frame,
            text="Estatísticas",
            font=("Arial", 16, "bold")
        )
        self.stats_label.pack(pady=(10, 5))
        
        self.faces_count_label = ctk.CTkLabel(
            stats_frame,
            text="Faces cadastradas: 0",
            font=("Arial", 12)
        )
        self.faces_count_label.pack(pady=2)
        
        self.recognized_count_label = ctk.CTkLabel(
            stats_frame,
            text="Reconhecidas agora: 0",
            font=("Arial", 12)
        )
        self.recognized_count_label.pack(pady=2)
        
        # Lista de pessoas reconhecidas
        list_frame = ctk.CTkFrame(self.info_panel)
        list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            list_frame,
            text="Pessoas Reconhecidas",
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, pady=(10, 5))
        
        # Canvas com scrollbar para lista
        self.list_canvas = tk.Canvas(
            list_frame,
            bg="#2b2b2b",
            highlightthickness=0
        )
        self.list_canvas.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        
        scrollbar = tk.Scrollbar(list_frame, command=self.list_canvas.yview)
        scrollbar.grid(row=1, column=1, sticky="ns", pady=(0, 10))
        self.list_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.list_inner_frame = ctk.CTkFrame(self.list_canvas, fg_color="transparent")
        self.list_canvas.create_window((0, 0), window=self.list_inner_frame, anchor="nw")
        
        # Ações
        actions_frame = ctk.CTkFrame(self.info_panel, height=150)
        actions_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        
        ctk.CTkButton(
            actions_frame,
            text="➕ Cadastrar Nova Pessoa",
            command=self.open_register_view,
            height=40,
            font=("Arial", 14)
        ).pack(pady=5, padx=20, fill="x")
        
        ctk.CTkButton(
            actions_frame,
            text="👥 Gerenciar Cadastros",
            command=self.open_faces_view,
            height=40,
            font=("Arial", 14)
        ).pack(pady=5, padx=20, fill="x")
        
        ctk.CTkButton(
            actions_frame,
            text="⚙️ Configurações",
            command=self.open_settings,
            height=40,
            font=("Arial", 14)
        ).pack(pady=5, padx=20, fill="x")
        
        # Footer
        self.footer = ctk.CTkFrame(self, height=40)
        self.footer.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        
        self.status_label = ctk.CTkLabel(
            self.footer,
            text="Sistema pronto. Clique em 'Câmera' para iniciar.",
            font=("Arial", 11)
        )
        self.status_label.pack(side="left", padx=20)
        
        # Inicializa câmera
        self.start_camera()
        self.update_stats()
    
    def start_camera(self):
        """Inicia a câmera"""
        if self.cam_view.start_camera():
            self.is_camera_running = True
            self.status_label.configure(text="Câmera ativa. Reconhecimento em andamento.")
    
    def stop_camera(self):
        """Para a câmera"""
        self.cam_view.stop_camera()
        self.is_camera_running = False
        self.status_label.configure(text="Câmera parada.")
    
    def toggle_camera(self):
        """Alterna estado da câmera"""
        if self.camera_toggle.get():
            self.start_camera()
        else:
            self.stop_camera()
    
    def toggle_recognition(self):
        """Alterna estado do reconhecimento"""
        self.recognition_active = self.recognition_toggle.get()
        status = "ativo" if self.recognition_active else "inativo"
        self.status_label.configure(text=f"Reconhecimento {status}.")
    
    def process_frame(self, frame):
        """
        Processa frame para reconhecimento facial
        
        Args:
            frame: frame da câmera
        
        Returns:
            frame processado
        """
        if not self.recognition_active:
            return frame
        
        current_time = time.time()
        if current_time - self.last_recognition_time >= self.recognition_interval:
            self.last_recognition_time = current_time
            
            try:
                # Processa reconhecimento
                processed_frame, recognized_faces = self.identification_service.identify_faces(frame)
                self.recognized_faces = recognized_faces
                
                # Atualiza interface
                self.update_recognized_list()
                self.update_stats()
                
                return processed_frame
                
            except Exception as e:
                print(f"Erro no reconhecimento: {e}")
                self.status_label.configure(text=f"Erro no reconhecimento: {str(e)[:50]}...")
        
        return frame
    
    def update_recognized_list(self):
        """Atualiza lista de pessoas reconhecidas"""
        # Limpa lista anterior
        for widget in self.list_inner_frame.winfo_children():
            widget.destroy()
        
        # Agrupa por nome
        unique_faces = {}
        for face in self.recognized_faces:
            if face['name'] != "Desconhecido":
                if face['name'] not in unique_faces:
                    unique_faces[face['name']] = {
                        'count': 1,
                        'confidence': face['confidence'],
                        'timestamp': face['timestamp']
                    }
                else:
                    unique_faces[face['name']]['count'] += 1
        
        # Cria cards para cada pessoa reconhecida
        row = 0
        for name, data in unique_faces.items():
            # Tenta obter imagem da pessoa
            image_path = None
            if name in self.face_images_cache:
                image_path = self.face_images_cache[name]
            else:
                # Busca no banco de dados
                profiles = self.face_service.get_all_faces()
                for profile in profiles:
                    if profile['name'] == name:
                        face_path = f"data/faces/{profile['face_image']}"
                        if os.path.exists(face_path):
                            image_path = face_path
                            self.face_images_cache[name] = image_path
                        break
            
            # Cria card
            time_str = data['timestamp'].strftime("%H:%M:%S")
            card = Card(
                self.list_inner_frame,
                title=name,
                subtitle=f"{data['count']}x detectado(s) • {time_str}",
                content=f"Confiança: {data['confidence']:.1%}",
                image_path=image_path,
                width=280,
                height=100
            )
            card.grid(row=row, column=0, padx=5, pady=5, sticky="ew")
            row += 1
        
        # Atualiza tamanho do canvas
        self.list_inner_frame.update_idletasks()
        self.list_canvas.configure(scrollregion=self.list_canvas.bbox("all"))
        
        # Ajusta largura do canvas
        self.list_canvas.configure(width=self.list_inner_frame.winfo_width())
    
    def update_stats(self):
        """Atualiza estatísticas"""
        # Conta faces cadastradas
        profiles = self.face_service.get_all_faces()
        total_faces = len(profiles)
        
        # Conta faces reconhecidas agora
        recognized_now = len([f for f in self.recognized_faces if f['name'] != "Desconhecido"])
        
        self.faces_count_label.configure(text=f"Faces cadastradas: {total_faces}")
        self.recognized_count_label.configure(text=f"Reconhecidas agora: {recognized_now}")
    
    def open_register_view(self):
        """Abre tela de cadastro"""
        self.controller.show_register_view()
    
    def open_faces_view(self):
        """Abre tela de gerenciamento de faces"""
        self.controller.show_faces_view()
    
    def open_settings(self):
        """Abre configurações"""
        self.controller.show_settings()
    
    def refresh_data(self):
        """Atualiza dados do serviço de identificação"""
        self.identification_service.refresh_known_faces()
        self.update_stats()
        self.status_label.configure(text="Dados atualizados com sucesso.")
    
    def on_close(self):
        """Limpeza ao fechar"""
        self.stop_camera()
