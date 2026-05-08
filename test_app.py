#!/usr/bin/env python3
"""
Teste rápido da aplicação
"""

import sys
import os

# Adiciona diretório atual ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Testa se todas as importações funcionam"""
    print("Testando importações...")
    
    try:
        # Testa imports básicos primeiro
        import customtkinter as ctk
        print("[OK] CustomTkinter importado")
        
        # Testa imports de views (pode falhar sem OpenCV)
        try:
            from views import MainView, FacesView, LoginView, UsersView, SettingsView, RegisterView
            print("[OK] Views importadas")
        except ImportError as e:
            print(f"[AVISO] Algumas views não puderam ser importadas: {e}")
        
        # Testa imports de serviços
        from services import FaceService, IdentificationService, LoginService, ThemeService, UsersService, ConfigService
        print("[OK] Serviços importados")
        
        # Testa imports de componentes
        from components.card import Card
        from components.modal import Modal
        print("[OK] Componentes importados")
        
        # Testa controller
        from controller import AppController
        print("[OK] Controller importado")
        
        print("\n[SUCESSO] Importações básicas funcionam!")
        return True
        
    except ImportError as e:
        print(f"\n[ERRO] Erro de importação: {e}")
        return False
    except Exception as e:
        print(f"\n[ERRO] Erro inesperado: {e}")
        return False

def test_data_directories():
    """Testa se diretórios de dados existem"""
    print("\nTestando diretórios de dados...")
    
    required_dirs = [
        "data",
        "data/faces",
        "data/users",
        "data/logs",
        "data/backups",
        "config"
    ]
    
    all_ok = True
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"[OK] Diretório {dir_path} existe")
        else:
            print(f"[AVISO] Diretório {dir_path} não existe (será criado durante execução)")
            all_ok = False
    
    return all_ok

def test_config_files():
    """Testa se arquivos de configuração podem ser criados"""
    print("\nTestando arquivos de configuração...")
    
    try:
        # Testa tema
        from services.theme_service import ThemeService
        theme_service = ThemeService()
        theme = theme_service.get_theme()
        print(f"[OK] Tema carregado: {theme['mode']} - {theme['color_theme']}")
        
        # Testa configuração
        from services.config_service import ConfigService
        config_service = ConfigService()
        config = config_service.get_config()
        print(f"[OK] Configuração carregada: {len(config)} configurações")
        
        print("\n[SUCESSO] Configurações funcionam corretamente!")
        return True
        
    except Exception as e:
        print(f"\n[ERRO] Erro nas configurações: {e}")
        return False

def test_login_service():
    """Testa serviço de login"""
    print("\nTestando serviço de login...")
    
    try:
        from services.login_service import LoginService
        login_service = LoginService()
        
        # Testa autenticação com admin padrão
        result = login_service.authenticate("admin", "admin123")
        
        if result['success']:
            print(f"[OK] Login admin padrão funciona: {result['message']}")
            print(f"  Usuário: {result['user']['name']} ({result['user']['role']})")
        else:
            print(f"[AVISO] Login admin falhou: {result['message']}")
        
        # Lista usuários
        users = login_service.get_all_users()
        print(f"[OK] Total de usuários: {len(users)}")
        
        return result['success']
        
    except Exception as e:
        print(f"\n[ERRO] Erro no serviço de login: {e}")
        return False

def check_dependencies():
    """Verifica dependências necessárias"""
    print("\nVerificando dependências...")
    
    required_packages = [
        ('customtkinter', 'ctk'),
        ('Pillow', 'PIL'),
        ('numpy', 'numpy')
    ]
    
    optional_packages = [
        ('opencv-python', 'cv2'),
        ('face_recognition', 'face_recognition')
    ]
    
    all_required = True
    for package, import_name in required_packages:
        try:
            __import__(import_name)
            print(f"[OK] {package} instalado")
        except ImportError:
            print(f"[ERRO] {package} não instalado")
            all_required = False
    
    for package, import_name in optional_packages:
        try:
            __import__(import_name)
            print(f"[OK] {package} instalado")
        except ImportError:
            print(f"[AVISO] {package} não instalado (opcional)")
    
    return all_required

def main():
    """Função principal de teste"""
    print("=" * 60)
    print("TESTE DO SISTEMA DE RECONHECIMENTO FACIAL")
    print("=" * 60)
    
    # Executa testes
    test0 = check_dependencies()
    test1 = test_imports()
    test2 = test_data_directories()
    test3 = test_config_files()
    test4 = test_login_service()
    
    print("\n" + "=" * 60)
    print("RESUMO DOS TESTES")
    print("=" * 60)
    
    tests = [
        ("Dependências", test0),
        ("Importações", test1),
        ("Diretórios", test2),
        ("Configurações", test3),
        ("Login", test4)
    ]
    
    all_passed = True
    for test_name, result in tests:
        status = "[PASSOU]" if result else "[FALHOU]"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("[SUCESSO] TODOS OS TESTES PASSARAM!")
        print("A aplicação está pronta para execução.")
        print("\nPara executar: python app.py")
    else:
        print("[AVISO] ALGUNS TESTES FALHARAM")
        print("Verifique os erros acima antes de executar a aplicação.")
        print("\nPara instalar dependências: pip install customtkinter Pillow numpy opencv-python")
    print("=" * 60)

if __name__ == "__main__":
    main()