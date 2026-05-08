import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
import cv2
from PIL import Image, ImageTk
import tempfile
import os
from services.face_service import FaceService
from components.modal import Modal

class RegisterView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        
        self.parent = parent
        self.controller = controller
        
        # Serviços
        self.face_service = FaceService()
        
        # Estado
        self.current_image = None
        self.video_capture = None
        self.is_capturing = False
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura a interface de cadastro de faces"""
        # Configurar grid principal
        self.grid_rowconfigure(0, weight=0)  # Header
        self.grid_rowconfigure(1, weight=1)  # Conteúdo
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        header_frame = ctk.CTkFrame(self, height=60)
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Cadastro de Nova Face",
            font=("Arial", 24, "bold")
        ).pack(side="left", padx=20)
        
        # Botão voltar
        ctk.CTkButton(
            header_frame,
            text="← Voltar",
            command=self.controller.show_main_view,
            width=100,
            height=30
        ).pack(side="right", padx=20)
        
        # Conteúdo principal
        self.content_frame = ctk.CTkFrame(self)
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(1, weight=1)
        
        # Painel esquerdo - Captura
        left_panel = ctk.CTkFrame(self.content_frame)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=10)
        left_panel.grid_rowconfigure(0, weight=0)  # Título
        left_panel.grid_rowconfigure(1, weight=1)  # Câmera
        left_panel.grid_rowconfigure(2, weight=0)  # Controles
        left_panel.grid_columnconfigure(0, weight=1)
        
        # Título da câmera
        ctk.CTkLabel(
            left_panel,
            text="Captura da Imagem",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, pady=(10, 20))
        
        # Frame da câmera
        self.camera_frame = ctk.CTkFrame(left_panel, width=400, height=400)
        self.camera_frame.grid(row=1, column=0, padx=20, pady=10)
        self.camera_frame.grid_propagate(False)
        
        self.camera_label = ctk.CTkLabel(
            self.camera_frame,
            text="Clique em 'Iniciar Câmera'",
            font=("Arial", 14),
            width=400,
            height=400
        )
        self.camera_label.pack(padx=10, pady=10)
        
        # Controles da câmera
        camera_controls = ctk.CTkFrame(left_panel, fg_color="transparent")
        camera_controls.grid(row=2, column=0, pady=(0, 20))
        
        self.start_camera_btn = ctk.CTkButton(
            camera_controls,
            text="🎥 Iniciar Câmera",
            command=self.start_camera,
            width=150,
            height=40,
            font=("Arial", 14)
        )
        self.start_camera_btn.pack(side="left", padx=5)
        
        self.capture_btn = ctk.CTkButton(
            camera_controls,
            text="📸 Capturar",
            command=self.capture_image,
            width=150,
            height=40,
            font=("Arial", 14),
            state="disabled"
        )
        self.capture_btn.pack(side="left", padx=5)
        
        ctk.CTkButton(
            camera_controls,
            text="📁 Carregar Imagem",
            command=self.load_image,
            width=150,
            height=40,
            font=("Arial", 14)
        ).pack(side="left", padx=5)
        
        # Painel direito - Formulário
        right_panel = ctk.CTkFrame(self.content_frame)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(5, 0), pady=10)
        right_panel.grid_rowconfigure(0, weight=0)  # Título
        right_panel.grid_rowconfigure(1, weight=0)  # Preview
        right_panel.grid_rowconfigure(2, weight=0)  # Formulário
        right_panel.grid_rowconfigure(3, weight=1)  # Espaço
        right_panel.grid_rowconfigure(4, weight=0)  # Botões
        right_panel.grid_columnconfigure(0, weight=1)
        
        # Título do formulário
        ctk.CTkLabel(
            right_panel,
            text="Informações da Pessoa",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, pady=(10, 20))
        
        # Preview da imagem
        self.preview_frame = ctk.CTkFrame(right_panel, width=200, height=200)
        self.preview_frame.grid(row=1, column=0, pady=(0, 20))
        self.preview_frame.grid_propagate(False)
        
        self.preview_label = ctk.CTkLabel(
            self.preview_frame,
            text="Nenhuma imagem\nselecionada",
            font=("Arial", 12),
            width=200,
            height=200
        )
        self.preview_label.pack(padx=10, pady=10)
        
        # Formulário
        form_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
        form_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        form_frame.grid_columnconfigure(0, weight=1)
        
        # Nome
        ctk.CTkLabel(
            form_frame,
            text="Nome Completo:",
            font=("Arial", 14, "bold"),
            anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.name_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Digite o nome completo",
            height=40,
            font=("Arial", 14)
        )
        self.name_entry.grid(row=1, column=0, pady=(0, 15), sticky="ew")
        
        # Matrícula
        ctk.CTkLabel(
            form_frame,
            text="Matrícula (opcional):",
            font=("Arial", 14),
            anchor="w"
        ).grid(row=2, column=0, sticky="w", pady=(0, 5))
        
        self.registration_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Digite a matrícula",
            height=40,
            font=("Arial", 14)
        )
        self.registration_entry.grid(row=3, column=0, pady=(0, 15), sticky="ew")
        
        # Departamento
        ctk.CTkLabel(
            form_frame,
            text="Departamento (opcional):",
            font=("Arial", 14),
            anchor="w"
        ).grid(row=4, column=0, sticky="w", pady=(0, 5))
        
        self.department_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Digite o departamento",
            height=40,
            font=("Arial", 14)
        )
        self.department_entry.grid(row=5, column=0, pady=(0, 20), sticky="ew")
        
        # Status
        self.status_label = ctk.CTkLabel(
            right_panel,
            text="",
            font=("Arial", 12),
            text_color=("gray50", "gray60")
        )
        self.status_label.grid(row=3, column=0, pady=10)
        
        # Botões de ação
        action_buttons = ctk.CTkFrame(right_panel, fg_color="transparent")
        action_buttons.grid(row=4, column=0, pady=(0, 20))
        
        ctk.CTkButton(
            action_buttons,
            text="💾 Salvar Cadastro",
            command=self.save_registration,
            width=180,
            height=45,
            font=("Arial", 16, "bold")
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            action_buttons,
            text="🗑️ Limpar",
            command=self.clear_form,
            width=120,
            height=45,
            font=("Arial", 16)
        ).pack(side="left", padx=5)
    
    def start_camera(self):
        """Inicia a câmera"""
        try:
            self.video_capture = cv2.VideoCapture(0)
            if not self.video_capture.isOpened():
                messagebox.showerror("Erro", "Não foi possível acessar a câmera.")
                return
            
            self.is_capturing = True
            self.start_camera_btn.configure(text="⏹️ Parar Câmera", command=self.stop_camera)
            self.capture_btn.configure(state="normal")
            self.update_camera()
            
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao iniciar câmera: {str(e)}")
    
    def stop_camera(self):
        """Para a câmera"""
        self.is_capturing = False
        if self.video_capture:
            self.video_capture.release()
        
        self.start_camera_btn.configure(text="🎥 Iniciar Câmera", command=self.start_camera)
        self.capture_btn.configure(state="disabled")
        self.camera_label.configure(text="Câmera parada")
    
    def update_camera(self):
        """Atualiza frame da câmera"""
        if self.is_capturing and self.video_capture and self.video_capture.isOpened():
            ret, frame = self.video_capture.read()
            
            if ret:
                # Detecta rostos
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                face_cascade = cv2.CascadeClassifier(
                    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
                )
                faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                
                # Desenha retângulos
                for (x, y, w, h) in faces:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.putText(frame, "Rosto Detectado", (x, y-10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
                # Converte para display
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                from PIL import Image, ImageTk
                image = Image.fromarray(rgb_frame)
                image = image.resize((380, 380), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                
                self.camera_label.configure(image=photo, text="")
                self.camera_label.image = photo
            
            # Agenda próximo frame
            if self.is_capturing:
                self.after(10, self.update_camera)
    
    def capture_image(self):
        """Captura imagem da câmera"""
        if self.video_capture and self.video_capture.isOpened():
            ret, frame = self.video_capture.read()
            
            if ret:
                self.current_image = frame.copy()
                self.show_preview(frame)
                self.status_label.configure(
                    text="Imagem capturada com sucesso!",
                    text_color=("green", "lightgreen")
                )
    
    def load_image(self):
        """Carrega imagem do arquivo"""
        filepath = filedialog.askopenfilename(
            filetypes=[
                ("Imagens", "*.jpg *.jpeg *.png *.bmp"),
                ("Todos os arquivos", "*.*")
            ]
        )
        
        if filepath:
            try:
                self.current_image = cv2.imread(filepath)
                if self.current_image is None:
                    messagebox.showerror("Erro", "Não foi possível carregar a imagem.")
                    return
                
                self.show_preview(self.current_image)
                self.status_label.configure(
                    text="Imagem carregada com sucesso!",
                    text_color=("green", "lightgreen")
                )
                
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao carregar imagem: {str(e)}")
    
    def show_preview(self, image):
        """Exibe preview da imagem"""
        try:
            # Converte BGR para RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            from PIL import Image, ImageTk
            pil_image = Image.fromarray(rgb_image)
            pil_image = pil_image.resize((180, 180), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(pil_image)
            
            self.preview_label.configure(image=photo, text="")
            self.preview_label.image = photo
            
        except Exception as e:
            print(f"Erro ao exibir preview: {e}")
    
    def save_registration(self):
        """Salva o cadastro"""
        # Valida dados
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Erro", "O nome é obrigatório.")
            return
        
        if self.current_image is None:
            messagebox.showerror("Erro", "Selecione ou capture uma imagem.")
            return
        
        # Prepara dados
        person_data = {
            "name": name,
            "registration": self.registration_entry.get().strip() or None,
            "department": self.department_entry.get().strip() or None
        }
        
        # Mostra loading
        self.status_label.configure(
            text="Processando imagem e salvando...",
            text_color=("gray50", "gray60")
        )
        self.update()
        
        # Cadastra face
        result = self.face_service.register_face(person_data, self.current_image)
        
        if result['success']:
            self.status_label.configure(
                text=result['message'],
                text_color=("green", "lightgreen")
            )
            
            # Limpa formulário após sucesso
            self.after(2000, self.clear_form)
            
            # Atualiza dados no sistema
            self.controller.refresh_data()
        else:
            self.status_label.configure(
                text=result['message'],
                text_color=("red", "lightcoral")
            )
    
    def clear_form(self):
        """Limpa o formulário"""
        self.name_entry.delete(0, tk.END)
        self.registration_entry.delete(0, tk.END)
        self.department_entry.delete(0, tk.END)
        self.current_image = None
        
        self.preview_label.configure(
            image="",
            text="Nenhuma imagem\nselecionada"
        )
        
        self.status_label.configure(text="")
        
        # Para a câmera se estiver ativa
        if self.is_capturing:
            self.stop_camera()
    
    def on_close(self):
        """Limpeza ao fechar"""
        if self.is_capturing and self.video_capture:
            self.video_capture.release()