import customtkinter as ctk
import tkinter as tk
from PIL import Image, ImageTk
import os

class Card(ctk.CTkFrame):
    def __init__(self, parent, title="", subtitle="", content="", 
                 image_path=None, actions=None, width=300, height=200):
        """
        Componente Card personalizado
        
        Args:
            parent: widget pai
            title: título do card
            subtitle: subtítulo
            content: conteúdo/texto principal
            image_path: caminho para imagem (opcional)
            actions: lista de ações/botões
            width: largura do card
            height: altura do card
        """
        super().__init__(parent, width=width, height=height)
        
        self.parent = parent
        self.title = title
        self.subtitle = subtitle
        self.content = content
        self.image_path = image_path
        self.actions = actions or []
        
        # Configurações
        self.corner_radius = 15
        self.border_width = 1
        self.border_color = ("gray70", "gray30")
        self.bg_color = None  # Usa tema padrão
        
        # Estado
        self.is_selected = False
        self.is_hovered = False
        
        self.setup_ui()
        self.bind_events()
    
    def setup_ui(self):
        """Configura a interface do card"""
        self.grid_propagate(False)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Frame interno para padding
        self.inner_frame = ctk.CTkFrame(
            self, 
            fg_color="transparent",
            corner_radius=self.corner_radius
        )
        self.inner_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.inner_frame.grid_rowconfigure(0, weight=0)  # Cabeçalho
        self.inner_frame.grid_rowconfigure(1, weight=1)  # Conteúdo
        self.inner_frame.grid_rowconfigure(2, weight=0)  # Ações
        self.inner_frame.grid_columnconfigure(0, weight=1)
        
        # Cabeçalho
        self.header_frame = ctk.CTkFrame(
            self.inner_frame, 
            fg_color="transparent",
            height=40
        )
        self.header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        self.header_frame.grid_columnconfigure(0, weight=1)
        self.header_frame.grid_columnconfigure(1, weight=0)
        
        # Imagem no cabeçalho (se houver)
        self.image_label = None
        if self.image_path and os.path.exists(self.image_path):
            try:
                image = Image.open(self.image_path)
                image = image.resize((30, 30), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                
                self.image_label = ctk.CTkLabel(
                    self.header_frame,
                    image=photo,
                    text="",
                    width=30,
                    height=30
                )
                self.image_label.image = photo  # Mantém referência
                self.image_label.grid(row=0, column=0, padx=(0, 10), sticky="w")
                
            except Exception as e:
                print(f"Erro ao carregar imagem do card: {e}")
        
        # Título e subtítulo
        title_col = 1 if self.image_label else 0
        
        if self.title:
            self.title_label = ctk.CTkLabel(
                self.header_frame,
                text=self.title,
                font=("Arial", 16, "bold"),
                anchor="w"
            )
            self.title_label.grid(row=0, column=title_col, sticky="w")
        
        if self.subtitle:
            self.subtitle_label = ctk.CTkLabel(
                self.header_frame,
                text=self.subtitle,
                font=("Arial", 12),
                text_color=("gray50", "gray60"),
                anchor="w"
            )
            subtitle_row = 1 if self.title else 0
            self.subtitle_label.grid(
                row=subtitle_row, 
                column=title_col, 
                sticky="w", 
                pady=(2, 0)
            )
        
        # Conteúdo
        self.content_frame = ctk.CTkFrame(
            self.inner_frame,
            fg_color="transparent"
        )
        self.content_frame.grid(row=1, column=0, sticky="nsew", pady=5)
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)
        
        if self.content:
            self.content_label = ctk.CTkLabel(
                self.content_frame,
                text=self.content,
                font=("Arial", 12),
                wraplength=self.winfo_width() - 40,
                justify="left",
                anchor="nw"
            )
            self.content_label.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Ações (botões)
        if self.actions:
            self.actions_frame = ctk.CTkFrame(
                self.inner_frame,
                fg_color="transparent",
                height=40
            )
            self.actions_frame.grid(row=2, column=0, sticky="ew", pady=(5, 0))
            
            for i, action in enumerate(self.actions):
                btn = ctk.CTkButton(
                    self.actions_frame,
                    text=action.get('label', f"Ação {i+1}"),
                    command=action.get('command'),
                    width=80,
                    height=30,
                    font=("Arial", 11)
                )
                btn.grid(row=0, column=i, padx=(0, 5) if i < len(self.actions)-1 else (0, 0))
    
    def bind_events(self):
        """Vincula eventos de mouse"""
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
        
        # Propaga eventos para frames filhos
        for child in self.winfo_children():
            child.bind("<Enter>", self.on_enter)
            child.bind("<Leave>", self.on_leave)
            child.bind("<Button-1>", self.on_click)
    
    def on_enter(self, event):
        """Evento quando mouse entra no card"""
        self.is_hovered = True
        self.configure(border_color=("gray60", "gray40"))
        
        # Efeito de elevação
        self.configure(border_width=2)
    
    def on_leave(self, event):
        """Evento quando mouse sai do card"""
        self.is_hovered = False
        if not self.is_selected:
            self.configure(border_color=self.border_color)
            self.configure(border_width=self.border_width)
    
    def on_click(self, event):
        """Evento de clique no card"""
        self.select()
        
        # Chama callback de clique se existir
        if hasattr(self, 'click_callback'):
            self.click_callback(self)
    
    def select(self):
        """Seleciona o card"""
        self.is_selected = True
        self.configure(border_color=("blue", "lightblue"))
        self.configure(border_width=2)
    
    def deselect(self):
        """Desseleciona o card"""
        self.is_selected = False
        self.configure(border_color=self.border_color)
        self.configure(border_width=self.border_width)
        
        if self.is_hovered:
            self.configure(border_color=("gray60", "gray40"))
    
    def set_title(self, title):
        """Atualiza título"""
        self.title = title
        if hasattr(self, 'title_label'):
            self.title_label.configure(text=title)
    
    def set_subtitle(self, subtitle):
        """Atualiza subtítulo"""
        self.subtitle = subtitle
        if hasattr(self, 'subtitle_label'):
            self.subtitle_label.configure(text=subtitle)
    
    def set_content(self, content):
        """Atualiza conteúdo"""
        self.content = content
        if hasattr(self, 'content_label'):
            self.content_label.configure(text=content)
    
    def set_image(self, image_path):
        """Atualiza imagem"""
        self.image_path = image_path
        
        if hasattr(self, 'image_label') and self.image_label:
            self.image_label.destroy()
            self.image_label = None
        
        if image_path and os.path.exists(image_path):
            try:
                image = Image.open(image_path)
                image = image.resize((30, 30), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                
                self.image_label = ctk.CTkLabel(
                    self.header_frame,
                    image=photo,
                    text="",
                    width=30,
                    height=30
                )
                self.image_label.image = photo
                self.image_label.grid(row=0, column=0, padx=(0, 10), sticky="w")
                
                # Reorganiza título/subtítulo
                if hasattr(self, 'title_label'):
                    self.title_label.grid(row=0, column=1, sticky="w")
                if hasattr(self, 'subtitle_label'):
                    subtitle_row = 1 if hasattr(self, 'title_label') else 0
                    self.subtitle_label.grid(row=subtitle_row, column=1, sticky="w", pady=(2, 0))
                    
            except Exception as e:
                print(f"Erro ao atualizar imagem do card: {e}")
    
    def add_action(self, label, command):
        """Adiciona uma ação/botão ao card"""
        if not hasattr(self, 'actions_frame'):
            self.actions_frame = ctk.CTkFrame(
                self.inner_frame,
                fg_color="transparent",
                height=40
            )
            self.actions_frame.grid(row=2, column=0, sticky="ew", pady=(5, 0))
        
        btn = ctk.CTkButton(
            self.actions_frame,
            text=label,
            command=command,
            width=80,
            height=30,
            font=("Arial", 11)
        )
        
        # Conta botões existentes
        existing_buttons = self.actions_frame.winfo_children()
        column = len(existing_buttons)
        
        btn.grid(row=0, column=column, padx=(0, 5) if column < len(self.actions) else (0, 0))
        
        self.actions.append({"label": label, "command": command})
    
    def set_click_callback(self, callback):
        """Define callback para clique no card"""
        self.click_callback = callback
    
    def get_data(self):
        """Retorna dados do card"""
        return {
            "title": self.title,
            "subtitle": self.subtitle,
            "content": self.content,
            "image_path": self.image_path,
            "actions": self.actions,
            "is_selected": self.is_selected,
            "is_hovered": self.is_hovered
        }
    
    def set_style(self, corner_radius=None, border_width=None, border_color=None, bg_color=None):
        """Aplica estilo personalizado"""
        if corner_radius is not None:
            self.corner_radius = corner_radius
            self.configure(corner_radius=corner_radius)
            self.inner_frame.configure(corner_radius=corner_radius)
        
        if border_width is not None:
            self.border_width = border_width
            self.configure(border_width=border_width)
        
        if border_color is not None:
            self.border_color = border_color
            if not self.is_selected and not self.is_hovered:
                self.configure(border_color=border_color)
        
        if bg_color is not None:
            self.bg_color = bg_color
            self.configure(fg_color=bg_color)
