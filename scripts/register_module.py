#!/usr/bin/env python3
"""
Auto-registro de módulos en main.py y alembic/env.py

Uso: python scripts/register_module.py nombre_modulo
"""

import sys
import re
from pathlib import Path


class ModuleRegistrar:
    """Registrador automático de módulos"""
    
    def __init__(self, module_name: str):
        self.module_name = module_name.lower()
        self.module_name_singular = self.module_name.rstrip('s')
        self.class_name = self.to_pascal_case(self.module_name_singular)
        
        self.main_file = Path("app/main.py")
        self.alembic_env_file = Path("alembic/env.py")
    
    def to_pascal_case(self, text: str) -> str:
        return ''.join(word.capitalize() for word in text.split('_'))
    
    def register_in_main(self):
        """Registra el router en app/main.py"""
        
        if not self.main_file.exists():
            print(f"❌ No se encontró {self.main_file}")
            return False
        
        content = self.main_file.read_text(encoding='utf-8')
        
        # Verificar si ya está
        if f"from app.api.v1 import {self.module_name}" in content:
            print(f"ℹ️  Ya registrado en main.py")
            return True
        
        # Agregar import
        import_line = f"from app.api.v1 import {self.module_name}"
        
        # Buscar dónde insertar (después de los imports de FastAPI)
        lines = content.split('\n')
        insert_pos = 0
        
        for i, line in enumerate(lines):
            if 'from app.core.config import settings' in line:
                insert_pos = i + 1
                break
        
        if insert_pos > 0:
            lines.insert(insert_pos, import_line)
        
        # Agregar router
        router_code = f'''
# {self.class_name} Router
app.include_router(
    {self.module_name}.router,
    prefix=settings.API_V1_PREFIX,
    tags=["{self.module_name}"]
)
'''
        
        # Buscar dónde insertar el router (antes de @app.get)
        for i, line in enumerate(lines):
            if '@app.get("/")' in line or '@app.get("/health")' in line:
                lines.insert(i, router_code)
                break
        
        self.main_file.write_text('\n'.join(lines), encoding='utf-8')
        print(f"✅ Router registrado en main.py")
        return True
    
    def register_in_alembic_env(self):
        """Registra el modelo en alembic/env.py"""
        
        if not self.alembic_env_file.exists():
            print(f"❌ No se encontró {self.alembic_env_file}")
            return False
        
        content = self.alembic_env_file.read_text(encoding='utf-8')
        
        # Verificar si ya está
        if f"from app.modules.{self.module_name}.models import {self.class_name}" in content:
            print(f"ℹ️  Ya importado en alembic/env.py")
            return True
        
        # Agregar import
        import_line = f"from app.modules.{self.module_name}.models import {self.class_name}"
        
        lines = content.split('\n')
        
        # Buscar dónde insertar (después de "from app.core.database import Base")
        for i, line in enumerate(lines):
            if 'from app.core.database import Base' in line:
                lines.insert(i + 1, import_line)
                break
        
        self.alembic_env_file.write_text('\n'.join(lines), encoding='utf-8')
        print(f"✅ Modelo importado en alembic/env.py")
        return True
    
    def register(self):
        print(f"\n📝 Registrando módulo '{self.module_name}'...\n")
        
        success_main = self.register_in_main()
        success_alembic = self.register_in_alembic_env()
        
        if success_main and success_alembic:
            print(f"\n✨ Módulo '{self.module_name}' registrado!\n")
            self.print_next_steps()
            return True
        
        return False
    
    def print_next_steps(self):
        print("📋 Próximos pasos:\n")
        print("1. Crear migración:")
        print(f"   docker-compose exec app alembic revision --autogenerate -m 'Add {self.module_name}'")
        print()
        print("2. Aplicar migración:")
        print("   docker-compose exec app alembic upgrade head")
        print()
        print("3. Reiniciar:")
        print("   docker-compose restart app")
        print()
        print("4. Probar:")
        print(f"   http://localhost:8000/docs\n")


def main():
    if len(sys.argv) < 2:
        print("❌ Debes proporcionar el nombre del módulo")
        print("\nUso: python scripts/register_module.py nombre_modulo")
        sys.exit(1)
    
    module_name = sys.argv[1]
    
    if not module_name.isidentifier():
        print(f"❌ '{module_name}' no es válido")
        sys.exit(1)
    
    try:
        registrar = ModuleRegistrar(module_name)
        success = registrar.register()
        
        if success:
            print("🎉 ¡Completado!\n")
        else:
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()