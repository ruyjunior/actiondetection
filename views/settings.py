import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
from services.theme_service import ThemeService
from services.config_service import ConfigService
import os

class SettingsView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        
        self.parent = parent
        self.controller = controller
        
        # Serviços
        self.theme_service = ThemeService()
        self.config_service = ConfigService()
        
        # Estado
        self.current_theme = self.theme_service.get_current_theme()
        self.current_config = self.config_service.get_config()
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura a interface de configurações"""
        # Configurar grid principal
        self.grid_rowconfigure(0, weight=0)  # Header
        self.grid_rowconfigure(1, weight=1)  # Conteúdo
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        header_frame = ctk.CTkFrame(self, height=60)
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Configurações do Sistema",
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
        
        # Canvas com scrollbar
        self.canvas = tk.Canvas(
            self.content_frame,
            bg="#2b2b2b",
            highlightthickness=0
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        
        scrollbar = tk.Scrollbar(self.content_frame, command=self.canvas.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.inner_frame = ctk.CTkFrame(self.canvas, fg_color="transparent")
        self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        
        # Configurações
        self.setup_settings_sections()
        
        # Atualiza canvas
        self.inner_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.configure(width=self.inner_frame.winfo_reqwidth())
    
    def setup_settings_sections(self):
        """Configura as seções de configurações"""
        row = 0
        
        # Seção: Aparência
        self.create_section_header("🎨 Aparência", row)
        row += 1
        
        # Tema
        theme_frame = ctk.CTkFrame(self.inner_frame)
        theme_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=10)
        row += 1
        
        ctk.CTkLabel(
            theme_frame,
            text="Tema da Interface:",
            font=("Arial", 14, "bold")
        ).grid(row=0, column=0, sticky="w", padx=10, pady=10)
        
        self.theme_var = tk.StringVar(value=self.current_theme)
        theme_options_frame = ctk.CTkFrame(theme_frame, fg_color="transparent")
        theme_options_frame.grid(row=1, column=0, sticky="w", padx=10, pady=(0, 10))
        
        themes = [
            ("🌙 Escuro", "dark"),
            ("☀️ Claro", "light"),
            ("🔵 Azul", "blue"),
            ("🟢 Verde", "green")
        ]
        
        for i, (label, value) in enumerate(themes):
            ctk.CTkRadioButton(
                theme_options_frame,
                text=label,
                variable=self.theme_var,
                value=value,
                command=self.change_theme,
                font=("Arial", 12)
            ).grid(row=0, column=i, padx=10)
        
        # Seção: Reconhecimento Facial
        self.create_section_header("👁️ Reconhecimento Facial", row)
        row += 1
        
        # Configurações de reconhecimento
        recog_frame = ctk.CTkFrame(self.inner_frame)
        recog_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=10)
        recog_frame.grid_columnconfigure(0, weight=1)
        recog_frame.grid_columnconfigure(1, weight=1)
        row += 1
        
        # Limite de confiança
        ctk.CTkLabel(
            recog_frame,
            text="Limite de Confiança:",
            font=("Arial", 12, "bold")
        ).grid(row=0, column=0, sticky="w", padx=10, pady=10)
        
        self.confidence_var = tk.DoubleVar(value=self.current_config.get('confidence_threshold', 0.6))
        confidence_slider = ctk.CTkSlider(
            recog_frame,
            from_=0.1,
            to=1.0,
            number_of_steps=90,
            variable=self.confidence_var,
            command=self.update_confidence_label
        )
        confidence_slider.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        self.confidence_label = ctk.CTkLabel(
            recog_frame,
            text=f"{self.confidence_var.get():.1%}",
            font=("Arial", 12)
        )
        self.confidence_label.grid(row=0, column=2, padx=10, pady=10)
        
        # Tamanho mínimo do rosto
        ctk.CTkLabel(
            recog_frame,
            text="Tamanho Mínimo do Rosto:",
            font=("Arial", 12, "bold")
        ).grid(row=1, column=0, sticky="w", padx=10, pady=10)
        
        self.face_size_var = tk.IntVar(value=self.current_config.get('min_face_size', 100))
        face_size_slider = ctk.CTkSlider(
            recog_frame,
            from_=50,
            to=300,
            number_of_steps=25,
            variable=self.face_size_var,
            command=self.update_face_size_label
        )
        face_size_slider.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        self.face_size_label = ctk.CTkLabel(
            recog_frame,
            text=f"{self.face_size_var.get()}px",
            font=("Arial", 12)
        )
        self.face_size_label.grid(row=1, column=2, padx=10, pady=10)
        
        # Seção: Sistema
        self.create_section_header("⚙️ Sistema", row)
        row += 1
        
        # Configurações do sistema
        system_frame = ctk.CTkFrame(self.inner_frame)
        system_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=10)
        row += 1
        
        # Auto-start
        self.autostart_var = tk.BooleanVar(value=self.current_config.get('autostart', False))
        ctk.CTkCheckBox(
            system_frame,
            text="Iniciar automaticamente com o Windows",
            variable=self.autostart_var,
            font=("Arial", 12)
        ).pack(anchor="w", padx=10, pady=10)
        
        # Logs
        self.logs_var = tk.BooleanVar(value=self.current_config.get('enable_logs', True))
        ctk.CTkCheckBox(
            system_frame,
            text="Manter logs do sistema",
            variable=self.logs_var,
            font=("Arial", 12)
        ).pack(anchor="w", padx=10, pady=10)
        
        # Backup automático
        self.backup_var = tk.BooleanVar(value=self.current_config.get('auto_backup', True))
        ctk.CTkCheckBox(
            system_frame,
            text="Backup automático dos dados",
            variable=self.backup_var,
            font=("Arial", 12)
        ).pack(anchor="w", padx=10, pady=10)
        
        # Seção: Diretórios
        self.create_section_header("📁 Diretórios", row)
        row += 1
        
        # Diretórios
        dirs_frame = ctk.CTkFrame(self.inner_frame)
        dirs_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=10)
        dirs_frame.grid_columnconfigure(0, weight=1)
        dirs_frame.grid_columnconfigure(1, weight=0)
        row += 1
        
        # Diretório de faces
        ctk.CTkLabel(
            dirs_frame,
            text="Diretório de Faces:",
            font=("Arial", 12, "bold")
        ).grid(row=0, column=0, sticky="w", padx=10, pady=10)
        
        self.faces_dir_var = tk.StringVar(value=self.current_config.get('faces_dir', 'data/faces'))
        faces_dir_entry = ctk.CTkEntry(
            dirs_frame,
            textvariable=self.faces_dir_var,
            width=300,
            height=35
        )
        faces_dir_entry.grid(row=0, column=1, padx=10, pady=10)
        
        ctk.CTkButton(
            dirs_frame,
            text="📁",
            command=lambda: self.browse_directory(self.faces_dir_var),
            width=40,
            height=35
        ).grid(row=0, column=2, padx=(0, 10), pady=10)
        
        # Diretório de logs
        ctk.CTkLabel(
            dirs_frame,
            text="Diretório de Logs:",
            font=("Arial", 12, "bold")
        ).grid(row=1, column=0, sticky="w", padx=10, pady=10)
        
        self.logs_dir_var = tk.StringVar(value=self.current_config.get('logs_dir', 'data/logs'))
        logs_dir_entry = ctk.CTkEntry(
            dirs_frame,
            textvariable=self.logs_dir_var,
            width=300,
            height=35
        )
        logs_dir_entry.grid(row=1, column=1, padx=10, pady=10)
        
        ctk.CTkButton(
            dirs_frame,
            text="📁",
            command=lambda: self.browse_directory(self.logs_dir_var),
            width=40,
            height=35
        ).grid(row=1, column=2, padx=(0, 10), pady=10)
        
        # Seção: Ações
        self.create_section_header("🔧 Ações", row)
        row += 1
        
        # Botões de ação
        actions_frame = ctk.CTkFrame(self.inner_frame)
        actions_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=10)
        row += 1
        
        # Botões em linha
        buttons_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        buttons_frame.pack(pady=20)
        
        ctk.CTkButton(
            buttons_frame,
            text="💾 Salvar Configurações",
            command=self.save_settings,
            width=180,
            height=40,
            font=("Arial", 14, "bold")
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="🔄 Restaurar Padrões",
            command=self.restore_defaults,
            width=180,
            height=40,
            font=("Arial", 14)
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="🗑️ Limpar Dados",
            command=self.clear_data,
            width=180,
            height=40,
            font=("Arial", 14),
            fg_color=("red", "darkred")
        ).pack(side="left", padx=10)
    
    def create_section_header(self, title, row):
        """Cria cabeçalho de seção"""
        header_frame = ctk.CTkFrame(self.inner_frame, height=40)
        header_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header_frame,
            text=title,
            font=("Arial", 18, "bold")
        ).pack(side="left", padx=20)
    
    def change_theme(self):
        """Altera o tema"""
        theme = self.theme_var.get()
        self.theme_service.set_theme(theme)
        self.theme_service.apply_theme()
        
        # Atualiza toda a aplicação
        self.controller.update_theme()
    
    def update_confidence_label(self, value):
        """Atualiza label do limite de confiança"""
        self.confidence_label.configure(text=f"{float(value):.1%}")
    
    def update_face_size_label(self, value):
        """Atualiza label do tamanho do rosto"""
        self.face_size_label.configure(text=f"{int(value)}px")
    
    def browse_directory(self, var):
        """Abre diálogo para selecionar diretório"""
        directory = filedialog.askdirectory()
        if directory:
            var.set(directory)
    
    def save_settings(self):
        """Salva todas as configurações"""
        config = {
            'theme': self.theme_var.get(),
            'confidence_threshold': self.confidence_var.get(),
            'min_face_size': self.face_size_var.get(),
            'autostart': self.autostart_var.get(),
            'enable_logs': self.logs_var.get(),
            'auto_backup': self.backup_var.get(),
            'faces_dir': self.faces_dir_var.get(),
            'logs_dir': self.logs_dir_var.get()
        }
        
        # Salva configurações
        result = self.config_service.save_config(config)
        
        if result['success']:
            messagebox.showinfo("Sucesso", "Configurações salvas com sucesso!")
            
            # Aplica tema se mudou
            if config['theme'] != self.current_theme:
                self.change_theme()
        else:
            messagebox.showerror("Erro", f"Falha ao salvar configurações: {result['message']}")
    
    def restore_defaults(self):
        """Restaura configurações padrão"""
        if not messagebox.askyesno("Confirmar", "Restaurar todas as configurações para os valores padrão?"):
            return
        
        # Restaura padrões
        result = self.config_service.restore_defaults()
        
        if result['success']:
            messagebox.showinfo("Sucesso", "Configurações restauradas para os valores padrão!")
            
            # Recarrega interface
            self.controller.show_settings()
        else:
            messagebox.showerror("Erro", f"Falha ao restaurar configurações: {result['message']}")
    
    def clear_data(self):
        """Limpa dados do sistema"""
        if not messagebox.askyesno("Confirmar", 
            "⚠️ ATENÇÃO!\n\n"
            "Esta ação irá limpar:\n"
            "• Todos os logs do sistema\n"
            "• Cache de reconhecimento\n"
            "• Configurações temporárias\n\n"
            "Os dados de faces e usuários NÃO serão afetados.\n\n"
            "Deseja continuar?"):
            return
        
        # Limpa dados
        result = self.config_service.clear_system_data()
        
        if result['success']:
            messagebox.showinfo("Sucesso", "Dados do sistema limpos com sucesso!")
        else:
            messagebox.showerror("Erro", f"Falha ao limpar dados: {result['message']}")