import json
import os
import hashlib
from datetime import datetime

class LoginService:
    def __init__(self):
        self.data_dir = "data"
        self.users_dir = os.path.join(self.data_dir, "users")
        
        # Criar diretório se não existir
        os.makedirs(self.users_dir, exist_ok=True)
        
        # Criar admin padrão se não existir
        self._create_default_admin()
    
    def _create_default_admin(self):
        """Cria usuário admin padrão se não existir"""
        admin_file = os.path.join(self.users_dir, "admin.json")
        
        if not os.path.exists(admin_file):
            admin_data = {
                "username": "admin",
                "password": self._hash_password("admin123"),
                "name": "Administrador",
                "email": "admin@example.com",
                "role": "admin",
                "created_at": datetime.now().isoformat(),
                "last_login": None,
                "active": True
            }
            
            with open(admin_file, 'w', encoding='utf-8') as f:
                json.dump(admin_data, f, ensure_ascii=False, indent=2)
    
    def _hash_password(self, password):
        """Cria hash da senha"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate(self, username, password):
        """
        Autentica um usuário
        
        Args:
            username: nome de usuário
            password: senha
        
        Returns:
            dict: resultado da autenticação
        """
        user_file = os.path.join(self.users_dir, f"{username}.json")
        
        if not os.path.exists(user_file):
            return {
                "success": False,
                "message": "Usuário não encontrado"
            }
        
        try:
            with open(user_file, 'r', encoding='utf-8') as f:
                user_data = json.load(f)
            
            # Verifica se usuário está ativo
            if not user_data.get('active', True):
                return {
                    "success": False,
                    "message": "Usuário desativado"
                }
            
            # Verifica senha
            hashed_password = self._hash_password(password)
            
            if user_data['password'] == hashed_password:
                # Atualiza último login
                user_data['last_login'] = datetime.now().isoformat()
                
                with open(user_file, 'w', encoding='utf-8') as f:
                    json.dump(user_data, f, ensure_ascii=False, indent=2)
                
                # Remove senha do retorno
                user_data.pop('password', None)
                
                return {
                    "success": True,
                    "message": "Login realizado com sucesso",
                    "user": user_data
                }
            else:
                return {
                    "success": False,
                    "message": "Senha incorreta"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Erro ao autenticar: {str(e)}"
            }
    
    def create_user(self, user_data):
        """
        Cria um novo usuário
        
        Args:
            user_data: dict com dados do usuário
        
        Returns:
            dict: resultado da operação
        """
        try:
            username = user_data.get('username')
            
            if not username:
                return {
                    "success": False,
                    "message": "Nome de usuário é obrigatório"
                }
            
            user_file = os.path.join(self.users_dir, f"{username}.json")
            
            # Verifica se usuário já existe
            if os.path.exists(user_file):
                return {
                    "success": False,
                    "message": "Usuário já existe"
                }
            
            # Valida dados obrigatórios
            required_fields = ['name', 'password', 'email']
            for field in required_fields:
                if field not in user_data:
                    return {
                        "success": False,
                        "message": f"Campo '{field}' é obrigatório"
                    }
            
            # Cria dados do usuário
            new_user = {
                "username": username,
                "password": self._hash_password(user_data['password']),
                "name": user_data['name'],
                "email": user_data['email'],
                "role": user_data.get('role', 'user'),
                "created_at": datetime.now().isoformat(),
                "last_login": None,
                "active": True
            }
            
            # Salva arquivo
            with open(user_file, 'w', encoding='utf-8') as f:
                json.dump(new_user, f, ensure_ascii=False, indent=2)
            
            # Remove senha do retorno
            new_user.pop('password', None)
            
            return {
                "success": True,
                "message": "Usuário criado com sucesso",
                "user": new_user
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Erro ao criar usuário: {str(e)}"
            }
    
    def get_all_users(self):
        """
        Retorna todos os usuários
        
        Returns:
            list: lista de usuários
        """
        users = []
        
        try:
            for filename in os.listdir(self.users_dir):
                if filename.endswith('.json'):
                    user_file = os.path.join(self.users_dir, filename)
                    
                    with open(user_file, 'r', encoding='utf-8') as f:
                        user_data = json.load(f)
                    
                    # Remove senha
                    user_data.pop('password', None)
                    users.append(user_data)
                    
        except Exception as e:
            print(f"Erro ao carregar usuários: {e}")
        
        return users
    
    def get_user(self, username):
        """
        Retorna um usuário específico
        
        Args:
            username: nome de usuário
        
        Returns:
            dict: dados do usuário ou None
        """
        user_file = os.path.join(self.users_dir, f"{username}.json")
        
        if os.path.exists(user_file):
            try:
                with open(user_file, 'r', encoding='utf-8') as f:
                    user_data = json.load(f)
                
                # Remove senha
                user_data.pop('password', None)
                return user_data
                
            except Exception as e:
                print(f"Erro ao carregar usuário {username}: {e}")
        
        return None
    
    def update_user(self, username, user_data):
        """
        Atualiza dados de um usuário
        
        Args:
            username: nome de usuário
            user_data: novos dados
        
        Returns:
            dict: resultado da operação
        """
        try:
            user_file = os.path.join(self.users_dir, f"{username}.json")
            
            if not os.path.exists(user_file):
                return {
                    "success": False,
                    "message": "Usuário não encontrado"
                }
            
            # Carrega dados atuais
            with open(user_file, 'r', encoding='utf-8') as f:
                current_data = json.load(f)
            
            # Atualiza campos permitidos
            updatable_fields = ['name', 'email', 'role', 'active']
            for field in updatable_fields:
                if field in user_data:
                    current_data[field] = user_data[field]
            
            # Atualiza senha se fornecida
            if 'password' in user_data and user_data['password']:
                current_data['password'] = self._hash_password(user_data['password'])
            
            current_data['updated_at'] = datetime.now().isoformat()
            
            # Salva alterações
            with open(user_file, 'w', encoding='utf-8') as f:
                json.dump(current_data, f, ensure_ascii=False, indent=2)
            
            # Remove senha do retorno
            current_data.pop('password', None)
            
            return {
                "success": True,
                "message": "Usuário atualizado com sucesso",
                "user": current_data
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Erro ao atualizar usuário: {str(e)}"
            }
    
    def delete_user(self, username):
        """
        Remove um usuário
        
        Args:
            username: nome de usuário
        
        Returns:
            dict: resultado da operação
        """
        try:
            user_file = os.path.join(self.users_dir, f"{username}.json")
            
            if not os.path.exists(user_file):
                return {
                    "success": False,
                    "message": "Usuário não encontrado"
                }
            
            # Não permite deletar admin
            if username == 'admin':
                return {
                    "success": False,
                    "message": "Não é possível remover o usuário admin"
                }
            
            os.remove(user_file)
            
            return {
                "success": True,
                "message": "Usuário removido com sucesso"
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Erro ao remover usuário: {str(e)}"
            }
    
    def change_password(self, username, old_password, new_password):
        """
        Altera senha do usuário
        
        Args:
            username: nome de usuário
            old_password: senha atual
            new_password: nova senha
        
        Returns:
            dict: resultado da operação
        """
        # Primeiro autentica com senha antiga
        auth_result = self.authenticate(username, old_password)
        
        if not auth_result['success']:
            return auth_result
        
        # Atualiza senha
        user_file = os.path.join(self.users_dir, f"{username}.json")
        
        try:
            with open(user_file, 'r', encoding='utf-8') as f:
                user_data = json.load(f)
            
            user_data['password'] = self._hash_password(new_password)
            user_data['updated_at'] = datetime.now().isoformat()
            
            with open(user_file, 'w', encoding='utf-8') as f:
                json.dump(user_data, f, ensure_ascii=False, indent=2)
            
            return {
                "success": True,
                "message": "Senha alterada com sucesso"
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Erro ao alterar senha: {str(e)}"
            }
