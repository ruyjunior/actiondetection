import customtkinter as ctk
from datetime import datetime

class Footer(ctk.CTkFrame):
    def __init__(self, parent, app_name="Sistema de Reconhecimento Facial"):
        """
        Componente Footer personalizado
        
        Args:
            parent: widget pai
            app_name: nome da aplicação
        """
        super().__init__(parent, height=40)
        
        self.parent = parent
        self.app_name = app_name
        
        # Configurações
        self.corner_radius = 0
        self.border_width = 1
        self.border_color = ("gray70", "gray30")
        
        self.setup_ui()
        self.start_clock()
    
    def setup_ui(self):
        """Configura a interface do footer"""
        self.grid_propagate(False)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)  # Esquerda
        self.grid_columnconfigure(1, weight=1)  # Centro
        self.grid_columnconfigure(2, weight=1)  # Direita
        
        # Frame interno
        self.inner_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.inner_frame.grid(row=0, column=0, columnspan=3, sticky="nsew")
        self.inner_frame.grid_rowconfigure(0, weight=1)
        self.inner_frame.grid_columnconfigure(0, weight=1)
        self.inner_frame.grid_columnconfigure(1, weight=1)
        self.inner_frame.grid_columnconfigure(2, weight=1)
        
        # Informações à esquerda
        self.left_frame = ctk.CTkFrame(self.inner_frame, fg_color="transparent")
        self.left_frame.grid(row=0, column=0, padx=20, sticky="w")
        
        self.app_label = ctk.CTkLabel(
            self.left_frame,
            text=self.app_name,
            font=("Arial", 11),
            text_color=("gray50", "gray60")
        )
        self.app_label.grid(row=0, column=0, padx=(0, 10))
        
        self.version_label = ctk.CTkLabel(
            self.left_frame,
            text="v1.0.0",
            font=("Arial", 10),
            text_color=("gray40", "gray50")
        )
        self.version_label.grid(row=0, column=1)
        
        # Status no centro
        self.center_frame = ctk.CTkFrame(self.inner_frame, fg_color="transparent")
        self.center_frame.grid(row=0, column=1, sticky="nsew")
        
        self.status_label = ctk.CTkLabel(
            self.center_frame,
            text="Sistema pronto",
            font=("Arial", 11)
        )
        self.status_label.grid(row=0, column=0)
        
        # Informações à direita
        self.right_frame = ctk.CTkFrame(self.inner_frame, fg_color="transparent")
        self.right_frame.grid(row=0, column=2, padx=20, sticky="e")
        
        self.clock_label = ctk.CTkLabel(
            self.right_frame,
            text="00:00:00",
            font=("Arial", 11, "bold")
        )
        self.clock_label.grid(row=0, column=0, padx=(0, 10))
        
        self.date_label = ctk.CTkLabel(
            self.right_frame,
            text="01/01/2024",
            font=("Arial", 11)
        )
        self.date_label.grid(row=0, column=1)
    
    def start_clock(self):
        """Inicia o relógio atualizado"""
        self.update_clock()
    
    def update_clock(self):
        """Atualiza data e hora"""
        now = datetime.now()
        
        # Formata hora
        time_str = now.strftime("%H:%M:%S")
        self.clock_label.configure(text=time_str)
        
        # Formata data
        date_str = now.strftime("%d/%m/%Y")
        self.date_label.configure(text=date_str)
        
        # Agenda próxima atualização (1 segundo)
        self.after(1000, self.update_clock)
    
    def set_app_name(self, app_name):
        """Atualiza nome da aplicação"""
        self.app_name = app_name
        self.app_label.configure(text=app_name)
    
    def set_version(self, version):
        """Atualiza versão"""
        self.version_label.configure(text=version)
    
    def set_status(self, message, status_type="info"):
        """
        Atualiza mensagem de status
        
        Args:
            message: mensagem a exibir
            status_type: "info", "success", "warning", "error"
        """
        colors = {
            "info": ("gray50", "gray60"),
            "success": ("green", "lightgreen"),
            "warning": ("orange", "yellow"),
            "error": ("red", "lightcoral")
        }
        
        color = colors.get(status_type, ("gray50", "gray60"))
        
        self.status_label.configure(
            text=message,
            text_color=color
        )
        
        # Auto-reset para info após 5 segundos para sucesso/warning
        if status_type in ["success", "warning"]:
            self.after(5000, lambda: self.set_status("Sistema pronto", "info"))
    
    def add_status_icon(self, icon_text, tooltip=""):
        """
        Adiciona ícone de status à direita
        
        Args:
            icon_text: texto do ícone (emoji ou caractere)
            tooltip: texto da dica (não implementado no CTk)
        """
        icon_label = ctk.CTkLabel(
            self.right_frame,
            text=icon_text,
            font=("Arial", 12),
            text_color=("gray50", "gray60")
        )
        
        # Conta widgets existentes
        existing_widgets = self.right_frame.winfo_children()
        column = len(existing_widgets) - 2  # -2 porque já tem clock e date
        
        icon_label.grid(row=0, column=column, padx=(0, 5))
    
    def set_style(self, corner_radius=None, border_width=None, border_color=None, bg_color=None):
        """Aplica estilo personalizado"""
        if corner_radius is not None:
            self.corner_radius = corner_radius
            self.configure(corner_radius=corner_radius)
        
        if border_width is not None:
            self.border_width = border_width
            self.configure(border_width=border_width)
        
        if border_color is not None:
            self.border_color = border_color
            self.configure(border_color=border_color)
        
        if bg_color is not None:
            self.configure(fg_color=bg_color)
    
    def get_info(self):
        """Retorna informações do footer"""
        return {
            "app_name": self.app_name,
            "current_time": self.clock_label.cget("text"),
            "current_date": self.date_label.cget("text"),
            "status": self.status_label.cget("text")
        }
