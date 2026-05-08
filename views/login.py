import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from services.login_service import LoginService
from services.theme_service import ThemeService

class LoginView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        
        self.parent = parent
        self.controller = controller
        
        # Serviços
        self.login_service = LoginService()
        self.theme_service = ThemeService()
        
        # Aplica tema
        self.theme_service.apply_theme()
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura a interface de login"""
        # Configura grid principal
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Frame central
        center_frame = ctk.CTkFrame(self, fg_color="transparent")
        center_frame.grid(row=0, column=0, sticky="nsew")
        center_frame.grid_rowconfigure(0, weight=1)
        center_frame.grid_rowconfigure(1, weight=0)
        center_frame.grid_rowconfigure(2, weight=1)
        center_frame.grid_columnconfigure(0, weight=1)
        center_frame.grid_columnconfigure(1, weight=0)
        center_frame.grid_columnconfigure(2, weight=1)
        
        # Card de login
        login_card = ctk.CTkFrame(center_frame, width=400, height=500)
        login_card.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)
        login_card.grid_propagate(False)
        login_card.grid_rowconfigure(0, weight=0)  # Logo
        login_card.grid_rowconfigure(1, weight=0)  # Título
        login_card.grid_rowconfigure(2, weight=0)  # Formulário
        login_card.grid_rowconfigure(3, weight=1)  # Espaço
        login_card.grid_rowconfigure(4, weight=0)  # Botões
        login_card.grid_columnconfigure(0, weight=1)
        
        # Logo
        logo_frame = ctk.CTkFrame(login_card, fg_color="transparent", height=100)
        logo_frame.grid(row=0, column=0, pady=20)
        
        ctk.CTkLabel(
            logo_frame,
            text="👁️",
            font=("Arial", 48)
        ).pack()
        
        ctk.CTkLabel(
            logo_frame,
            text="Reconhecimento Facial",
            font=("Arial", 18, "bold")
        ).pack(pady=(5, 0))
        
        # Título
        ctk.CTkLabel(
            login_card,
            text="Login do Sistema",
            font=("Arial", 24, "bold")
        ).grid(row=1, column=0, pady=(0, 30))
        
        # Formulário
        form_frame = ctk.CTkFrame(login_card, fg_color="transparent")
        form_frame.grid(row=2, column=0, padx=40, pady=20, sticky="nsew")
        form_frame.grid_columnconfigure(0, weight=1)
        
        # Usuário
        ctk.CTkLabel(
            form_frame,
            text="Usuário:",
            font=("Arial", 14),
            anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.username_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Digite seu usuário",
            height=40,
            font=("Arial", 14)
        )
        self.username_entry.grid(row=1, column=0, pady=(0, 20), sticky="ew")
        self.username_entry.bind("<Return>", lambda e: self.login())
        
        # Senha
        ctk.CTkLabel(
            form_frame,
            text="Senha:",
            font=("Arial", 14),
            anchor="w"
        ).grid(row=2, column=0, sticky="w", pady=(0, 5))
        
        self.password_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Digite sua senha",
            show="•",
            height=40,
            font=("Arial", 14)
        )
        self.password_entry.grid(row=3, column=0, pady=(0, 30), sticky="ew")
        self.password_entry.bind("<Return>", lambda e: self.login())
        
        # Botões
        buttons_frame = ctk.CTkFrame(login_card, fg_color="transparent")
        buttons_frame.grid(row=4, column=0, padx=40, pady=(0, 30), sticky="ew")
        buttons_frame.grid_columnconfigure(0, weight=1)
        buttons_frame.grid_columnconfigure(1, weight=1)
        
        # Botão login
        ctk.CTkButton(
            buttons_frame,
            text="Entrar",
            command=self.login,
            height=45,
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 15))
        
        # Links
        ctk.CTkButton(
            buttons_frame,
            text="Esqueci a senha",
            command=self.forgot_password,
            fg_color="transparent",
            hover_color=("gray80", "gray30"),
            height=30,
            font=("Arial", 12)
        ).grid(row=1, column=0, sticky="w")
        
        ctk.CTkButton(
            buttons_frame,
            text="Sobre o sistema",
            command=self.about_system,
            fg_color="transparent",
            hover_color=("gray80", "gray30"),
            height=30,
            font=("Arial", 12)
        ).grid(row=1, column=1, sticky="e")
        
        # Status
        self.status_label = ctk.CTkLabel(
            login_card,
            text="",
            font=("Arial", 12),
            text_color=("gray50", "gray60")
        )
        self.status_label.grid(row=5, column=0, pady=(0, 20))
        
        # Foco no campo de usuário
        self.username_entry.focus()
        
        # Credenciais padrão para teste
        self.show_test_credentials()
    
    def show_test_credentials(self):
        """Mostra credenciais de teste (apenas em desenvolvimento)"""
        test_frame = ctk.CTkFrame(self, fg_color="transparent")
        test_frame.grid(row=2, column=0, pady=(0, 20))
        
        ctk.CTkLabel(
            test_frame,
            text="Credenciais de teste:",
            font=("Arial", 11),
            text_color=("gray50", "gray60")
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkLabel(
            test_frame,
            text="admin / admin123",
            font=("Arial", 11, "bold"),
            text_color=("green", "lightgreen")
        ).pack(side="left")
    
    def login(self):
        """Realiza login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            self.status_label.configure(
                text="Preencha todos os campos.",
                text_color=("red", "lightcoral")
            )
            return
        
        # Mostra loading
        self.status_label.configure(
            text="Autenticando...",
            text_color=("gray50", "gray60")
        )
        self.update()
        
        # Autentica
        result = self.login_service.authenticate(username, password)
        
        if result['success']:
            self.status_label.configure(
                text="Login realizado com sucesso!",
                text_color=("green", "lightgreen")
            )
            
            # Salva usuário no controller
            self.controller.current_user = result['user']
            
            # Aguarda um pouco e vai para tela principal
            self.after(1000, lambda: self.controller.show_main_view())
        else:
            self.status_label.configure(
                text=result['message'],
                text_color=("red", "lightcoral")
            )
    
    def forgot_password(self):
        """Esqueci a senha"""
        messagebox.showinfo(
            "Recuperar Senha",
            "Entre em contato com o administrador do sistema para redefinir sua senha."
        )
    
    def about_system(self):
        """Sobre o sistema"""
        messagebox.showinfo(
            "Sobre o Sistema",
            "Sistema de Reconhecimento Facial\n\n"
            "Versão: 1.0.0\n"
            "Desenvolvido para Windows\n"
            "Tecnologias: Python, OpenCV, face_recognition\n\n"
            "Funcionalidades:\n"
            "• Cadastro de faces\n"
            "• Reconhecimento em tempo real\n"
            "• Gerenciamento de usuários\n"
            "• Interface moderna com CustomTkinter"
        )
    
    def reset_form(self):
        """Reseta formulário"""
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.status_label.configure(text="")
        self.username_entry.focus()
