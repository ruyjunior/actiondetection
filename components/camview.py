import customtkinter as ctk
import tkinter as tk
from PIL import Image, ImageTk
import cv2
import threading
import time

class CamView(ctk.CTkFrame):
    def __init__(self, parent, width=640, height=480):
        super().__init__(parent)
        
        self.parent = parent
        self.width = width
        self.height = height
        
        # Estado da câmera
        self.video_capture = None
        self.is_running = False
        self.current_frame = None
        self.recognition_callback = None
        
        # Configurações
        self.fps = 30
        self.show_fps = True
        self.mirror = True
        
        # Contadores
        self.frame_count = 0
        self.start_time = time.time()
        self.current_fps = 0
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura a interface do componente"""
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Frame principal
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.grid(row=0, column=0, padx=0, pady=0, sticky="nsew")
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)
        
        # Label para exibir a câmera
        self.camera_label = ctk.CTkLabel(
            self.main_frame, 
            text="Câmera não iniciada",
            width=self.width,
            height=self.height
        )
        self.camera_label.grid(row=0, column=0, padx=0, pady=0, sticky="nsew")
        
        # Overlay para FPS
        self.fps_label = ctk.CTkLabel(
            self.main_frame,
            text="FPS: 0",
            font=("Arial", 12, "bold"),
            text_color="white",
            bg_color="black",
            corner_radius=5
        )
        self.fps_label.grid(row=0, column=0, padx=10, pady=10, sticky="ne")
        self.fps_label.grid_remove()  # Escondido inicialmente
        
        # Status overlay
        self.status_label = ctk.CTkLabel(
            self.main_frame,
            text="",
            font=("Arial", 14, "bold"),
            text_color="white",
            bg_color="rgba(0, 0, 0, 0.7)",
            corner_radius=5
        )
        self.status_label.grid(row=0, column=0, padx=10, pady=(40, 10), sticky="ne")
        self.status_label.grid_remove()
    
    def start_camera(self, camera_index=0):
        """
        Inicia a captura da câmera
        
        Args:
            camera_index: índice da câmera (0 para padrão)
        
        Returns:
            bool: True se iniciou com sucesso
        """
        try:
            if self.video_capture is None or not self.video_capture.isOpened():
                self.video_capture = cv2.VideoCapture(camera_index)
                
                # Configura resolução
                self.video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
                self.video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            
            if self.video_capture.isOpened():
                self.is_running = True
                self.frame_count = 0
                self.start_time = time.time()
                
                # Mostra FPS label se configurado
                if self.show_fps:
                    self.fps_label.grid()
                
                self.update_status("Câmera ativa", "success")
                self.update_camera()
                return True
            else:
                self.update_status("Não foi possível abrir a câmera", "error")
                return False
                
        except Exception as e:
            print(f"Erro ao iniciar câmera: {e}")
            self.update_status(f"Erro: {str(e)}", "error")
            return False
    
    def stop_camera(self):
        """Para a captura da câmera"""
        self.is_running = False
        
        if self.video_capture:
            self.video_capture.release()
        
        # Limpa display
        self.camera_label.configure(image="", text="Câmera parada")
        self.fps_label.grid_remove()
        self.update_status("Câmera parada", "info")
    
    def update_camera(self):
        """Atualiza o frame da câmera"""
        if self.is_running and self.video_capture and self.video_capture.isOpened():
            ret, frame = self.video_capture.read()
            
            if ret:
                # Aplica espelhamento se configurado
                if self.mirror:
                    frame = cv2.flip(frame, 1)
                
                # Processa frame (reconhecimento, etc.)
                processed_frame = self.process_frame(frame)
                
                # Atualiza FPS
                self.frame_count += 1
                elapsed_time = time.time() - self.start_time
                
                if elapsed_time >= 1.0:  # Atualiza FPS a cada segundo
                    self.current_fps = self.frame_count / elapsed_time
                    self.frame_count = 0
                    self.start_time = time.time()
                    
                    if self.show_fps:
                        self.fps_label.configure(text=f"FPS: {int(self.current_fps)}")
                
                # Converte para display
                self.current_frame = processed_frame
                image = self.convert_frame(processed_frame)
                
                # Atualiza interface
                self.camera_label.configure(image=image)
                self.camera_label.image = image  # Mantém referência
            
            # Agenda próximo frame
            if self.is_running:
                self.after(max(1, int(1000/self.fps)), self.update_camera)
    
    def process_frame(self, frame):
        """
        Processa o frame (para ser sobrescrito por subclasses)
        
        Args:
            frame: frame da câmera
        
        Returns:
            frame processado
        """
        # Chama callback de reconhecimento se existir
        if self.recognition_callback:
            try:
                frame = self.recognition_callback(frame)
            except Exception as e:
                print(f"Erro no callback de reconhecimento: {e}")
        
        return frame
    
    def convert_frame(self, frame):
        """
        Converte frame OpenCV para imagem Tkinter
        
        Args:
            frame: frame OpenCV
        
        Returns:
            ImageTk.PhotoImage
        """
        try:
            # Converte BGR para RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Converte para PIL Image
            image = Image.fromarray(rgb_frame)
            
            # Redimensiona se necessário
            img_width, img_height = image.size
            if img_width != self.width or img_height != self.height:
                image = image.resize((self.width, self.height), Image.Resampling.LANCZOS)
            
            # Converte para PhotoImage
            photo = ImageTk.PhotoImage(image=image)
            
            return photo
            
        except Exception as e:
            print(f"Erro ao converter frame: {e}")
            # Retorna imagem de erro
            error_image = Image.new('RGB', (self.width, self.height), color='red')
            return ImageTk.PhotoImage(image=error_image)
    
    def set_recognition_callback(self, callback):
        """
        Define callback para processamento de reconhecimento
        
        Args:
            callback: função que recebe frame e retorna frame processado
        """
        self.recognition_callback = callback
    
    def update_status(self, message, status_type="info"):
        """
        Atualiza mensagem de status
        
        Args:
            message: mensagem a exibir
            status_type: "info", "success", "warning", "error"
        """
        colors = {
            "info": "blue",
            "success": "green",
            "warning": "orange",
            "error": "red"
        }
        
        color = colors.get(status_type, "blue")
        
        self.status_label.configure(
            text=message,
            bg_color=color
        )
        
        if message:
            self.status_label.grid()
        else:
            self.status_label.grid_remove()
        
        # Auto-esconde após 3 segundos para mensagens de sucesso/info
        if status_type in ["info", "success"]:
            self.after(3000, lambda: self.update_status(""))
    
    def capture_frame(self):
        """
        Captura o frame atual
        
        Returns:
            numpy array ou None
        """
        return self.current_frame
    
    def save_frame(self, filepath):
        """
        Salva o frame atual em arquivo
        
        Args:
            filepath: caminho do arquivo
        
        Returns:
            bool: True se salvou com sucesso
        """
        if self.current_frame is not None:
            try:
                cv2.imwrite(filepath, self.current_frame)
                self.update_status(f"Imagem salva: {filepath}", "success")
                return True
            except Exception as e:
                print(f"Erro ao salvar frame: {e}")
                self.update_status(f"Erro ao salvar: {str(e)}", "error")
                return False
        return False
    
    def set_resolution(self, width, height):
        """
        Define nova resolução
        
        Args:
            width: largura
            height: altura
        """
        self.width = width
        self.height = height
        
        # Atualiza tamanho do label
        self.camera_label.configure(width=width, height=height)
        
        # Reconfigura câmera se estiver rodando
        if self.is_running and self.video_capture:
            self.video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    
    def toggle_mirror(self):
        """Alterna espelhamento da imagem"""
        self.mirror = not self.mirror
    
    def toggle_fps_display(self):
        """Alterna exibição do FPS"""
        self.show_fps = not self.show_fps
        if self.show_fps and self.is_running:
            self.fps_label.grid()
        else:
            self.fps_label.grid_remove()
    
    def get_camera_info(self):
        """
        Retorna informações da câmera
        
        Returns:
            dict: informações
        """
        if self.video_capture and self.video_capture.isOpened():
            width = int(self.video_capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.video_capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = self.video_capture.get(cv2.CAP_PROP_FPS)
            
            return {
                "width": width,
                "height": height,
                "fps": fps,
                "is_running": self.is_running,
                "mirror": self.mirror,
                "current_fps": int(self.current_fps) if self.current_fps else 0
            }
        else:
            return {
                "width": self.width,
                "height": self.height,
                "fps": self.fps,
                "is_running": False,
                "mirror": self.mirror,
                "current_fps": 0
            }
    
    def on_close(self):
        """Limpeza ao fechar"""
        self.stop_camera()