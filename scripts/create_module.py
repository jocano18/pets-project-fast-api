#!/usr/bin/env python3
"""
Generador de Módulos FastAPI

Uso: python scripts/create_module.py nombre_modulo [--fields campo1:tipo campo2:tipo]

Ejemplo:
python scripts/create_module.py schedules --fields "name:str start_date:date end_date:date status:str"
"""

import os
import sys
from pathlib import Path
from datetime import datetime


class ModuleGenerator:
    """Generador automático de módulos FastAPI"""
    
    TYPE_MAPPING = {
        'str': 'String',
        'int': 'Integer',
        'float': 'Float',
        'bool': 'Boolean',
        'datetime': 'DateTime',
        'date': 'Date',
        'text': 'Text',
    }
    
    PYDANTIC_MAPPING = {
        'str': 'str',
        'int': 'int',
        'float': 'float',
        'bool': 'bool',
        'datetime': 'datetime',
        'date': 'date',
        'text': 'str',
    }
    
    def __init__(self, module_name: str, fields: dict = None):
        self.module_name = module_name.lower()
        self.module_name_singular = self.module_name.rstrip('s')
        self.class_name = self.to_pascal_case(self.module_name_singular)
        self.fields = fields or {}
        
        self.base_path = Path("app/modules") / self.module_name
        self.api_path = Path("app/api/v1")
        
    def to_pascal_case(self, text: str) -> str:
        return ''.join(word.capitalize() for word in text.split('_'))
    
    def create_structure(self):
        print(f"📁 Creando módulo '{self.module_name}'...")
        self.base_path.mkdir(parents=True, exist_ok=True)
        (self.base_path / "__init__.py").touch()
        print(f"✅ Carpeta creada: {self.base_path}")
    
    def generate_models(self) -> str:
        base_fields = """
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())"""
        
        custom_fields = ""
        for field_name, field_type in self.fields.items():
            sql_type = self.TYPE_MAPPING.get(field_type, 'String')
            nullable = "nullable=False" if field_name not in ['description', 'notes'] else "nullable=True"
            
            if field_type == 'bool':
                custom_fields += f"\n    {field_name} = Column(Boolean, default=True)"
            elif field_type in ['text', 'description']:
                custom_fields += f"\n    {field_name} = Column(Text, {nullable})"
            else:
                custom_fields += f"\n    {field_name} = Column({sql_type}, {nullable})"
        
        return f'''"""
Modelos de base de datos para {self.module_name}
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text, Date
from sqlalchemy.sql import func
from app.core.database import Base


class {self.class_name}(Base):
    """
    Modelo de {self.class_name}
    
    Tabla: {self.module_name}
    """
    
    __tablename__ = "{self.module_name}"
    {base_fields}{custom_fields}
    
    def __repr__(self):
        return f"<{self.class_name}(id={{self.id}})>"
'''
    
    def generate_schemas(self) -> str:
        base_fields = ""
        update_fields = ""
        
        for field_name, field_type in self.fields.items():
            pydantic_type = self.PYDANTIC_MAPPING.get(field_type, 'str')
            base_fields += f"\n    {field_name}: {pydantic_type}"
            update_fields += f"\n    {field_name}: Optional[{pydantic_type}] = None"
        
        extra_imports = ""
        if any(t in ['datetime', 'date'] for t in self.fields.values()):
            extra_imports = "from datetime import datetime, date\n"
        
        return f'''"""
Schemas Pydantic para {self.module_name}
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
{extra_imports}from datetime import datetime


class {self.class_name}Base(BaseModel):
    """Schema base"""
    {base_fields if base_fields else "pass"}


class {self.class_name}Create({self.class_name}Base):
    """
    Schema para crear {self.module_name_singular}
    
    Todos los campos son obligatorios
    """
    pass


class {self.class_name}Update(BaseModel):
    """
    Schema para actualizar {self.module_name_singular}
    
    Todos los campos son opcionales
    """
    {update_fields if update_fields else "pass"}


class {self.class_name}Response({self.class_name}Base):
    """Schema de respuesta"""
    
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)
'''
    
    def generate_repository(self) -> str:
        return f'''"""
Repositorio de datos para {self.module_name}
"""

from sqlalchemy.orm import Session
from typing import List, Optional
from app.modules.{self.module_name}.models import {self.class_name}


class {self.class_name}Repository:
    """Repositorio CRUD para {self.class_name}"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[{self.class_name}]:
        """Obtiene todos los registros"""
        return self.db.query({self.class_name}).offset(skip).limit(limit).all()
    
    def get_by_id(self, id: int) -> Optional[{self.class_name}]:
        """Obtiene por ID"""
        return self.db.query({self.class_name}).filter({self.class_name}.id == id).first()
    
    def create(self, obj: {self.class_name}) -> {self.class_name}:
        """Crea nuevo registro"""
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj
    
    def update(self, id: int, data: dict) -> Optional[{self.class_name}]:
        """Actualiza registro"""
        obj = self.get_by_id(id)
        if obj:
            for key, value in data.items():
                if hasattr(obj, key) and value is not None:
                    setattr(obj, key, value)
            self.db.commit()
            self.db.refresh(obj)
        return obj
    
    def delete(self, id: int) -> bool:
        """Elimina registro"""
        obj = self.get_by_id(id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False
    
    def count(self) -> int:
        """Cuenta total de registros"""
        return self.db.query({self.class_name}).count()
'''
    
    def generate_service(self) -> str:
        return f'''"""
Lógica de negocio para {self.module_name}
"""

from typing import List
from app.modules.{self.module_name}.repository import {self.class_name}Repository
from app.modules.{self.module_name}.models import {self.class_name}
from app.modules.{self.module_name}.schemas import {self.class_name}Create, {self.class_name}Update
from app.core.exceptions import NotFoundException, BadRequestException


class {self.class_name}Service:
    """Servicio de lógica de negocio"""
    
    def __init__(self, repository: {self.class_name}Repository):
        self.repository = repository
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[{self.class_name}]:
        """Obtiene todos los {self.module_name}"""
        return self.repository.get_all(skip=skip, limit=limit)
    
    def get_by_id(self, id: int) -> {self.class_name}:
        """Obtiene {self.module_name_singular} por ID"""
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"{self.class_name} con id {{id}} no encontrado")
        return obj
    
    def create(self, data: {self.class_name}Create) -> {self.class_name}:
        """
        Crea nuevo {self.module_name_singular}
        
        Aquí puedes agregar validaciones personalizadas
        """
        # TODO: Agregar validaciones de negocio aquí
        
        new_obj = {self.class_name}(**data.model_dump())
        return self.repository.create(new_obj)
    
    def update(self, id: int, data: {self.class_name}Update) -> {self.class_name}:
        """Actualiza {self.module_name_singular}"""
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"{self.class_name} con id {{id}} no encontrado")
        
        # TODO: Agregar validaciones de negocio aquí
        
        update_data = data.model_dump(exclude_unset=True)
        updated = self.repository.update(id, update_data)
        
        if not updated:
            raise BadRequestException("Error al actualizar")
        
        return updated
    
    def delete(self, id: int) -> dict:
        """Elimina {self.module_name_singular}"""
        if not self.repository.get_by_id(id):
            raise NotFoundException(f"{self.class_name} con id {{id}} no encontrado")
        
        success = self.repository.delete(id)
        if not success:
            raise BadRequestException("Error al eliminar")
        
        return {{"message": "{self.class_name} eliminado exitosamente"}}
    
    def count(self) -> int:
        """Cuenta total"""
        return self.repository.count()
'''
    
    def generate_router(self) -> str:
        return f'''"""
Endpoints API para {self.module_name}
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.modules.{self.module_name}.schemas import (
    {self.class_name}Create,
    {self.class_name}Update,
    {self.class_name}Response
)
from app.modules.{self.module_name}.repository import {self.class_name}Repository
from app.modules.{self.module_name}.service import {self.class_name}Service

router = APIRouter()


def get_service(db: Session = Depends(get_db)) -> {self.class_name}Service:
    """Inyección de dependencia del servicio"""
    repository = {self.class_name}Repository(db)
    return {self.class_name}Service(repository)


@router.get("/{self.module_name}", response_model=List[{self.class_name}Response])
async def get_all(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    service: {self.class_name}Service = Depends(get_service)
):
    """Obtiene todos los {self.module_name}"""
    return service.get_all(skip=skip, limit=limit)


@router.get("/{self.module_name}/{{id}}", response_model={self.class_name}Response)
async def get_by_id(
    id: int,
    service: {self.class_name}Service = Depends(get_service)
):
    """Obtiene {self.module_name_singular} por ID"""
    return service.get_by_id(id)


@router.post("/{self.module_name}", response_model={self.class_name}Response, status_code=status.HTTP_201_CREATED)
async def create(
    data: {self.class_name}Create,
    service: {self.class_name}Service = Depends(get_service)
):
    """Crea nuevo {self.module_name_singular}"""
    return service.create(data)


@router.put("/{self.module_name}/{{id}}", response_model={self.class_name}Response)
async def update(
    id: int,
    data: {self.class_name}Update,
    service: {self.class_name}Service = Depends(get_service)
):
    """Actualiza {self.module_name_singular}"""
    return service.update(id, data)


@router.delete("/{self.module_name}/{{id}}")
async def delete(
    id: int,
    service: {self.class_name}Service = Depends(get_service)
):
    """Elimina {self.module_name_singular}"""
    return service.delete(id)


@router.get("/{self.module_name}/count")
async def count(service: {self.class_name}Service = Depends(get_service)):
    """Cuenta total de {self.module_name}"""
    return {{"total": service.count()}}
'''
    
    def generate_test(self) -> str:
        return f'''"""
Tests para {self.module_name}
"""

import pytest
from fastapi.testclient import TestClient


def test_get_all_{self.module_name}(client):
    """Test GET /{self.module_name}"""
    response = client.get("/api/v1/{self.module_name}")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_{self.module_name_singular}(client):
    """Test POST /{self.module_name}"""
    data = {{
        {", ".join(f'"{k}": "test"' for k in list(self.fields.keys())[:2])}
    }}
    response = client.post("/api/v1/{self.module_name}", json=data)
    assert response.status_code == 201


# TODO: Agregar más tests
'''
    
    def generate_all_files(self):
        print(f"\n🚀 Generando módulo '{self.module_name}'...\n")
        
        self.create_structure()
        
        files = {
            'models.py': self.generate_models(),
            'schemas.py': self.generate_schemas(),
            'repository.py': self.generate_repository(),
            'service.py': self.generate_service(),
        }
        
        for filename, content in files.items():
            filepath = self.base_path / filename
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  ✅ {filename}")
        
        router_path = self.api_path / f"{self.module_name}.py"
        with open(router_path, 'w', encoding='utf-8') as f:
            f.write(self.generate_router())
        print(f"  ✅ api/v1/{self.module_name}.py")
        
        test_path = Path("app/tests") / f"test_{self.module_name}.py"
        with open(test_path, 'w', encoding='utf-8') as f:
            f.write(self.generate_test())
        print(f"  ✅ tests/test_{self.module_name}.py")
        
        print(f"\n✨ Módulo '{self.module_name}' generado!\n")
        self.print_instructions()
    
    def print_instructions(self):
        print("📋 Próximos pasos:\n")
        print(f"1. Registrar router en app/main.py:")
        print(f"   from app.api.v1 import {self.module_name}")
        print(f"   app.include_router({self.module_name}.router, prefix=settings.API_V1_PREFIX, tags=[\"{self.module_name}\"])")
        print()
        print(f"2. Importar modelo en alembic/env.py:")
        print(f"   from app.modules.{self.module_name}.models import {self.class_name}")
        print()
        print(f"3. Crear migración:")
        print(f"   docker-compose exec app alembic revision --autogenerate -m 'Add {self.module_name}'")
        print(f"   docker-compose exec app alembic upgrade head")
        print()
        print(f"4. Reiniciar app:")
        print(f"   docker-compose restart app")
        print()
        print(f"5. Probar en: http://localhost:8000/docs\n")


def parse_fields(fields_str: str) -> dict:
    if not fields_str:
        return {}
    fields = {}
    for field in fields_str.split():
        if ':' in field:
            name, field_type = field.split(':')
            fields[name] = field_type
    return fields


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Generador de módulos FastAPI')
    parser.add_argument('module_name', help='Nombre del módulo')
    parser.add_argument('--fields', help='Campos: campo1:tipo campo2:tipo', default='')
    
    args = parser.parse_args()
    
    if not args.module_name.isidentifier():
        print(f"❌ '{args.module_name}' no es válido")
        sys.exit(1)
    
    fields = parse_fields(args.fields)
    
    valid_types = ModuleGenerator.TYPE_MAPPING.keys()
    for field_name, field_type in fields.items():
        if field_type not in valid_types:
            print(f"❌ Tipo '{field_type}' no válido")
            print(f"   Tipos válidos: {', '.join(valid_types)}")
            sys.exit(1)
    
    try:
        generator = ModuleGenerator(args.module_name, fields)
        generator.generate_all_files()
        print("🎉 ¡Listo!\n")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()