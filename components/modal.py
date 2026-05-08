import customtkinter as ctk
import tkinter as tk

class Modal(ctk.CTkToplevel):
    def __init__(self, parent, title="", width=400, height=300, modal=True):
        """
        Componente Modal personalizado
        
        Args:
            parent: widget pai
            title: título do modal
            width: largura do modal
            height: altura do modal
            modal: se True, bloqueia interação com janela pai
        """
        super().__init__(parent)
        
        self.parent = parent
        self.title_text = title
        self.modal = modal
        
        # Configurações da janela
        self.title(title)
        self.geometry(f"{width}x{height}")
        self.resizable(False, False)
        
        # Torna modal
        if modal:
            self.transient(parent)
            self.grab_set()
        
        # Centraliza na tela
        self.center_window()
        
        # Configurações
        self.corner_radius = 15
        self.border_width = 2
        self.border_color = ("gray70", "gray30")
        
        # Callbacks
        self.on_confirm_callback = None
        self.on_cancel_callback = None
        
        self.setup_ui()
        self.bind_events()
    
    def setup_ui(self):
        """Configura a interface do modal"""
        self.grid_rowconfigure(0, weight=0)  # Cabeçalho
        self.grid_rowconfigure(1, weight=1)  # Conteúdo
        self.grid_rowconfigure(2, weight=0)  # Rodapé
        self.grid_columnconfigure(0, weight=1)
        
        # Cabeçalho
        self.header_frame = ctk.CTkFrame(self, height=50)
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 0))
        self.header_frame.grid_columnconfigure(0, weight=1)
        self.header_frame.grid_columnconfigure(1, weight=0)
        
        self.title_label = ctk.CTkLabel(
            self.header_frame,
            text=self.title_text,
            font=("Arial", 18, "bold")
        )
        self.title_label.grid(row=0, column=0, padx=20, sticky="w")
        
        self.close_btn = ctk.CTkButton(
            self.header_frame,
            text="×",
            width=30,
            height=30,
            font=("Arial", 20),
            fg_color="transparent",
            hover_color=("gray80", "gray30"),
            command=self.cancel
        )
        self.close_btn.grid(row=0, column=1, padx=10)
        
        # Conteúdo
        self.content_frame = ctk.CTkFrame(self)
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)
        
        # Área de conteúdo (para ser preenchida pelo usuário)
        self.content_area = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.content_area.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.content_area.grid_rowconfigure(0, weight=1)
        self.content_area.grid_columnconfigure(0, weight=1)
        
        # Rodapé
        self.footer_frame = ctk.CTkFrame(self, height=60)
        self.footer_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.footer_frame.grid_columnconfigure(0, weight=1)
        self.footer_frame.grid_columnconfigure(1, weight=0)
        self.footer_frame.grid_columnconfigure(2, weight=0)
        
        # Botões padrão
        self.cancel_btn = ctk.CTkButton(
            self.footer_frame,
            text="Cancelar",
            width=100,
            height=35,
            font=("Arial", 12),
            command=self.cancel
        )
        self.cancel_btn.grid(row=0, column=1, padx=5)
        
        self.confirm_btn = ctk.CTkButton(
            self.footer_frame,
            text="Confirmar",
            width=100,
            height=35,
            font=("Arial", 12),
            command=self.confirm
        )
        self.confirm_btn.grid(row=0, column=2, padx=5)
    
    def bind_events(self):
        """Vincula eventos"""
        self.protocol("WM_DELETE_WINDOW", self.cancel)
        self.bind("<Escape>", lambda e: self.cancel())
    
    def center_window(self):
        """Centraliza a janela na tela"""
        self.update_idletasks()
        
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        window_width = self.winfo_width()
        window_height = self.winfo_height()
        
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        self.geometry(f"+{x}+{y}")
    
    def set_title(self, title):
        """Atualiza título"""
        self.title_text = title
        self.title(title)
        self.title_label.configure(text=title)
    
    def set_content(self, widget):
        """
        Define conteúdo do modal
        
        Args:
            widget: widget a ser colocado na área de conteúdo
        """
        # Remove conteúdo anterior
        for child in self.content_area.winfo_children():
            child.destroy()
        
        # Adiciona novo conteúdo
        widget.grid(row=0, column=0, sticky="nsew")
    
    def set_buttons(self, buttons):
        """
        Define botões personalizados
        
        Args:
            buttons: lista de dicionários com:
                - text: texto do botão
                - command: função a ser executada
                - style: "primary", "secondary", "danger" (opcional)
        """
        # Remove botões anteriores
        for child in self.footer_frame.winfo_children():
            child.destroy()
        
        # Adiciona novos botões
        for i, button in enumerate(buttons):
            style = button.get('style', 'secondary')
            
            colors = {
                'primary': ("#3a7ebf", "#1f538d"),
                'secondary': ("gray70", "gray30"),
                'danger': ("#e74c3c", "#c0392b"),
                'success': ("#2ecc71", "#27ae60")
            }
            
            fg_color = colors.get(style, ("gray70", "gray30"))
            
            btn = ctk.CTkButton(
                self.footer_frame,
                text=button['text'],
                command=button['command'],
                width=100,
                height=35,
                font=("Arial", 12),
                fg_color=fg_color
            )
            btn.grid(row=0, column=i, padx=5)
    
    def set_confirm_button(self, text="Confirmar", style="primary"):
        """Configura botão de confirmação"""
        colors = {
            'primary': ("#3a7ebf", "#1f538d"),
            'secondary': ("gray70", "gray30"),
            'danger': ("#e74c3c", "#c0392b"),
            'success': ("#2ecc71", "#27ae60")
        }
        
        fg_color = colors.get(style, ("#3a7ebf", "#1f538d"))
        
        self.confirm_btn.configure(text=text, fg_color=fg_color)
    
    def set_cancel_button(self, text="Cancelar", style="secondary"):
        """Configura botão de cancelamento"""
        colors = {
            'primary': ("#3a7ebf", "#1f538d"),
            'secondary': ("gray70", "gray30"),
            'danger': ("#e74c3c", "#c0392b"),
            'success': ("#2ecc71", "#27ae60")
        }
        
        fg_color = colors.get(style, ("gray70", "gray30"))
        
        self.cancel_btn.configure(text=text, fg_color=fg_color)
    
    def on_confirm(self, callback):
        """Define callback para confirmação"""
        self.on_confirm_callback = callback
    
    def on_cancel(self, callback):
        """Define callback para cancelamento"""
        self.on_cancel_callback = callback
    
    def confirm(self):
        """Ação de confirmação"""
        if self.on_confirm_callback:
            self.on_confirm_callback()
        
        self.destroy()
    
    def cancel(self):
        """Ação de cancelamento"""
        if self.on_cancel_callback:
            self.on_cancel_callback()
        
        self.destroy()
    
    def show(self):
        """Mostra o modal"""
        self.deiconify()
        self.wait_window()
    
    def set_style(self, corner_radius=None, border_width=None, border_color=None, bg_color=None):
        """Aplica estilo personalizado"""
        if corner_radius is not None:
            self.corner_radius = corner_radius
            self.configure(corner_radius=corner_radius)
            self.header_frame.configure(corner_radius=corner_radius)
            self.content_frame.configure(corner_radius=corner_radius)
            self.footer_frame.configure(corner_radius=corner_radius)
        
        if border_width is not None:
            self.border_width = border_width
            self.configure(border_width=border_width)
        
        if border_color is not None:
            self.border_color = border_color
            self.configure(border_color=border_color)
        
        if bg_color is not None:
            self.configure(fg_color=bg_color)
    
    def add_content_widget(self, widget_class, **kwargs):
        """
        Adiciona widget à área de conteúdo
        
        Args:
            widget_class: classe do widget (CTkLabel, CTkEntry, etc.)
            **kwargs: argumentos para o widget
        
        Returns:
            widget criado
        """
        widget = widget_class(self.content_area, **kwargs)
        widget.grid(row=len(self.content_area.winfo_children()), column=0, 
                   sticky="ew", padx=10, pady=5)
        return widget
    
    def get_result(self):
        """
        Método para ser sobrescrito por modais específicos
        
        Returns:
            resultado do modal
        """
        return None
