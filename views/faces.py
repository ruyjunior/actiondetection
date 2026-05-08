import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import os
from datetime import datetime
from components.card import Card
from components.modal import Modal
from services.face_service import FaceService

class FacesView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        
        self.parent = parent
        self.controller = controller
        
        # Serviços
        self.face_service = FaceService()
        
        # Estado
        self.current_image = None
        self.selected_person_id = None
        self.filter_text = ""
        
        self.setup_ui()
        self.load_faces()
    
    def setup_ui(self):
        """Configura a interface de gerenciamento de faces"""
        # Configurar grid principal
        self.grid_rowconfigure(0, weight=0)  # Header
        self.grid_rowconfigure(1, weight=0)  # Filtros
        self.grid_rowconfigure(2, weight=1)  # Lista
        self.grid_rowconfigure(3, weight=0)  # Ações
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        header_frame = ctk.CTkFrame(self, height=60)
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Gerenciamento de Faces",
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
        
        # Filtros e busca
        filter_frame = ctk.CTkFrame(self, height=50)
        filter_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        filter_frame.grid_columnconfigure(0, weight=1)
        filter_frame.grid_columnconfigure(1, weight=0)
        filter_frame.grid_columnconfigure(2, weight=0)
        
        # Campo de busca
        self.search_entry = ctk.CTkEntry(
            filter_frame,
            placeholder_text="Buscar por nome ou matrícula...",
            height=35,
            font=("Arial", 12)
        )
        self.search_entry.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.search_entry.bind("<KeyRelease>", self.on_search_changed)
        
        # Botão buscar
        ctk.CTkButton(
            filter_frame,
            text="🔍 Buscar",
            command=self.search_faces,
            width=100,
            height=35,
            font=("Arial", 12)
        ).grid(row=0, column=1, padx=5, pady=10)
        
        # Botão novo
        ctk.CTkButton(
            filter_frame,
            text="➕ Novo",
            command=self.open_new_face_modal,
            width=100,
            height=35,
            font=("Arial", 12)
        ).grid(row=0, column=2, padx=(5, 10), pady=10)
        
        # Lista de faces
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.list_frame.grid_rowconfigure(0, weight=1)
        self.list_frame.grid_columnconfigure(0, weight=1)
        
        # Canvas com scrollbar
        self.canvas = tk.Canvas(
            self.list_frame,
            bg="#2b2b2b",
            highlightthickness=0
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        
        scrollbar = tk.Scrollbar(self.list_frame, command=self.canvas.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.inner_frame = ctk.CTkFrame(self.canvas, fg_color="transparent")
        self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        
        # Ações em lote
        actions_frame = ctk.CTkFrame(self, height=60)
        actions_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=(0, 10))
        
        ctk.CTkButton(
            actions_frame,
            text="🔄 Atualizar",
            command=self.refresh_faces,
            width=120,
            height=35,
            font=("Arial", 12)
        ).pack(side="left", padx=20, pady=10)
        
        ctk.CTkButton(
            actions_frame,
            text="📤 Exportar",
            command=self.export_faces,
            width=120,
            height=35,
            font=("Arial", 12)
        ).pack(side="left", padx=5, pady=10)
        
        ctk.CTkButton(
            actions_frame,
            text="🗑️ Excluir Selecionados",
            command=self.delete_selected,
            width=150,
            height=35,
            font=("Arial", 12),
            fg_color=("red", "darkred")
        ).pack(side="right", padx=20, pady=10)
    
    def load_faces(self):
        """Carrega e exibe todas as faces"""
        # Limpa lista anterior
        for widget in self.inner_frame.winfo_children():
            widget.destroy()
        
        # Busca faces
        profiles = self.face_service.get_all_faces()
        
        # Aplica filtro se houver
        if self.filter_text:
            search_term = self.filter_text.lower()
            profiles = [
                p for p in profiles 
                if (search_term in p.get('name', '').lower() or 
                    search_term in p.get('registration', '').lower() or
                    search_term in p.get('department', '').lower())
            ]
        
        # Cria cards para cada face
        row = 0
        for profile in profiles:
            # Caminho da imagem
            image_path = None
            if 'face_image' in profile:
                face_path = f"data/faces/{profile['face_image']}"
                if os.path.exists(face_path):
                    image_path = face_path
            
            # Formata data
            created_at = profile.get('created_at', '')
            if created_at:
                try:
                    dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                    date_str = dt.strftime("%d/%m/%Y %H:%M")
                except:
                    date_str = created_at
            else:
                date_str = "Data não disponível"
            
            # Cria card
            card = Card(
                self.inner_frame,
                title=profile.get('name', 'Sem nome'),
                subtitle=f"Matrícula: {profile.get('registration', 'N/A')} • Depto: {profile.get('department', 'N/A')}",
                content=f"Cadastrado em: {date_str}",
                image_path=image_path,
                actions=[
                    {
                        "label": "👁️ Ver",
                        "command": lambda p=profile: self.view_face(p)
                    },
                    {
                        "label": "✏️ Editar",
                        "command": lambda p=profile: self.edit_face(p)
                    }
                ],
                width=350,
                height=120
            )
            
            # Marca como selecionável
            card.set_click_callback(lambda c=card, pid=profile.get('id'): self.select_face(c, pid))
            
            # Posiciona na grade (3 colunas)
            col = row % 3
            card_row = row // 3
            
            card.grid(row=card_row, column=col, padx=10, pady=10, sticky="nsew")
            
            row += 1
        
        # Atualiza canvas
        self.inner_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
        # Ajusta largura do canvas
        canvas_width = min(self.inner_frame.winfo_reqwidth(), 1200)
        self.canvas.configure(width=canvas_width)
        
        # Atualiza contador
        self.update_count(len(profiles))
    
    def update_count(self, count):
        """Atualiza contador de faces"""
        if hasattr(self, 'count_label'):
            self.count_label.destroy()
        
        self.count_label = ctk.CTkLabel(
            self.list_frame,
            text=f"Total: {count} faces",
            font=("Arial", 12),
            text_color=("gray50", "gray60")
        )
        self.count_label.grid(row=1, column=0, pady=(0, 10))
    
    def select_face(self, card, person_id):
        """Seleciona/desseleciona uma face"""
        if self.selected_person_id == person_id:
            card.deselect()
            self.selected_person_id = None
        else:
            # Desseleciona anterior
            for widget in self.inner_frame.winfo_children():
                if isinstance(widget, Card) and widget.is_selected:
                    widget.deselect()
            
            card.select()
            self.selected_person_id = person_id
    
    def on_search_changed(self, event):
        """Evento de mudança no campo de busca"""
        self.filter_text = self.search_entry.get().strip()
        self.load_faces()
    
    def search_faces(self):
        """Busca faces"""
        self.filter_text = self.search_entry.get().strip()
        self.load_faces()
    
    def refresh_faces(self):
        """Atualiza lista de faces"""
        self.filter_text = ""
        self.search_entry.delete(0, tk.END)
        self.selected_person_id = None
        self.load_faces()
        messagebox.showinfo("Sucesso", "Lista de faces atualizada!")
    
    def open_new_face_modal(self):
        """Abre modal para cadastrar nova face"""
        modal = NewFaceModal(self.parent, self.face_service)
        modal.on_confirm(lambda: self.refresh_faces())
        modal.show()
    
    def view_face(self, profile):
        """Visualiza detalhes de uma face"""
        modal = ViewFaceModal(self.parent, profile, self.face_service)
        modal.show()
    
    def edit_face(self, profile):
        """Edita uma face"""
        modal = EditFaceModal(self.parent, profile, self.face_service)
        modal.on_confirm(lambda: self.refresh_faces())
        modal.show()
    
    def delete_selected(self):
        """Exclui face selecionada"""
        if not self.selected_person_id:
            messagebox.showwarning("Aviso", "Selecione uma face para excluir.")
            return
        
        # Confirmação
        if not messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir esta face?"):
            return
        
        # Exclui
        result = self.face_service.delete_face(self.selected_person_id)
        
        if result['success']:
            messagebox.showinfo("Sucesso", result['message'])
            self.refresh_faces()
        else:
            messagebox.showerror("Erro", result['message'])
    
    def export_faces(self):
        """Exporta faces para arquivo"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filepath:
            profiles = self.face_service.get_all_faces()
            
            export_data = {
                "export_date": datetime.now().isoformat(),
                "total_faces": len(profiles),
                "faces": profiles
            }
            
            try:
                import json
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, ensure_ascii=False, indent=2)
                
                messagebox.showinfo("Sucesso", f"Faces exportadas com sucesso: {len(profiles)} registros")
                
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao exportar: {str(e)}")


# Modal para nova face
class NewFaceModal(Modal):
    def __init__(self, parent, face_service):
        super().__init__(parent, "Cadastrar Nova Face", 500, 600)
        
        self.face_service = face_service
        self.current_image = None
        
        self.setup_content()
    
    def setup_content(self):
        """Configura conteúdo do modal"""
        # Nome
        ctk.CTkLabel(
            self.content_area,
            text="Nome Completo:",
            font=("Arial", 12, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.name_entry = ctk.CTkEntry(
            self.content_area,
            placeholder_text="Digite o nome completo",
            width=400,
            height=35
        )
        self.name_entry.grid(row=1, column=0, pady=(0, 15), sticky="ew")
        
        # Matrícula
        ctk.CTkLabel(
            self.content_area,
            text="Matrícula (opcional):",
            font=("Arial", 12)
        ).grid(row=2, column=0, sticky="w", pady=(0, 5))
        
        self.registration_entry = ctk.CTkEntry(
            self.content_area,
            placeholder_text="Digite a matrícula",
            width=400,
            height=35
        )
        self.registration_entry.grid(row=3, column=0, pady=(0, 15), sticky="ew")
        
        # Departamento
        ctk.CTkLabel(
            self.content_area,
            text="Departamento (opcional):",
            font=("Arial", 12)
        ).grid(row=4, column=0, sticky="w", pady=(0, 5))
        
        self.department_entry = ctk.CTkEntry(
            self.content_area,
            placeholder_text="Digite o departamento",
            width=400,
            height=35
        )
        self.department_entry.grid(row=5, column=0, pady=(0, 15), sticky="ew")
        
        # Imagem
        ctk.CTkLabel(
            self.content_area,
            text="Imagem do Rosto:",
            font=("Arial", 12, "bold")
        ).grid(row=6, column=0, sticky="w", pady=(0, 5))
        
        self.image_frame = ctk.CTkFrame(self.content_area, width=200, height=200)
        self.image_frame.grid(row=7, column=0, pady=(0, 10))
        
        self.image_label = ctk.CTkLabel(
            self.image_frame,
            text="Nenhuma imagem\nselecionada",
            font=("Arial", 11),
            width=200,
            height=200
        )
        self.image_label.pack(padx=10, pady=10)
        
        # Botões de imagem
        image_buttons_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        image_buttons_frame.grid(row=8, column=0, pady=(0, 20))
        
        ctk.CTkButton(
            image_buttons_frame,
            text="📁 Carregar Imagem",
            command=self.load_image,
            width=150,
            height=35
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            image_buttons_frame,
            text="📷 Usar Webcam",
            command=self.use_webcam,
            width=150,
            height=35
        ).pack(side="left", padx=5)
        
        # Configura botões do modal
        self.set_confirm_button("Cadastrar", "success")
        self.set_cancel_button("Cancelar", "secondary")
    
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
                # Carrega imagem
                import cv2
                self.current_image = cv2.imread(filepath)
                
                # Exibe preview
                self.show_image_preview(filepath)
                
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao carregar imagem: {str(e)}")
    
    def use_webcam(self):
        """Captura imagem da webcam"""
        modal = WebcamCaptureModal(self, self.face_service)
        modal.on_confirm(lambda img: self.set_captured_image(img))
        modal.show()
    
    def set_captured_image(self, image):
        """Define imagem capturada da webcam"""
        self.current_image = image
        
        # Salva temporariamente para preview
        import tempfile
        temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
        import cv2
        cv2.imwrite(temp_file.name, image)
        
        self.show_image_preview(temp_file.name)
    
    def show_image_preview(self, image_path):
        """Exibe preview da imagem"""
        try:
            from PIL import Image, ImageTk
            image = Image.open(image_path)
            image = image.resize((180, 180), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            
            self.image_label.configure(image=photo, text="")
            self.image_label.image = photo
        
        except Exception as e:
            print(f"Erro ao carregar imagem: {e}")
            self.image_label.configure(text="Erro ao\ncarregar imagem")
        
        finally:
            from PIL import Image, ImageTk
            image = Image.open(image_path)
            image = image.resize((180, 180), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            
            self.image_label.configure(image=photo, text="")
            self.image_label.image = photo
    
    def confirm(self):
        """Valida e cadastra nova face"""
        # Valida dados
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Erro", "O nome é obrigatório.")
            return
        
        if self.current_image is None:
            messagebox.showerror("Erro", "Selecione uma imagem do rosto.")
            return
        
        # Prepara dados
        person_data = {
            "name": name,
            "registration": self.registration_entry.get().strip() or None,
            "department": self.department_entry.get().strip() or None
        }
        
        # Cadastra face
        result = self.face_service.register_face(person_data, self.current_image)
        
        if result['success']:
            messagebox.showinfo("Sucesso", result['message'])
            super().confirm()
        else:
            messagebox.showerror("Erro", result['message'])


# Modal para visualizar face
class ViewFaceModal(Modal):
    def __init__(self, parent, profile, face_service):
        super().__init__(parent, f"Visualizar: {profile.get('name', '')}", 500, 500)
        
        self.profile = profile
        self.face_service = face_service
        
        self.setup_content()
        self.set_buttons([
            {
                "text": "Fechar",
                "command": self.cancel,
                "style": "secondary"
            }
        ])
    
    def setup_content(self):
        """Configura conteúdo do modal"""
        row = 0
        
        # Imagem
        if 'face_image' in self.profile:
            face_path = f"data/faces/{self.profile['face_image']}"
            if os.path.exists(face_path):
                try:
                    from PIL import Image, ImageTk
                    image = Image.open(face_path)
                    image = image.resize((200, 200), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(image)
                    
                    image_label = ctk.CTkLabel(
                        self.content_area,
                        image=photo,
                        text="",
                        width=200,
                        height=200
                    )
                    image_label.image = photo
                    image_label.grid(row=row, column=0, pady=20)
                    row += 1
                    
                except Exception as e:
                    print(f"Erro ao carregar imagem: {e}")
        
        # Informações
        info_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        info_frame.grid(row=row, column=0, sticky="ew", pady=10)
        row += 1
        
        # Nome
        ctk.CTkLabel(
            info_frame,
            text="Nome:",
            font=("Arial", 12, "bold")
        ).grid(row=0, column=0, sticky="w", pady=5)
        
        ctk.CTkLabel(
            info_frame,
            text=self.profile.get('name', 'N/A'),
            font=("Arial", 14)
        ).grid(row=0, column=1, sticky="w", padx=10, pady=5)
        
        # Matrícula
        ctk.CTkLabel(
            info_frame,
            text="Matrícula:",
            font=("Arial", 12, "bold")
        ).grid(row=1, column=0, sticky="w", pady=5)
        
        ctk.CTkLabel(
            info_frame,
            text=self.profile.get('registration', 'N/A'),
            font=("Arial", 14)
        ).grid(row=1, column=1, sticky="w", padx=10, pady=5)
        
        # Departamento
        ctk.CTkLabel(
            info_frame,
            text="Departamento:",
            font=("Arial", 12, "bold")
        ).grid(row=2, column=0, sticky="w", pady=5)
        
        ctk.CTkLabel(
            info_frame,
            text=self.profile.get('department', 'N/A'),
            font=("Arial", 14)
        ).grid(row=2, column=1, sticky="w", padx=10, pady=5)
        
        # Data de cadastro
        created_at = self.profile.get('created_at', '')
        if created_at:
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                date_str = dt.strftime("%d/%m/%Y %H:%M:%S")
            except:
                date_str = created_at
        else:
            date_str = "N/A"
        
        ctk.CTkLabel(
            info_frame,
            text="Cadastrado em:",
            font=("Arial", 12, "bold")
        ).grid(row=3, column=0, sticky="w", pady=5)
        
        ctk.CTkLabel(
            info_frame,
            text=date_str,
            font=("Arial", 14)
        ).grid(row=3, column=1, sticky="w", padx=10, pady=5)


# Modal para editar face
class EditFaceModal(Modal):
    def __init__(self, parent, profile, face_service):
        super().__init__(parent, f"Editar: {profile.get('name', '')}", 500, 600)
        
        self.profile = profile
        self.face_service = face_service
        self.current_image = None
        self.original_image_path = None
        
        if 'face_image' in profile:
            self.original_image_path = f"data/faces/{profile['face_image']}"
        
        self.setup_content()
    
    def setup_content(self):
        """Configura conteúdo do modal"""
        # Nome
        ctk.CTkLabel(
            self.content_area,
            text="Nome Completo:",
            font=("Arial", 12, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.name_entry = ctk.CTkEntry(
            self.content_area,
            width=400,
            height=35
        )
        self.name_entry.grid(row=1, column=0, pady=(0, 15), sticky="ew")
        self.name_entry.insert(0, self.profile.get('name', ''))
        
        # Matrícula
        ctk.CTkLabel(
            self.content_area,
            text="Matrícula:",
            font=("Arial", 12)
        ).grid(row=2, column=0, sticky="w", pady=(0, 5))
        
        self.registration_entry = ctk.CTkEntry(
            self.content_area,
            width=400,
            height=35
        )
        self.registration_entry.grid(row=3, column=0, pady=(0, 15), sticky="ew")
        self.registration_entry.insert(0, self.profile.get('registration', ''))
        
        # Departamento
        ctk.CTkLabel(
            self.content_area,
            text="Departamento:",
            font=("Arial", 12)
        ).grid(row=4, column=0, sticky="w", pady=(0, 5))
        
        self.department_entry = ctk.CTkEntry(
            self.content_area,
            width=400,
            height=35
        )
        self.department_entry.grid(row=5, column=0, pady=(0, 15), sticky="ew")
        self.department_entry.insert(0, self.profile.get('department', ''))
        
        # Imagem atual
        ctk.CTkLabel(
            self.content_area,
            text="Imagem Atual:",
            font=("Arial", 12, "bold")
        ).grid(row=6, column=0, sticky="w", pady=(0, 5))
        
        self.current_image_frame = ctk.CTkFrame(self.content_area, width=150, height=150)
        self.current_image_frame.grid(row=7, column=0, pady=(0, 10))
        
        self.current_image_label = ctk.CTkLabel(
            self.current_image_frame,
            text="Carregando...",
            width=150,
            height=150
        )
        self.current_image_label.pack(padx=10, pady=10)
        
        # Carrega imagem atual
        if self.original_image_path and os.path.exists(self.original_image_path):
            self.load_current_image(self.original_image_path)
        
        # Nova imagem
        ctk.CTkLabel(
            self.content_area,
            text="Nova Imagem (opcional):",
            font=("Arial", 12)
        ).grid(row=8, column=0, sticky="w", pady=(0, 5))
        
        self.new_image_frame = ctk.CTkFrame(self.content_area, width=150, height=150)
        self.new_image_frame.grid(row=9, column=0, pady=(0, 10))
        
        self.new_image_label = ctk.CTkLabel(
            self.new_image_frame,
            text="Nenhuma nova\nimagem selecionada",
            font=("Arial", 11),
            width=150,
            height=150
        )
        self.new_image_label.pack(padx=10, pady=10)
        
        # Botões de imagem
        image_buttons_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        image_buttons_frame.grid(row=10, column=0, pady=(0, 20))
        
        ctk.CTkButton(
            image_buttons_frame,
            text="📁 Carregar Nova Imagem",
            command=self.load_new_image,
            width=180,
            height=35
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            image_buttons_frame,
            text="📷 Usar Webcam",
            command=self.use_webcam,
            width=150,
            height=35
        ).pack(side="left", padx=5)
        
        # Configura botões do modal
        self.set_confirm_button("Salvar Alterações", "success")
        self.set_cancel_button("Cancelar", "secondary")
    
    def load_current_image(self, image_path):
        """Carrega imagem atual"""
        try:
            from PIL import Image, ImageTk
            image = Image.open(image_path)
            image = image.resize((130, 130), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            
            self.current_image_label.configure(image=photo, text="")
            self.current_image_label.image = photo
            
        except Exception as e:
            print(f"Erro ao carregar imagem atual: {e}")
            self.current_image_label.configure(text="Erro ao\ncarregar imagem")
    
    def load_new_image(self):
        """Carrega nova imagem do arquivo"""
        filepath = filedialog.askopenfilename(
            filetypes=[
                ("Imagens", "*.jpg *.jpeg *.png *.bmp"),
                ("Todos os arquivos", "*.*")
            ]
        )
        
        if filepath:
            try:
                import cv2
                self.current_image = cv2.imread(filepath)
                self.show_new_image_preview(filepath)
                
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao carregar imagem: {str(e)}")
    
    def use_webcam(self):
        """Captura nova imagem da webcam"""
        modal = WebcamCaptureModal(self, self.face_service)
        modal.on_confirm(lambda img: self.set_captured_image(img))
        modal.show()
    
    def set_captured_image(self, image):
        """Define imagem capturada da webcam"""
        self.current_image = image
        
        import tempfile
        temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
        import cv2
        cv2.imwrite(temp_file.name, image)
        
        self.show_new_image_preview(temp_file.name)
    
    def show_new_image_preview(self, image_path):
        """Exibe preview da nova imagem"""
        try:
            from PIL import Image, ImageTk
            image = Image.open(image_path)
            image = image.resize((130, 130), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            
            self.new_image_label.configure(image=photo, text="")
            self.new_image_label.image = photo
            
        except Exception as e:
            print(f"Erro ao exibir preview: {e}")
    
    def confirm(self):
        """Salva alterações"""
        # Valida dados
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Erro", "O nome é obrigatório.")
            return
        
        # Prepara dados
        person_data = {
            "name": name,
            "registration": self.registration_entry.get().strip() or None,
            "department": self.department_entry.get().strip() or None
        }
        
        # Atualiza face
        result = self.face_service.update_face(
            self.profile['id'],
            person_data,
            self.current_image
        )
        
        if result['success']:
            messagebox.showinfo("Sucesso", result['message'])
            super().confirm()
        else:
            messagebox.showerror("Erro", result['message'])


# Modal para captura da webcam
class WebcamCaptureModal(Modal):
    def __init__(self, parent, face_service):
        super().__init__(parent, "Capturar da Webcam", 500, 400)
        
        self.face_service = face_service
        self.captured_image = None
        self.video_capture = None
        self.is_capturing = False
        
        self.setup_content()
        
        # Inicia webcam
        self.start_webcam()
    
    def setup_content(self):
        """Configura conteúdo do modal"""
        # Frame da webcam
        self.webcam_frame = ctk.CTkFrame(self.content_area, width=400, height=300)
        self.webcam_frame.grid(row=0, column=0, pady=10)
        
        self.webcam_label = ctk.CTkLabel(
            self.webcam_frame,
            text="Inicializando webcam...",
            width=400,
            height=300
        )
        self.webcam_label.pack(padx=10, pady=10)
        
        # Botões
        buttons_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        buttons_frame.grid(row=1, column=0, pady=10)
        
        ctk.CTkButton(
            buttons_frame,
            text="📸 Capturar",
            command=self.capture_image,
            width=120,
            height=35
        ).pack(side="left", padx=5)
        
        # Configura botões do modal
        self.set_confirm_button("Usar Esta Imagem", "success")
        self.set_cancel_button("Cancelar", "secondary")
        self.confirm_btn.configure(state="disabled")  # Desabilita até capturar
    
    def start_webcam(self):
        """Inicia a webcam"""
        try:
            import cv2
            self.video_capture = cv2.VideoCapture(0)
            self.is_capturing = True
            self.update_webcam()
            
        except Exception as e:
            print(f"Erro ao iniciar webcam: {e}")
            self.webcam_label.configure(text="Erro ao iniciar webcam")
    
    def update_webcam(self):
        """Atualiza frame da webcam"""
        if self.is_capturing and self.video_capture and self.video_capture.isOpened():
            ret, frame = self.video_capture.read()
            
            if ret:
                # Converte para display
                import cv2
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                from PIL import Image, ImageTk
                image = Image.fromarray(rgb_frame)
                image = image.resize((380, 280), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                
                self.webcam_label.configure(image=photo, text="")
                self.webcam_label.image = photo
            
            # Agenda próximo frame
            if self.is_capturing:
                self.after(10, self.update_webcam)
    
    def capture_image(self):
        """Captura imagem atual da webcam"""
        if self.video_capture and self.video_capture.isOpened():
            ret, frame = self.video_capture.read()
            
            if ret:
                self.captured_image = frame.copy()
                self.confirm_btn.configure(state="normal")
                
                # Mostra mensagem
                self.webcam_label.configure(
                    text="Imagem capturada!\nClique em 'Usar Esta Imagem'",
                    font=("Arial", 14, "bold")
                )
    
    def confirm(self):
        """Retorna imagem capturada"""
        if self.captured_image is not None:
            if hasattr(self, 'on_confirm_callback') and self.on_confirm_callback:
                self.on_confirm_callback(self.captured_image)
        
        self.stop_webcam()
        super().confirm()
    
    def cancel(self):
        """Cancela e para webcam"""
        self.stop_webcam()
        super().cancel()
    
    def stop_webcam(self):
        """Para a webcam"""
        self.is_capturing = False
        if self.video_capture:
            self.video_capture.release()
