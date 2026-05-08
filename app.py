#!/usr/bin/env python3
"""
Sistema de Reconhecimento Facial
Aplicação principal com interface moderna
"""

import sys
import os

# Adiciona diretório atual ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Função principal"""
    try:
        from controller import AppController
        app = AppController()
        app.run()
    except ImportError as e:
        print(f"Erro de importação: {e}")
        print("\nInstale as dependências necessárias:")
        print("pip install customtkinter opencv-python Pillow numpy")
        input("\nPressione Enter para sair...")
    except Exception as e:
        print(f"Erro na aplicação: {e}")
        import traceback
        traceback.print_exc()
        input("\nPressione Enter para sair...")
if __name__ == "__main__":
    main()

